# Validation

Target: Raspberry Pi 3B+, moOde 10.3.6 (r1036), Raspberry Pi OS Trixie ARM64.

Validated locally on 2026-10-20 using Windows PowerShell and `wslc` 3.0.3.0:

- Compiler image built from its pinned base and Debian snapshot.
- Clean librespot cross-build completed with four jobs; Cargo reported 1 minute 37 seconds.
- Cached build completed without recompiling crates; Cargo reported 0.17 seconds.
- Thirteen CLI/profile/failure-handling tests passed. These include unavailable-renderer rejection and discarding the first AirPlay package if its second component fails. A read-only output mount failed before compilation.
- All 27 release/renderer combinations cross-built using `wslc`: 12 Spotify, 12 AirPlay, and 3 Qobuz. Each manifest and checksum set passed, and equivalent recipes exported identical binaries. Every release/tag alias, including `r1020fix`, resolved to its intended profile.
- AArch64 ELF, dynamic loader, Debian architecture/version, package assets, runtime dependencies, and artifact checksums inspected.
- All seven distinct renderer bundles installed in a disposable AMD64 Trixie container with ARM64 libraries. This covers librespot 0.8.0, shairport-sync 5.0.4 / 5.2.1 / 5.5.1 / 5.5.2 paired with nqptp 1.2.6, qbzd 2.0.2.moode49, and pibuz 2.5.1. Informational version/help flags and dynamic-library loading passed through user-mode QEMU. Service startup was disabled inside the test container.
- SSH inspection confirmed the physical Pi's model, OS, release, and expected renderer package version.
- The latest standalone librespot, shairport-sync, nqptp, and pibuz binaries ran informational version/help flags on the physical Pi. The expected CLI options were present; temporary uploads were removed. Earlier AirPlay versions and qbzd were tested under QEMU only.
- GitHub workflow passed `actionlint`.

The Pi provided libc 2.41, ALSA 1.2.14, and OpenSSL 3.5.4. Runtime dependencies are derived per package and recorded in each schema-2 manifest. Librespot requires ALSA/libc/OpenSSL; pibuz requires ALSA/libc/libgcc. AirPlay additionally links its selected Avahi, FFmpeg, crypto, metadata and messaging libraries; older qbzd also links JACK.

With the user's authorization on 2026-10-20, the physical Pi was upgraded using the cross-built AirPlay packages and `sudo moodeutl --installpkg airplay`: shairport-sync 4.3.7-1moode1 to 5.5.2-1moode1, and nqptp 1.2.4-1moode1 to 1.2.6-1moode1. Artifact checksums passed before upload. The database and shairport configuration were backed up on the Pi before installation. moOde's installer reset AirPlay configuration to its defaults. Both packages reported `install ok installed`, `dpkg --audit` was empty, and informational version checks passed again after a confirmed reboot. AirPlay was initially left disabled after installation, matching its pre-install state.

AirPlay installation and startup validation **passed**. After the user enabled AirPlay, shairport-sync and nqptp ran successfully; TCP 7000 and UDP 319/320 were listening, and Avahi advertised both `_airplay._tcp` and `_raop._tcp` as Moode AirPlay. No startup errors appeared in the service journals, and `/var/log/moode_shairport-sync.log` was empty. moOde launches shairport-sync directly, so its inactive systemd unit does not indicate a failure. The user subsequently stopped the service. Sender connection, audio decoding, synchronization and playback remain untested because no Apple sender was available.

No Spotify or Qobuz package was installed on the physical Pi. Other listed Pi models are compatible targets but have not been tested on hardware.

## Build-time observations

Host: AMD Ryzen 7 5800X3D, 8 cores / 16 logical processors; Windows PowerShell with `wslc` 3.0.3.0. The recorded renderer builds used four jobs and an already-built compiler image.

| Build | Recorded time | Scope / cache state |
| --- | --- | --- |
| librespot 0.8.0 | 1 min 37 sec | Initial Cargo release build, with no compiled renderer artifacts cached |
| pibuz 2.5.1 | 2 min 38 sec | Cargo release build using Rust 1.94; source/dependency downloads were warmed by the earlier Rust 1.90 attempt |
| qbzd 2.0.2.moode49 | 4 min 08 sec | Initial Cargo release build using Rust 1.94; shared dependency downloads were already partly cached |
| librespot 0.8.0, cached | 0.17 sec | Cargo phase only; no crates recompiled |
| AirPlay 5.5.2 + nqptp 1.2.6 | 26.85 sec | Stopwatch around the entire successful `wslc run`, fresh named cache volume, including checkout/downloads, compilation, packaging and export |

The AirPlay wall-clock measurement was taken on 2026-10-20 with `--renderer airplay --moode-version 10.3.6 --pi-model 3b+ --jobs 4`. Its exit code was zero, and the temporary cache volume was removed afterward. Raw timing/log artifacts are under ignored `dist/timings/`. The Cargo timings come from the corresponding completed build logs. Do not interpret them as whole-command measurements, include compiler-image setup in them, or compare these examples as a controlled benchmark across renderers.

## Licensing remediation validation (2026-10-20)

The local compiler image with source/notice export passed 29 unit tests, all 27
profile/renderer builds, archive/manifest checksum checks and binary agreement for
equivalent recipes. Exported sources for all eight distinct component versions were
checked; all three Cargo applications resolved their exported lockfiles/vendor trees
offline with an empty Cargo home and networking disabled. Every distinct renderer
bundle installed and passed informational version/help and dynamic-library checks in
a disposable compiler container using `qemu-aarch64`, with service startup disabled.
No physical Pi changes were made for this work. Workflow `actionlint` passed.

All four original v0.1.1 executables matched the rebuilt executables byte for byte.
The original published compiler image's Debian inventory matched the collected source
inputs, all 36,163 material hashes verified, and the original tag's build-script hashes
matched the published manifests. The updated image collector's cargo-deb and pinned
rustup source export paths also passed locked offline metadata resolution.
These checks establish correspondence and integrity, not blanket license clearance.
Ignored logs/materials are under `dist/licensing-*`; see [licensing.md](licensing.md)
for delivery status and outstanding review.

## Follow-up licensing validation

The follow-up notice/artifact collection passed all 27 profile/renderer builds,
manifest/archive checksum checks and equivalent-recipe binary comparisons in
`dist/licensing-review-matrix-02`. All eight distinct component source exports
passed checks, including locked offline Cargo resolution with an empty Cargo home.
All seven distinct bundles installed and passed informational help/version and
library checks with `qemu-aarch64` in a disposable compiler container; service
startup was disabled. These are not playback or discovery checks.

The final tooling image passed 42 unit tests as UID/GID 65534 without networking.
This includes inline-notice retention, compiler component notices, offered-license
expression handling and actual-build inventory checks. The three Cargo reports
are review proposals; unresolved qbzd metadata and the AirPlay header question are
recorded in [licensing.md](licensing.md). No release, image or maintainer message
was published, and no physical Pi was changed. The updated compiler-image notice
export has unit coverage but has not yet been collected into a new delivery bundle.

## CI performance changes

Run `39497717932` reached the former 60-minute limit after 26 of 27 builds; the
last source/notice export was interrupted. The matrix ran 46m21s. Warm librespot
compilation took 0.21–0.25s per profile, but each whole warm build took 111–113s;
the twelve matrix invocations consumed about 22m24s. Runtime/source checks had not
started. These observations distinguish compilation from repeated export work.

A single-thread gzip benchmark used the same 1,031,188,480-byte librespot source
tar payload on Ryzen 7 5800X3D, WSL2, Python 3.13.5/zlib 1.3.1. Level 6 took
11.245s and produced 111,673,756 bytes; level 9 took 30.227s and produced
108,887,186 bytes. Decompressed SHA-256s matched. This measures compression only,
excluding startup, initial decompression and verification; it is not a build timing.

Companion archives now use level 6, and logs time copying, vendoring, metadata,
notice discovery, compression and Debian repacking separately. CI splits selected
profiles into renderer jobs with separate caches. Aggregate verification checks
exact planned coverage and equivalent-recipe binary hashes, then binds release
files to approved hashes. Empty Qobuz selections are omitted; documentation-only
plans skip builds. Normal full verification retains the entire matrix and all
runtime/source checks. The explicit profile-only smoke option validates only its
selected profile and labels the resulting unpublished draft accordingly.
Unit checks cover missing/duplicate reports, recipe/hash mismatches and extra or
modified release files. CI end-to-end savings remain to be measured.

Before the initial 10.2.0 workflow trial, 59 unit tests passed without root or
networking and workflow `actionlint` passed. Local renderer-shard builds passed for
10.3.6 and 10.2.0; their aggregate/hash-binding paths were exercised, including a
Spotify-only 10.2.0 release directory. The initial profile's three component source
exports passed checks and locked Cargo resolution offline. The 10.3.6 bundles also
passed QEMU installation/informational checks. This does not replace a complete
post-change compatibility-matrix run; the requested GitHub trial is profile-only.

The [10.2.0 trial](https://github.com/algielen/moode-renderers-cross-compiler/actions/runs/39510276390)
passed all jobs: 60 unit tests, separate Spotify/AirPlay builds, clean ARM64 runtime
checks, offline sources, aggregate coverage and release file binding. Only Spotify
downloads were published in v0.1.2. Downloaded release assets also matched the
approval, source pin and regenerated license report before publication. This
single-profile run is not a full-matrix performance or compatibility measurement.

## Release-selection validation

The subsequent release-selection change passed 69 unit tests, Python syntax
validation and workflow lint. It was also checked against the actual downloaded
v0.1.2 assets and CI approval. Tests cover published-recipe reuse, first matching
profile selection, pending/unknown clearance, changed features/source/toolchains,
stale review inputs, empty release plans and a Qobuz-only aggregate proof. No
renderer implementation or recipe changed; no new target artifacts were built
for this selector change. Full post-change compatibility validation subsequently
passed in [run 40329433504](https://github.com/algielen/moode-renderers-cross-compiler/actions/runs/40329433504).

The pibuz-only [v0.1.3 release run](https://github.com/algielen/moode-renderers-cross-compiler/actions/runs/40344220862)
passed 70 unit tests, the 10.3.5 build, clean ARM64 runtime checks, offline source
verification and aggregate approval. Before publication, all six downloaded assets
passed exact inventory/checksum checks; the combined bundle matched CI-approved
file hashes, the pinned pibuz commit and the regenerated license-selection report.
The same recipe covers 10.3.6. Its publication receipt prevents redundant rebuilds.

## Original CI validation

The [v0.1.1 verification job](https://github.com/algielen/moode-renderers-cross-compiler/actions/runs/39461501856) passed on 2026-10-20: CLI/failure tests, cache reuse, all 27 profile/renderer builds, and installation plus informational CLI execution of every distinct bundle in clean ARM64 Debian Trixie. QEMU/binfmt was used for these runtime checks. That particular runtime test could not run locally because this `wslc` host lacks ARM binfmt emulation. The minimal runtime image explicitly points apt at its bootstrapped CA bundle for verified HTTPS access to Debian Snapshot.

## eMudhra trust update (2026-10-22)

The compiler and runtime-test CA bundle now come from Debian's security-fixed `ca-certificates` package, independently of the historical compiler snapshot. The compiler keeps Rust 1.90.0/1.94.0 but updates rustup to 1.29.2. The rebuilt compiler passed all 60 CLI/profile tests and rejected all 12 published compromised TLS chains while accepting a valid HTTPS control.

This does **not** patch certificates embedded in historical renderer binaries. Auditing the pinned Cargo locks found `rustls-webpki` 0.103.8/0.103.13 and `webpki-roots` 1.0.4/1.0.6 (with the 0.26.11 compatibility wrapper); these precede the incident fixes 0.103.16 and 1.0.10. Librespot also retains the 0.102.8 webpki branch. Updating these requires separately audited renderer dependency/source changes and newly identified package builds. Historical source commits, locks and package-version contracts remain unchanged here; do not treat rebuilt renderer artifacts as fully remediated. Target machines also need their OS trust stores updated.

The complete local matrix passed: 27 profile/renderer bundles across 12 profiles, including source/notice checksums and equivalent-recipe binary comparisons. All seven distinct ARM64 package bundles installed and passed informational version/help/dependency checks in a disposable compiler container using qemu-aarch64. Service startup was disabled; no Pi or audio playback checks were performed. The clean ARM64 runtime-test image also executed successfully on Docker Desktop using its built-in ARM emulation: all seven distinct package bundles installed and passed their informational version/help/dependency checks. The patched CA package remained installed despite the historical snapshot. Services were blocked with policy-rc.d; no physical Pi or audio playback checks were performed.

## moOde 10.3.8 profile (2026-12-10)

- Audited tag `r1038` (commit `a46b0aa66774f474b1c84d2dc22b23fb7cf904f0`, release notes 2026-12-07): renderer database expects librespot 0.8.0-1moode1, shairport-sync 5.6.2-3moode1, nqptp 1.2.9-1moode1 and pibuz 2.9.0-1moode1; the installer derives the same `*_arm64.deb` filenames. 10.3.8 also adds a Soloist renderer (1.3.10), which this compiler does not package, and its `renderer.php` configures Qobuz only via `pibuz settings set qconnect.*` (no more `pibuz qconnect enable`); pibuz 2.9.0 hides that deprecated verb from `--help`, so `check_help` is now version-aware. `profiles/10.3.8.json` pins pibuz `v2.9.0` (`aaabba7a0ad47f9ca1996d9b02ea695f3ffbafed`), shairport-sync `5.6.2` (`0a34fbda83724cc06266aadcf7c88acc8fef4e7d`) and nqptp `1.2.9` (`ab8fb67483411640fd7f1e193889482f2421c37c`).
- Rebuilt compiler image passed all 72 unit tests (`wslc run --rm --entrypoint python3 moode-cross:local -m unittest discover -s /opt/tests`); `list-profiles` shows 10.3.8 (r1038).
- Full 10.3.8 profile built into a fresh output directory with the warm `moode-build-cache` volume and 8 jobs: 470 s wall clock for the whole `wslc run` (compiler image already built, not included). Cargo's pibuz 2.9.0 release phase took 1 min 40 s on rustc 1.94.0. Manifests, SHA256SUMS, redistribution checks and equivalent-recipe binary agreement passed; per-package ARM64 ELF/interpreter and Debian name/version were verified in-container. Dependencies: pibuz → libasound2t64, libc6, libgcc-s1; nqptp 1.2.9-1moode1 → libc6; shairport-sync 5.6.2-3moode1 → the usual ALSA/Avahi/FFmpeg/libconfig/mosquitto/soxr/ssl set plus adduser/avahi-daemon.
- All three 10.3.8 bundles installed and passed informational `--version`/`--help` and dynamic-library listing under `qemu-aarch64` in a disposable compiler container with service startup disabled (policy-rc.d); pibuz reports `pibuz 2.9.0`. These are not playback or discovery checks.
- Physical Pi check on 2026-12-10 (read-only `inspect-pi` over SSH): Pi 3 Model B Plus, arm64, Trixie, `MOODE=10.3.8 2026-12-07`, and `PLUGIN_qobuz-connect=2.9.0-1moode1` (plus airplay 5.6.2-3moode1, nqptp 1.2.9-1moode1, spotify-connect 0.8.0-1moode1) — "Selected profile matches the Pi." The cross-built `pibuz` binary was uploaded to a temporary `/tmp` directory, ran `--version` (`pibuz 2.9.0`) and `--help` (run/watch/settings present) on the device, and was removed afterward; its dependencies (libasound2t64 1.2.14, libc6 2.41) are present. Qobuz `validated_models` now records `3b+`; librespot/airplay on 10.3.8 remain pending.
- With the user's explicit go on 2026-12-10, `pibuz_2.9.0-1moode1_arm64.deb` was uploaded to `/home/moode/` on that Pi (SHA-256 verified against `SHA256SUMS` on the device) and installed with `sudo moodeutl --installpkg qobuz-connect`: `Setting up pibuz (2.9.0-1moode1)`, `installpkg` exit 0, `dpkg --audit` empty, `dpkg-query` reports `pibuz 2.9.0-1moode1 install ok installed`. The package had not been installed before (fresh 10.3.8 image). The Pi was then rebooted as the installer requests; after the reboot `pibuz --version` on the device prints `pibuz 2.9.0`. The Qobuz renderer service was not started and no moOde setting was changed; the deb remains in `/home/moode/` (moOde's expected `installpkg` location). No playback or discovery test was performed.
