Renderer downloads for **moOde @MOODE_PROFILE@, Trixie ARM64**:

@PACKAGES@

@REUSED_PACKAGES@

Assets: the renderer `.deb` package(s) with their `*_sources.tar.gz` and
`*_notices.tar.gz` companions, the combined renderer archive, `SHA256SUMS` and
`license-selections.json`. Verify downloads against `SHA256SUMS`.

General usage, supported Pi models, validation status and licensing/notice
requirements are documented in this repository, not repeated here: see
[README.md](https://github.com/algielen/moode-renderers-cross-compiler/blob/main/README.md),
[docs/licensing.md](https://github.com/algielen/moode-renderers-cross-compiler/blob/main/docs/licensing.md)
and
[docs/validation.md](https://github.com/algielen/moode-renderers-cross-compiler/blob/main/docs/validation.md).

Known limitation specific to these binaries: they retain their pinned historical
TLS dependencies, which the compiler certificate-trust update does not patch; see
the trust audit in
[docs/validation.md](https://github.com/algielen/moode-renderers-cross-compiler/blob/main/docs/validation.md#emudhra-trust-update-2026-10-22).
