# Provenance and integration boundaries

## Native runtime base

- Upstream: `https://github.com/StevenMXZ/Winlator-Ludashi`
- Exact base: `cf86c56312500e6a0a1bdc68db803c43a38917e6`, branch `5.0`, app version `5.1`.
- Fork created and HELLION modifications started: **2026-12-30**.
- GPL-3.0 project license and inherited `THIRD_PARTY_NOTICES.txt` are preserved.
- This public fork retains upstream history. Compare the base commit with the release tag to identify every modified file. No upstream author is represented as the HELLION maintainer.

Unmodified native runtime, library/store integrations, renderer/frame-generation implementations and component management are inherited from Ludashi, not original HELLION implementations. HELLION adds branding, default theme, quick-tuning integrations, an independent application/signing identity, update isolation and a release pipeline.

Java/JNI namespace remains `com.winlator.cmod` intentionally; application ID is separately `io.hellion.gaming`. Upstream already supports configurable application IDs. Runtime directories are resolved from Android app files paths. Physical-device installation/extraction/launch validation remains required.

## BannerHub 3.8.1 review

- Requested release: `https://github.com/The412Banner/BannerHub/releases/tag/v3.8.1`.
- Repository: `https://github.com/The412Banner/BannerHub`.
- Reviewed public repository/release metadata on **2026-12-30**. Metadata did not identify a repository license. This is not a legal conclusion about every individual file or dependency.
- The repository describes GameHub extensions via APK/smali patching. HELLION does not redistribute its patched APK, keys, smali or GameHub runtime.
- Reviewed functional concepts: unified local/store library, component management, per-game settings and frame generation.
- **Not integrated:** proprietary GameHub engine, `libGameScopeVK.so`, GameHub AI FG, Amazon store, account/data migration, and vendor-game package-name spoofing.

HELLION implements original UI/tuning additions on Ludashi's existing native runtime. It must not be marketed as a complete binary merge of both applications.

## Runtime binaries and corresponding source

The inherited build downloads ImageFS, Proton, Freedreno and component tools from URLs pinned with hashes in `app/build.gradle`; source versions/build provenance are controlled by their upstream publishers. Existing archives, libraries, licenses and notices are retained. Source components are under `app/src/main/cpp`, including pinned `adrenotools` submodule; inherited libraries also exist under `app/src/main/jniLibs` and archives under `app/src/main/assets`.

This release does not claim every inherited prebuilt binary has been independently rebuilt or reproducibly matched to source by HELLION. See `THIRD_PARTY_NOTICES.txt`, `app/src/main/assets/licenses`, upstream repository history and upstream component release pages for their available source and notices. Audit unresolved binary/source mappings before making a stronger supply-chain or complete-source claim.

## Frame generation

ZeroFG/WFG/LSFG are upstream implementations and remain renderer-dependent. LSFG's shader importer requires a supported user-provided Lossless Scaling DLL. No proprietary DLL/shader cache is bundled by HELLION. The quick-tuning profiles do not enable FG or switch its engine, renderer, target FPS or multiplier.

No performance ranking or game compatibility conclusion follows from source inspection or passing CI.
