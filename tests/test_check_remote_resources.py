import hashlib
import importlib.util
from pathlib import Path
import unittest
from unittest.mock import patch

spec = importlib.util.spec_from_file_location("check_remote_resources", Path(__file__).with_name("check_remote_resources.py"))
checker = importlib.util.module_from_spec(spec)
spec.loader.exec_module(checker)

COMMIT = "eed1b9f0b99c4ba995f009ac2b234dc99a0ee630"


def shairport_package(**overrides):
    package = {"name": "shairport-sync", "source_url": "https://example.test/shairport.git",
               "source_tag": "5.0.4", "source_commit": COMMIT, "build_system": "shairport"}
    package.update(overrides)
    return package


def profile_with(*packages):
    return {"renderers": {"airplay": {"packages": list(packages)}}}


def run_check(versions, available, ls_remote, fetch):
    with patch.object(checker, "ls_remote", ls_remote), \
         patch.object(checker, "fetch", fetch), \
         patch.object(checker.time, "sleep", lambda seconds: None):
        return checker.check_all(versions, available)


class CheckRemoteResourcesTests(unittest.TestCase):
    def test_unknown_or_malformed_versions_rejected(self):
        with self.assertRaisesRegex(ValueError, "Unknown versions"):
            checker.check_all(["9.9.9"], {"10.3.8": profile_with()})
        with self.assertRaisesRegex(ValueError, "array of strings"):
            checker.check_all("10.3.8", {"10.3.8": profile_with()})

    def test_available_git_tag_and_archive_pass(self):
        data = b"packaging"
        ls_remote = lambda url, patterns: f"{COMMIT}\trefs/tags/5.0.4\n{COMMIT}\trefs/tags/5.0.4^{{}}\n"
        with patch.object(checker.recipes, "DEBIAN_AIRPLAY_SHA256", hashlib.sha256(data).hexdigest()):
            failures = run_check(["10.3.8"], {"10.3.8": profile_with(shairport_package())}, ls_remote, lambda url: data)
        self.assertEqual(failures, [])

    def test_tag_resolving_to_other_commit_fails(self):
        ls_remote = lambda url, patterns: "0" * 40 + "\trefs/tags/5.0.4\n" + "0" * 40 + "\trefs/tags/5.0.4^{}\n"
        failures = run_check(["10.3.8"], {"10.3.8": profile_with(shairport_package())},
                             ls_remote, lambda url: b"x")
        self.assertTrue(any("git source" in f and "pinned commit" in f for f in failures))

    def test_missing_tag_fails(self):
        ls_remote = lambda url, patterns: ""
        failures = run_check(["10.3.8"], {"10.3.8": profile_with(shairport_package())},
                             ls_remote, lambda url: b"x")
        self.assertTrue(any("git source" in f for f in failures))

    def test_archive_checksum_mismatch_fails(self):
        ls_remote = lambda url, patterns: f"{COMMIT}\trefs/tags/5.0.4\n"
        with patch.object(checker.recipes, "DEBIAN_AIRPLAY_SHA256", "0" * 64):
            failures = run_check(["10.3.8"], {"10.3.8": profile_with(shairport_package())},
                                 ls_remote, lambda url: b"payload")
        self.assertTrue(any("packaging archive" in f and "checksum" in f for f in failures))

    def test_lightweight_tag_uses_tag_sha(self):
        ls_remote = lambda url, patterns: f"{COMMIT}\trefs/tags/5.0.4\n"
        with patch.object(checker.recipes, "DEBIAN_AIRPLAY_SHA256", hashlib.sha256(b"p").hexdigest()):
            failures = run_check(["10.3.8"], {"10.3.8": profile_with(shairport_package())},
                                 ls_remote, lambda url: b"p")
        self.assertEqual(failures, [])

    def test_identical_sources_across_versions_checked_once(self):
        calls = []

        def ls_remote(url, patterns):
            calls.append(url)
            return f"{COMMIT}\trefs/tags/5.0.4\n"

        available = {"10.3.6": profile_with(shairport_package()),
                     "10.3.8": profile_with(shairport_package())}
        with patch.object(checker.recipes, "DEBIAN_AIRPLAY_SHA256", hashlib.sha256(b"p").hexdigest()):
            failures = run_check(["10.3.6", "10.3.8"], available, ls_remote, lambda url: b"p")
        self.assertEqual(failures, [])
        self.assertEqual(len(calls), 1)

    def test_cargo_endpoints_checked_only_for_rust_recipes(self):
        fetched = []
        ls_remote = lambda url, patterns: f"{COMMIT}\trefs/tags/v0.8.0\n"
        cargo = {"name": "librespot", "source_url": "https://example.test/librespot.git",
                 "source_tag": "v0.8.0", "source_commit": COMMIT, "build_system": "cargo-deb"}
        rust_profile = {"renderers": {"librespot": {"packages": [cargo]}}}
        failures = run_check(["10.3.8"], {"10.3.8": rust_profile}, ls_remote,
                             lambda url: fetched.append(url) or b"{}")
        self.assertEqual(failures, [])
        self.assertEqual(fetched, list(checker.CARGO_ENDPOINTS))

        fetched.clear()
        ls_remote = lambda url, patterns: f"{COMMIT}\trefs/tags/5.0.4\n"
        with patch.object(checker.recipes, "DEBIAN_AIRPLAY_SHA256", hashlib.sha256(b"x").hexdigest()):
            failures = run_check(["10.3.8"], {"10.3.8": profile_with(shairport_package())},
                                 ls_remote, lambda url: fetched.append(url) or b"x")
        self.assertEqual(failures, [])
        self.assertNotIn(checker.CARGO_ENDPOINTS[0], fetched)
        self.assertEqual(len(fetched), 1)  # only the AirPlay archive

    def test_cargo_endpoint_outage_reported(self):
        ls_remote = lambda url, patterns: f"{COMMIT}\trefs/tags/v0.8.0\n"
        cargo = {"name": "librespot", "source_url": "https://example.test/librespot.git",
                 "source_tag": "v0.8.0", "source_commit": COMMIT, "build_system": "cargo-deb"}
        rust_profile = {"renderers": {"librespot": {"packages": [cargo]}}}

        def fetch(url):
            raise OSError("connection refused")

        with patch.object(checker, "ls_remote", ls_remote), \
             patch.object(checker, "fetch", fetch), \
             patch.object(checker.time, "sleep", lambda seconds: None):
            failures = checker.check_all(["10.3.8"], {"10.3.8": rust_profile})
        self.assertEqual(len(failures), len(checker.CARGO_ENDPOINTS))
        self.assertTrue(all("cargo endpoint" in f for f in failures))


if __name__ == "__main__":
    unittest.main()
