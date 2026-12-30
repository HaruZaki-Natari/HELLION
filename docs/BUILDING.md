# Building HELLION

## Toolchain

- Linux build host, JDK 17, Python 3, CMake 3.22.1+, C/C++ toolchain.
- Android SDK platform 35, build-tools 35.0.0, NDK **29.0.14206865**.
- Gradle wrapper **8.10.2**, Android Gradle Plugin **8.8.0**, Kotlin **2.0.21**.
- Rust Android target `aarch64-linux-android` for the inherited Steam launcher.
- Native shader/tool preparation: `.github/scripts/prepare-native-tools.sh`.
- Clone with `git clone --recurse-submodules`; existing clones run `git submodule update --init --recursive`.

The native Android/Termux environment can run `python tools/test_hellion.py`, but cannot directly execute Google's Linux x86-64 SDK/NDK compiler binaries. Use GitHub Actions or an appropriate Linux workstation for the full APK.

```sh
python3 tools/test_hellion.py
bash .github/scripts/prepare-native-tools.sh
bash .github/scripts/prepare-steam-launcher.sh
bash gradlew assembleDebug --no-daemon --max-workers=2 --no-configuration-cache
```

CI downloads the exact Gradle ZIP with a checksum-verified fallback. Runtime downloads retain the upstream checksum validation. The first full build needs several GB and network access. Inherited Robolectric test drift is not hidden: this release runs selected native regression tests and HELLION checks, not the full Android unit-test suite.

## Signing

Do not use upstream/GameHub/BannerHub keys. `python3 tools/configure_signing.py --repo OWNER/HELLION` creates or reuses a private local PKCS12 identity **outside the checkout** and writes `HELLION_KEYSTORE_B64` and `HELLION_STORE_PASSWORD` to GitHub Actions Secrets through authenticated `gh`.

The script keeps private local signing files under `~/.local/share/hellion-signing`. Back that directory up securely: losing it prevents updating existing installations under the same identity. Never upload it as an artifact or commit it.

For a local signed release, set `HELLION_KEYSTORE_PATH` to the private PKCS12 path and `HELLION_STORE_PASSWORD` through a secret manager/environment; alias `hellion`, then `bash gradlew assembleRelease`. Missing signing configuration fails instead of substituting an unrelated signing key.

## Release pipeline

`.github/workflows/hellion.yml` verifies HELLION resources/presets, native FG regression cases, native X11/sanitizers, then builds and verifies a signed full APK. Only trusted push/tag/manual builds receive signing secrets. Pull requests only run verification and do not publish or access signing keys.

Branch builds upload an artifact. The matching version tag can publish a GitHub prerelease after checks pass. An existing release is not replaced. Do not move a published tag; use a new version for fixes. When publishing a tested artifact manually, use `--target` with the corresponding source commit.

Tag `v0.2.4`, version `0.2.4`, code `6`, application ID `io.hellion.gaming`. Rebuild both ARM64 renderers with the NDK; do not reuse the 0.1 or 0.2.3 renderer libraries. CI checks the signing certificate, component catalog and embedded Demon FG shader before publishing the APK. The Java/JNI namespace deliberately remains upstream-compatible. Future releases must increase both app version and code, workflow filenames and checksum verification expectations.
