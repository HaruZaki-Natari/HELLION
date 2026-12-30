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
- `MappedControllerMotionTest` checks virtual pad detection before the first draw, a neutral startup frame, button down/up events, keyboard-only profiles and an open reader across profile switches.
- Check that multi-touch movement reaches every control holding that pointer, not idle controls. A batched physical joystick event must publish only the current stick, D-pad and trigger values, with the existing dead zones.
- Compile Android Java/Kotlin/C++, verify APK signature, version, label and bundled ARM64 engines/ImageFS/Proton.

## Demon FG

This opt-in engine uses an independent Vulkan 1.1 compute shader. It estimates a midpoint from two real frames using sparse block matching on 16×16 tiles. It keeps the older pixel when motion is uncertain or the pixel is stationary. Small objects, odd-pixel displacements, fast pans and disocclusions can still judder or show artifacts. It does not change game simulation speed, input polling, resolution, driver, or the other engines' multiplier, target and quality settings.

The scheduler inserts at most one frame per pair, targets the lower of 60 FPS and the reported refresh rate, and never throttles faster real frames. It starts near 24 real FPS, backs off below 20, and skips duplicate redraws, missing pairs and long gaps. If timestamp queries are available, two consecutive measured dispatches over 20% of the smoothed source interval (budget clamped to 3.5–7.5 ms) suspend interpolation for one second. This is a dispatch-time guard, not a thermal sensor or an end-to-end latency measurement.

Run `python3 app/src/main/cpp/winlator/renderer/vulkan/demonfg/tests/test_demon.py` with a C++17 compiler, Vulkan headers, `glslangValidator` and `spirv-val`. Set `VULKAN_HEADERS` for nonstandard include paths. Setting `DEMON_VULKAN_LIBRARY` to a local Vulkan loader library additionally runs offscreen image checks at 963×541 and 1600×720. Synthetic shader timings exclude gameplay, composition and presentation.

Build both `libvulkan_renderer.so` and `libludashix11.so` from source before packaging. Do not use the 0.2.3 prebuilt renderer libraries for this feature. Run `python3 tools/verify_demon_apk.py path/to/app.apk` with the same `glslangValidator` used by CMake. This checks for the exact compiled shader in both ARM64 libraries, not that the game activates it.

In a test container and a separate shortcut, verify cold start and live switches between Off, ZeroFG, LSFG with valid shaders, WFG and Demon FG. Check that custom settings survive switching back, that DisplayX does not silently activate a substitute for Demon FG, and that unsupported surfaces fall back to real frames. Test rotation and resume before comparing sustained gameplay with FG off.

## Required physical-device checklist (not yet completed)

- [ ] Install alongside upstream Winlator/Ludashi/BannerHub without replacing any app.
- [ ] Finish runtime extraction and create a fresh x86-64 and Arm64EC container.
- [ ] Launch a legitimately owned test game from its complete folder, both without FG and with each supported FG engine.
- [ ] Verify Vulkan/DisplayX renderer selection and fail-safe FG disabled behavior on actual GPUs.
- [ ] Import a supported user-owned Lossless.dll and test LSFG; test missing/invalid DLL errors.
- [ ] Confirm WARDEN/RIFT/INFERNO settings persist, per-game changes do not alter another game, and container Save/Cancel behaves correctly.
- [ ] Validate Thai/English layouts, portrait/landscape, controller navigation and red/alternative themes.
- [ ] In a shortcut's Input settings choose Virtual Gamepad, enable XInput alone and cold-start an XInput game. Check Start, A/B, both sticks, the D-pad and triggers without opening the sidebar first.
- [ ] Switch Input to Disabled and back during play. Check for stuck buttons, try a buttons-only profile, then restart after renaming another profile. Verify the saved selection and customized layout survive a signed update.
- [ ] With the overlay disabled, verify a physical controller, mouse and keyboard independently. Repeat the touchscreen test with a DirectInput game and matching settings.
- [ ] Drag both sticks while pressing a third button, lift one finger, then slide across swipe-enabled buttons. Verify touchpad fallback, haptics on/off, mouse hover and stick recentering with a physical pad. Compare against the previous APK under the same load.
- [ ] Check colored/themed launcher icons with circle, squircle and other device launcher masks.
- [ ] Validate store login/download/launch with accounts owning the selected games; never publish tokens or copyrighted game data.
- [ ] Validate save backup/restore using disposable saves and retain originals.
- [ ] Test update from 0.1 to a higher version signed with the same private HELLION identity.

## Fair performance comparison

Use the same phone, OS/driver, game build, in-game settings, actual render resolution, cooling and power mode. Measure warm-up and sustained sessions. Record base/render FPS separately from generated/output FPS, 1% lows, latency, thermals and power. Report FG artifacts and crashes. Do not compare generated FPS against another app's base FPS or advertise a universal fastest configuration.
