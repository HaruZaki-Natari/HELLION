# Release validation

Automated source/native regression tests are not a phone/game benchmark. No physical-device game launch has been validated for HELLION 0.1 at release preparation time.

## Automated

- Compile and execute Java quick-preset policy checks.
- Parse Android XML, check Thai/English resource parity and independent package/signing configuration.
- Check per-game preset writes only the documented settings in one save; do not silently switch renderer/driver/FG state.
- Confirm no automatic upstream app updater remains in Settings.
- Verify existing first-run theme flow and saved preference wiring, primary red/neutral choices, neutral palette channels, theme-aware library header and adaptive/monochrome controller assets.
- Check every launcher-vector control point, including the horns, fits inside Android's centered 66dp adaptive-icon safe circle; colored and monochrome layers share proportional insets and generated foreground rasters use the same padding.
- Native WFG backend/direct-output/source-snapshot and LSFG disabled/live-enable regression cases inherited from Ludashi.
- Native X11 renderer and frame retirement under address/undefined-behavior sanitizers; critical JNI and controller-wait checks.
- Compile Android Java/Kotlin/C++, verify APK signature, version, label and bundled ARM64 engines/ImageFS/Proton.

## Required physical-device checklist (not yet completed)

- [ ] Install alongside upstream Winlator/Ludashi/BannerHub without replacing any app.
- [ ] Finish runtime extraction and create a fresh x86-64 and Arm64EC container.
- [ ] Launch a legitimately owned test game from its complete folder, both without FG and with each supported FG engine.
- [ ] Verify Vulkan/DisplayX renderer selection and fail-safe FG disabled behavior on actual GPUs.
- [ ] Import a supported user-owned Lossless.dll and test LSFG; test missing/invalid DLL errors.
- [ ] Confirm WARDEN/RIFT/INFERNO settings persist, per-game changes do not alter another game, and container Save/Cancel behaves correctly.
- [ ] Validate Thai/English layouts, portrait/landscape, controller navigation and red/alternative themes.
- [ ] Check colored/themed launcher icons with circle, squircle and other device launcher masks.
- [ ] Validate store login/download/launch with accounts owning the selected games; never publish tokens or copyrighted game data.
- [ ] Validate save backup/restore using disposable saves and retain originals.
- [ ] Test update from 0.1 to a higher version signed with the same private HELLION identity.

## Fair performance comparison

Use the same phone, OS/driver, game build, in-game settings, actual render resolution, cooling and power mode. Measure warm-up and sustained sessions. Record base/render FPS separately from generated/output FPS, 1% lows, latency, thermals and power. Report FG artifacts and crashes. Do not compare generated FPS against another app's base FPS or advertise a universal fastest configuration.
