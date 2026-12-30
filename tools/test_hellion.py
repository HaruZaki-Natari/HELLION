#!/usr/bin/env python3
import os
import json
import hashlib
import io
from pathlib import Path
import re
import subprocess
import tempfile
import tarfile
import unittest
import zipfile
from unittest import mock
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "app/src/main/java/com/winlator/cmod"
RESOURCES = ROOT / "app/src/main/res"


class HellionTests(unittest.TestCase):
    def test_refresh_reads_embedded_identity_after_verifying_archive(self):
        from refresh_components import inspect_archive
        profile = {"type": "DXVK", "versionName": "3.2.1-arm64ec", "versionCode": 12, "description": "Community test fixture"}
        payload = json.dumps(profile).encode()
        buffer = io.BytesIO()
        with tarfile.open(fileobj=buffer, mode="w:xz") as archive:
            member = tarfile.TarInfo("profile.json")
            member.size = len(payload)
            archive.addfile(member, io.BytesIO(payload))
        data = buffer.getvalue()
        entry = {"type": "DXVK", "verName": "Display-name-from-feed", "verCode": 0,
                 "remoteUrl": "https://github.com/Arihany/WinlatorWCPHub/releases/download/DXVK/example.wcp",
                 "sha256": hashlib.sha256(data).hexdigest(), "downloadSize": len(data)}
        with tempfile.TemporaryDirectory(prefix="hellion-catalog-", dir=os.environ.get("TMPDIR")) as directory:
            with mock.patch("refresh_components.urlopen", return_value=io.BytesIO(data)):
                actual = inspect_archive(entry, Path(directory))
            self.assertEqual((actual["verName"], actual["verCode"]), ("3.2.1-arm64ec", 12))
            self.assertEqual(actual["catalogLabel"], entry["verName"])
            self.assertTrue(actual["archiveProfileVerified"])
            with mock.patch("refresh_components.urlopen", side_effect=AssertionError("Cached archive should not download twice")):
                self.assertEqual(inspect_archive(entry, Path(directory)), actual)
            with self.assertRaisesRegex(ValueError, "Unexpected package type"):
                inspect_archive(dict(entry, type="Wine"), Path(directory))
        for invalid in (dict(entry, sha256="0" * 64), dict(entry, downloadSize=len(data) - 1), dict(entry, downloadSize=len(data) + 1)):
            with tempfile.TemporaryDirectory(prefix="hellion-bad-catalog-", dir=os.environ.get("TMPDIR")) as directory:
                with mock.patch("refresh_components.urlopen", return_value=io.BytesIO(data)), self.assertRaises(ValueError):
                    inspect_archive(invalid, Path(directory))
                self.assertFalse(list(Path(directory).glob("*.json")))

    def test_component_download_integrity(self):
        with tempfile.TemporaryDirectory(prefix="hellion-features-", dir=os.environ.get("TMPDIR")) as directory:
            sources = [SOURCE / "hellion/ComponentIntegrity.java"]
            subprocess.run(["javac", "-d", directory, *map(str, sources), str(ROOT / "tools/java/HellionFeaturesCheck.java")], check=True)
            subprocess.run(["java", "-cp", directory, "HellionFeaturesCheck", directory], check=True)

    def test_catalog_has_pinned_mobile_assets_without_duplicates(self):
        from refresh_components import REPOSITORIES, TYPES, build_catalog
        catalog = json.loads((ROOT / "app/src/main/assets/hellion/components.json").read_text())
        self.assertGreater(len(catalog), 100)
        self.assertEqual({entry["type"] for entry in catalog}, TYPES)
        self.assertEqual(len(catalog), len({(entry["type"], entry["verName"], entry["verCode"]) for entry in catalog}))
        for entry in catalog:
            self.assertTrue(entry["archiveProfileVerified"])
            self.assertRegex(entry["sha256"], r"^[a-f0-9]{64}$")
            self.assertGreater(entry["downloadSize"], 0)
            self.assertIn(entry["publisher"], REPOSITORIES)
            self.assertTrue(entry["remoteUrl"].startswith("https://github.com/" + entry["publisher"] + "/releases/download/"))
            self.assertRegex(entry["remoteUrl"], r"\.wcp(?:\.(?:xz|zst))?$")
        sample = catalog[0]
        asset = {"digest": "sha256:" + sample["sha256"], "size": sample["downloadSize"], "updated_at": sample["publishedAt"]}
        releases = {sample["remoteUrl"]: (asset, {"html_url": sample["source"]})}
        self.assertEqual(len(build_catalog([(sample["publisher"], [sample, sample])], releases)), 1)
        self.assertFalse(build_catalog([(sample["publisher"], [dict(sample, type="Turnip")])], releases))
        self.assertFalse(build_catalog([(sample["publisher"], [dict(sample, verName="../escape")])], releases))
        self.assertFalse(build_catalog([(sample["publisher"], [sample])], {}))

    def test_experimental_assistant_and_tuning_are_removed(self):
        removed = ("HellionAssistant", "HellionAiClient", "HellionAdvisor", "TuningTransaction")
        for path in SOURCE.rglob("*"):
            if path.suffix in (".kt", ".java"):
                text = path.read_text()
                for name in removed:
                    self.assertNotIn(name, text, str(path))
        self.assertFalse((RESOURCES / "values/hellion_assistant.xml").exists())
        self.assertFalse((RESOURCES / "values/hellion_ids.xml").exists())

    def test_replacement_is_an_in_place_update_with_one_release_apk(self):
        gradle = (ROOT / "app/build.gradle").read_text()
        self.assertIn('versionCode 6', gradle)
        self.assertIn('versionName "0.2.4"', gradle)
        self.assertIn('"io.hellion.gaming"', gradle)
        workflow = (ROOT / ".github/workflows/hellion.yml").read_text()
        publish = workflow.split('gh release create "$TAG"', 1)[1]
        self.assertIn('release/HELLION-0.2.4-arm64-v8a.apk', publish)
        self.assertIn("versionCode='6' versionName='0.2.4'", workflow)
        self.assertIn('python3 tools/verify_demon_apk.py "$APK"', workflow)
        self.assertIn('2f553d3dd7e58dbbc76e652a1cae3d5bee990fa4cbe0d3438ea9671e99c6bc15', workflow)
        self.assertIn('releases/download/v0.2.4/HELLION-0.2.4-arm64-v8a.apk', (ROOT / 'RELEASE_NOTES.md').read_text())
        self.assertNotIn('release/SHA256SUMS.txt', publish)
        self.assertNotIn('HELLION-0.1-arm64-v8a', workflow)

    def test_original_library_theme_and_components_ui_are_restored(self):
        originals = {
            "ContainersFragment.java": "7c465a648c8e9bbb2f27705d486a9328d5b550e774998c721b7f1747c3c4c9dd",
            "hellion/HellionChrome.kt": "5937a91fd6367b465b28693cc7123fcc3ccc86cd1d854b9be7598786e2242bdb",
            "ui/theme/WinZTheme.kt": "70fea5620f5c538e0fd4caaec41aeb39a9edeef738c6946a34fbfd05e7e06e9c",
            "ui/onboarding/OnboardingComponentsUi.kt": "3f8d91ecc74fb9b989850aad89003f54a577eb25e7fcc92b1b6ffa18c4e6c47f",
            "ui/onboarding/OnboardingComposeHost.kt": "087ace44b4a5545bdd4dc52a464c4232ba8616ed6938fbfc012b6dac4f3882f7",
        }
        for name, expected in originals.items():
            text = (SOURCE / name).read_text().rstrip() + "\n"
            self.assertEqual(hashlib.sha256(text.encode()).hexdigest(), expected, name)

    def test_new_ui_uses_english_default_without_resetting_selected_locale(self):
        language = (SOURCE / "ui/settings/AppLanguageSettings.kt").read_text()
        self.assertIn('if (AppCompatDelegate.getApplicationLocales().isEmpty) select("en")', language)
        self.assertIn('"hellion_language_initialized"', language)
        for name in ("MainActivity.java", "OnboardingActivity.java"):
            self.assertIn("AppLanguageSettings.ensureEnglishDefault(this)", (SOURCE / name).read_text())
        for name in ("HellionCatalog.java", "ComponentIntegrity.java"):
            self.assertNotRegex((SOURCE / "hellion" / name).read_text(), r"[\u0e00-\u0e7f]")

    def test_preset_runtime_policy(self):
        with tempfile.TemporaryDirectory(prefix="hellion-", dir=os.environ.get("TMPDIR")) as directory:
            subprocess.run(["javac", "-d", directory,
                            str(SOURCE / "hellion/HellionPreset.java"),
                            str(ROOT / "tools/java/HellionPresetCheck.java")], check=True)
            subprocess.run(["java", "-cp", directory, "HellionPresetCheck"], check=True)

    def test_branding_and_translations(self):
        base = ET.parse(RESOURCES / "values/hellion.xml").getroot()
        thai = ET.parse(RESOURCES / "values-th/hellion.xml").getroot()
        self.assertEqual({item.attrib["name"] for item in base}, {item.attrib["name"] for item in thai})
        for resource in RESOURCES.rglob("*.xml"):
            ET.parse(resource)
        namespaces = {"android": "http://schemas.android.com/apk/res/android"}
        manifest = ET.parse(ROOT / "app/src/main/AndroidManifest.xml").getroot()
        application = manifest.find("application")
        self.assertEqual(application.get("{" + namespaces["android"] + "}label"), "@string/app_name")
        build = (ROOT / "app/build.gradle").read_text()
        self.assertIn('versionName "0.2.4"', build)
        self.assertIn('"io.hellion.gaming"', build)
        self.assertNotIn("signingConfigs.upstream", build)

    def test_presets_do_not_enable_fg_or_change_drivers(self):
        source = (SOURCE / "ui/shortcut/ShortcutEditorV2.kt").read_text()
        method = source.split("fun applyHellionPreset(", 1)[1].split("\n    }", 1)[0]
        keys = re.findall(r'shortcut.putExtra\("([^"]+)"', method)
        self.assertEqual(keys, ["screenSize", "box64Preset", "fexcorePreset", "frameGenFlowScale"])
        self.assertEqual(method.count("save()"), 1)
        container = (SOURCE / "ui/container/ContainerEditorV2.kt").read_text()
        panel = container.split('item(key = "hellion-tuning")', 1)[1].split('item(key = "video-0")', 1)[0]
        self.assertNotIn("frameGenEnabled =", panel)
        self.assertNotIn("graphicsDriver =", panel)
        self.assertNotIn("renderer =", panel)

    def test_no_upstream_app_updater_in_settings(self):
        source = (SOURCE / "ui/settings/SettingsComposeHost.kt").read_text()
        self.assertNotIn("UpstreamUpdates.available(", source)
        self.assertNotIn("UpstreamUpdates.show(", source)
        self.assertIn("https://github.com/HaruZaki-Natari/HELLION/releases", source)

    def test_framegen_implementations_retained(self):
        renderer = ROOT / "app/src/main/cpp/winlator/renderer/vulkan"
        for relative in ("lsfg/vkr_lsfg.cpp", "lsfg/lsfg_pacer.cpp", "wfg/vkr_wfg.cpp"):
            self.assertTrue((renderer / relative).is_file(), relative)
        settings = (SOURCE / "ui/settings/FrameGenerationSettings.kt").read_text()
        for engine in ("ZeroFG", "WFG", "LSFG"):
            self.assertIn(engine, settings)
        self.assertIn("LosslessScaling.STATUS_OK", settings)

    def test_demon_apk_requires_both_current_renderers(self):
        from verify_demon_apk import verify_renderers
        shader = b'\x03\x02\x23\x07new-midpoint'
        for legacy, native in [(shader, shader), (shader, b'old'), (b'old', shader), (shader, None)]:
            with self.subTest(legacy=legacy, native=native):
                buffer = io.BytesIO()
                with zipfile.ZipFile(buffer, 'w') as package:
                    package.writestr('lib/arm64-v8a/libvulkan_renderer.so', b'legacy' + legacy)
                    if native:
                        package.writestr('lib/arm64-v8a/libludashix11.so', b'native' + native)
                if legacy == native == shader:
                    verify_renderers(buffer, shader)
                else:
                    with self.assertRaises(ValueError):
                        verify_renderers(buffer, shader)

    def test_demon_is_an_opt_in_fourth_engine(self):
        settings = (SOURCE / 'ui/settings/FrameGenerationSettings.kt').read_text()
        self.assertIn('"ZeroFG", "LSFG", "WFG",', settings)
        self.assertIn('if (isDisplayX) "zerofg"', settings)
        self.assertIn('"demonfg"', settings)
        for file in ('ui/shortcut/ShortcutEditorV2.kt', 'ui/container/ContainerEditorV2.kt'):
            editor = (SOURCE / file).read_text()
            self.assertIn('"demonfg" -> "demonfg"', editor)
            self.assertIn('getExtra("frameGenEngine", "zerofg")', editor)
            self.assertIn('getExtra("frameGen", "0")', editor)
        for file in ('widget/NativeX11View.java', 'widget/VulkanXServerView.java'):
            view = (SOURCE / file).read_text()
            for name, number in [('wfg', 1), ('zerofg', 2), ('demonfg', 3)]:
                self.assertRegex(view, rf'if \("{name}"\.equals\(\w+\)\) return {number};')
        activity = (SOURCE / 'XServerDisplayActivity.java').read_text()
        self.assertIn('"demonfg".equals(eng)) return 4', activity)
        self.assertIn('pos == 4 ? "demonfg"', activity)

    def test_first_run_reuses_theme_step_and_saved_preference(self):
        onboarding = (SOURCE / "ui/onboarding/OnboardingThemeUi.kt").read_text()
        self.assertIn("WinlatorThemeChoices(", onboarding)
        self.assertIn("WinlatorThemeManager.setTheme(context, it)", onboarding)
        self.assertIn("hellion_appearance_title", onboarding)
        host = (SOURCE / "ui/onboarding/OnboardingComposeHost.kt").read_text()
        self.assertIn("else OnboardingPage.Theme", host)
        manager = (SOURCE / "ui/theme/WinZTheme.kt").read_text()
        self.assertIn('.putString(PREF_KEY, theme.id)', manager)
        self.assertIn('prefs.getString(PREF_KEY,', manager)

    def test_red_and_neutral_themes_are_primary_choices(self):
        picker = (SOURCE / "ui/theme/WinlatorThemePicker.kt").read_text()
        choices = picker.split("private val selectableThemes =", 1)[1].split("@Composable", 1)[0]
        self.assertLess(choices.index("WinlatorThemeType.RED"), choices.index("WinlatorThemeType.BLACK"))
        for theme in ("BLACK", "AMOLED", "WHITE", "SYSTEM"):
            self.assertIn("WinlatorThemeType." + theme, choices)
        manager = (SOURCE / "ui/theme/WinZTheme.kt").read_text()
        neutral = manager.split("private val BlackColors =", 1)[1].split("private val WhiteColors =", 1)[0]
        colors = re.findall(r"(?:primary|primaryContainer|background|surface) = Color\(0xFF([0-9A-F]{6})\)", neutral)
        self.assertGreaterEqual(len(colors), 5)
        for color in colors:
            channels = [int(color[index:index + 2], 16) for index in (0, 2, 4)]
            self.assertLessEqual(max(channels) - min(channels), 10, color)

    def test_library_header_respects_selected_palette(self):
        chrome = (SOURCE / "hellion/HellionChrome.kt").read_text()
        header = chrome.split("internal fun HellionLibraryHeader(", 1)[1].split("internal fun HellionTuningCard(", 1)[0]
        self.assertIn("colors.primaryContainer, colors.surface", header)
        self.assertNotRegex(header, r"Color\(0x")
        self.assertIn("R.drawable.hellion_monochrome", header)

    def test_controller_branding_has_themed_and_adaptive_assets(self):
        for name in ("hellion_mark.xml", "hellion_monochrome.xml"):
            icon = ET.parse(RESOURCES / "drawable" / name).getroot()
            self.assertEqual(icon.attrib["{http://schemas.android.com/apk/res/android}viewportWidth"], "256")
            self.assertGreaterEqual(len(icon), 2)
        for variant in ("ic_launcher.xml", "ic_launcher_round.xml"):
            icon = ET.parse(RESOURCES / "mipmap-anydpi-v33" / variant).getroot()
            self.assertIsNotNone(icon.find("monochrome"))

    def test_launcher_horns_stay_inside_adaptive_safe_zone(self):
        android = "{http://schemas.android.com/apk/res/android}"
        layers = (
            ("mipmap-anydpi-v26/ic_launcher_foreground.xml", "hellion_mark.xml"),
            ("drawable/hellion_launcher_monochrome.xml", "hellion_monochrome.xml"),
        )
        for relative, mark in layers:
            inset = ET.parse(RESOURCES / relative).getroot()
            self.assertEqual(inset.tag, "inset")
            padding = float(inset.attrib[android + "inset"].removesuffix("%")) / 100
            self.assertAlmostEqual(padding, (108 - 66) / (2 * 108), places=6)
            scale = 108 * (1 - 2 * padding) / 256
            vector = ET.parse(RESOURCES / "drawable" / mark).getroot()
            for path in vector:
                data = path.attrib[android + "pathData"]
                self.assertFalse(set(re.findall(r"[A-Za-z]", data)) - set("MLCZ"))
                coordinates = [float(number) for number in re.findall(r"-?\d+(?:\.\d+)?", data)]
                self.assertEqual(len(coordinates) % 2, 0)
                for horizontal, vertical in zip(coordinates[::2], coordinates[1::2]):
                    radius_squared = ((horizontal - 128) * scale) ** 2 + ((vertical - 128) * scale) ** 2
                    self.assertLessEqual(radius_squared, 33 ** 2, mark)
        for variant in ("ic_launcher.xml", "ic_launcher_round.xml"):
            adaptive = ET.parse(RESOURCES / "mipmap-anydpi-v33" / variant).getroot()
            self.assertEqual(adaptive.find("monochrome").attrib[android + "drawable"],
                             "@drawable/hellion_launcher_monochrome")


if __name__ == "__main__":
    unittest.main(verbosity=2)
