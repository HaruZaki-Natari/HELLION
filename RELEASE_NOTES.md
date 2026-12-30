### [Download HELLION 0.2.4 APK — Android ARM64](https://github.com/HaruZaki-Natari/HELLION/releases/download/v0.2.4/HELLION-0.2.4-arm64-v8a.apk)

**Pre-release · Android 9 or newer.** Install only `HELLION-0.2.4-arm64-v8a.apk`. The source ZIP and TAR archives are not installers. Back up your saves and containers, then update without uninstalling HELLION.

### Try Demon FG (Experimental)

In **Video**, select the **Vulkan** renderer, choose **Frame generation engine → Demon FG · 2x (Experimental)** and turn it on. No DLL required. This is a fourth option, not a replacement for ZeroFG, LSFG or WFG. It is not available on DisplayX.

It inserts at most one frame between real frames, targeting up to 60 displayed FPS. This does not double game simulation speed. If you see ghosting, uneven motion or higher input latency, switch it off or return to your previous engine.

### What's new since 0.1

- Restore the selected touch profile before game launch and recognize custom layouts with only gamepad buttons. For touch controls, select **Virtual Gamepad** in your shortcut's **Input** settings.
- Reduce redundant work during multi-touch and physical controller movement. Keep the original renderer, driver and frame generation settings.
- Choose from 268 on-demand component packages in **Settings → Components**, including DXVK, VKD3D, Box64, FEXCore, Wine and Proton. Curated downloads are checked against their size and SHA-256.
- Keep the original themes and library. English is the default for new installations. No experimental AI assistant or automatic tuning.

### Testing status

Offscreen Vulkan tests on a Mali-G57 covered still images, horizontal and diagonal motion, a fixed HUD and scene cuts at 963×541 and 1600×720. These are synthetic tests, not gameplay benchmarks. App launch, in-game performance and controller compatibility still need device testing.

<details>
<summary>Technical details</summary>

Package `io.hellion.gaming` · Version `0.2.4` · Code `6` · Same HELLION signing identity.

Both ARM64 renderers are rebuilt from source. LSFG requires your own compatible DLL. See `docs/COMPONENT_CATALOG.md`, `docs/UPSTREAM.md` and `THIRD_PARTY_NOTICES.txt` for sources and notices.

</details>
