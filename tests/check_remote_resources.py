"""Fail fast when a pinned remote build resource is unavailable.

Runs on the CI runner before any container build: every git source tag/commit
pinned by the selected profiles, the snapshot.debian.org AirPlay packaging
archive, and the crates.io endpoints used by Rust recipes.
"""

import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import time
import urllib.request

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("recipes", ROOT / "compiler/recipes.py")
recipes = importlib.util.module_from_spec(spec)
spec.loader.exec_module(recipes)

RETRIES = 3
CARGO_ENDPOINTS = ("https://index.crates.io/config.json", "https://crates.io/api/v1/crates/serde")
CARGO_BUILD_SYSTEMS = ("cargo", "cargo-deb")


def profiles():
    return {p.stem: json.loads(p.read_text()) for p in (ROOT / "profiles").glob("*.json")}


def ls_remote(url, patterns):
    return subprocess.check_output(["git", "ls-remote", url, *patterns], text=True)


def fetch(url):
    with urllib.request.urlopen(url, timeout=60) as response:
        return response.read()


def attempt(description, check, retries=RETRIES):
    for index in range(1, retries + 1):
        try:
            check()
            return
        except Exception as error:
            if index == retries:
                raise RuntimeError(f"{description}: {error}") from error
            print(f"retry {index}/{retries}: {description}: {error}", file=sys.stderr)
            time.sleep(2 * index)


def check_git_source(package):
    tag = f"refs/tags/{package['source_tag']}"

    def verify():
        output = ls_remote(package["source_url"], [tag, tag + "^{}"])
        refs = {}
        for line in output.splitlines():
            sha, ref = line.split("\t", 1)
            refs[ref] = sha
        # Lightweight tags have no ^{} entry; use the tag itself then.
        dereferenced = refs.get(tag + "^{}", refs.get(tag))
        if dereferenced != package["source_commit"]:
            raise ValueError(f"tag {package['source_tag']} resolves to {dereferenced}, "
                             f"not the pinned commit {package['source_commit']}")

    attempt(f"{package['name']} git source {package['source_url']}", verify)


def check_airplay_archive():
    def verify():
        data = fetch(recipes.DEBIAN_AIRPLAY_URL)
        if hashlib.sha256(data).hexdigest() != recipes.DEBIAN_AIRPLAY_SHA256:
            raise ValueError("AirPlay Debian packaging archive checksum mismatch")

    attempt("AirPlay Debian packaging archive", verify)


def check_all(versions, available):
    """Return a list of failures for remote resources the selected profiles need."""
    if not isinstance(versions, list) or any(not isinstance(v, str) for v in versions):
        raise ValueError("Versions must be an array of strings")
    unknown = set(versions) - set(available)
    if unknown:
        raise ValueError(f"Unknown versions: {sorted(unknown)}")
    failures = []
    checked_sources, archive_checked, needs_cargo = set(), False, False
    for version in sorted(versions):
        for renderer, entry in sorted(available[version]["renderers"].items()):
            for package in entry["packages"]:
                label = f"{version}/{renderer}/{package['name']}"
                key = (package["source_url"], package["source_tag"], package["source_commit"])
                if key not in checked_sources:
                    checked_sources.add(key)
                    try:
                        check_git_source(package)
                    except Exception as error:
                        failures.append(f"{label}: {error}")
                if package["build_system"] == "shairport" and not archive_checked:
                    archive_checked = True
                    try:
                        check_airplay_archive()
                    except Exception as error:
                        failures.append(f"{label}: {error}")
                if package["build_system"] in CARGO_BUILD_SYSTEMS:
                    needs_cargo = True
    if needs_cargo:
        for endpoint in CARGO_ENDPOINTS:
            try:
                attempt(f"cargo endpoint {endpoint}", lambda: fetch(endpoint))
            except Exception as error:
                failures.append(str(error))
    return failures


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--versions-json", help="JSON array of moOde versions; omitted checks all profiles")
    args = parser.parse_args()
    available = profiles()
    versions = json.loads(args.versions_json) if args.versions_json is not None else sorted(available)
    failures = check_all(versions, available)
    if failures:
        for failure in failures:
            print(f"unavailable: {failure}", file=sys.stderr)
        raise SystemExit(1)
    print(f"All remote resources for {versions} are available")


if __name__ == "__main__":
    main()
