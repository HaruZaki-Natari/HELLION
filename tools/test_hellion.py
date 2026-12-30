#!/usr/bin/env python3
import os
from pathlib import Path
import re
import subprocess
import tempfile
import unittest
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "app/src/main/java/com/winlator/cmod"
RESOURCES = ROOT / "app/src/main/res"


class HellionTests(unittest.TestCase):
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
        self.assertIn('versionName "0.1"', build)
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
