# Additional components in HELLION 0.2.4

The app keeps the original HELLION 0.1 interface, themes, library, containers
and original frame generation options alongside Demon FG. There is no EMBER assistant, AI client, floating button or
automatic device-tuning feature in this revision.

Open the existing **Settings → Components** page. The added catalog supplies
268 distinct community WCP identities across DXVK, VKD3D, Box64, WOWBox64,
FEXCore, Wine, Proton and D7VK to the existing component manager. Downloads are
on demand and do not automatically select a runtime, change a driver, migrate
a prefix or enable frame generation. Existing component categories and layout
are unchanged. New text and the initial app language are English; later explicit
language choices are preserved.

Metadata comes from the publishers' public feeds and release assets:

- https://github.com/Arihany/WinlatorWCPHub
- https://github.com/The412Banner/Nightlies
- https://github.com/The412Banner/winlator-contents

Each bundled entry was matched to an exact asset, downloaded, checked against
its recorded SHA-256 and size, and inspected for its actual embedded
`profile.json` type and version. Duplicate identities, invalid metadata and
known repacks with unclear proprietary provenance were excluded. In-app curated
downloads are checked again before using the existing WCP installer. Legacy
and custom feeds remain separate and are not represented as pinned downloads.

An asset hash establishes identity, not author trust, legal provenance, GPU
support, compatibility or performance. Newest does not mean fastest. Keep a
known-working runtime and back up saves and prefixes before changing versions.
This is not a complete BannerHub/GameHub engine merger.

To refresh the snapshot and run host checks:

```sh
python3 tools/refresh_components.py --audit-packages "$TMPDIR/hellion-wcp-profiles"
python3 tools/test_hellion.py
```

Refreshing all entries transfers several GB on the maintainer's machine. Users
download only a selected package. Packages are not bundled into the APK.

Freedreno is Mesa's open-source OpenGL driver for supported Qualcomm Adreno
GPUs. Turnip is the related Vulkan driver. They are not Wine, frame generation
or drivers for Mali GPUs. Reference: https://docs.mesa3d.org/drivers/freedreno.html

The withdrawn local 0.2-dev preview was reported to crash on launch. The exact
exception was not captured; compilation alone did not establish device
compatibility. Do not distribute that preview as a working replacement. The
replacement must retain the app ID and signing certificate and use versionCode
greater than 2 so testing it does not require uninstalling and losing app data.
Physical launch and game tests must still be performed on a device.
