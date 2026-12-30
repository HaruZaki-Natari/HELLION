# HELLION 0.1 — Crimson Awakening

**Public early-access release / รุ่นทดสอบสาธารณะ · 2026-12-30**

This is a complete native Android application based on Winlator Ludashi, not a UI-only prototype. ARM64, Android 9+. Package: `io.hellion.gaming`.

## Included

- Original horned demon-controller identity and native Runtime Arsenal library header, with safe-zone-padded colored/themed launcher artwork so the horns fit adaptive masks.
- Redesigned existing first-run theme picker with live previews: CRIMSON black/red, OBSIDIAN neutral black/silver, MIDNIGHT OLED pure black, plus existing light/system/custom choices. Selection persists and can be changed in Settings; the library header follows it without forcing red accents.
- Native Wine/Proton, Box64/FEX, containers, game library, controller support, components and save tools inherited from Ludashi.
- Existing ZeroFG/WFG/LSFG renderer integration retained. LSFG requires your own supported, legitimately obtained `Lossless.dll`; it is not distributed here.
- WARDEN 720p / RIFT 720p / INFERNO 540p presets connected to real per-game and container settings, with explicit confirmation. Presets keep renderer, drivers, FG enable state and multiplier unchanged.
- Independent app identity, private HELLION signing key, separate default external directory and official HELLION release link instead of the upstream application updater.
- Automated resource/preset checks, native framegen regression checks, sanitizer-enabled native X11 checks and APK packaging/signature checks in Actions.

## Important limits

**No claim of "fastest", guaranteed FPS, universal compatibility or on-device game validation.** Frame generation output is not game simulation FPS. INFERNO trades image quality and potentially compatibility for a lower rendering workload.

BannerHub **3.8.1** was reviewed, but its GameHub engine, private libraries/AI FG and Amazon integration **are not merged**. Steam/GOG/Epic/itch.io features here are inherited from Ludashi. This release does not copy BannerHub/GameHub APKs, proprietary libraries or signing keys.

Use your own legally obtained games and keep a separate backup of saves. Keep existing Winlator/BannerHub apps: HELLION does not migrate private app data. It does not bypass DRM/anti-cheat.

Download `HELLION-0.1-arm64-v8a.apk` and verify `SHA256SUMS.txt`. Source for this build is attached by GitHub under this release tag; third-party provenance and inherited binary-source limitations are documented in `docs/UPSTREAM.md` and `THIRD_PARTY_NOTICES.txt`.
