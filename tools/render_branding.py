#!/usr/bin/env python3
from pathlib import Path
import re
import xml.etree.ElementTree as ET
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
ANDROID = "{http://schemas.android.com/apk/res/android}"
SIZE = 2048
SCALE = SIZE / 256


def polygons(path):
    tokens = re.findall(r"[MLCZ]|-?\d+(?:\.\d+)?", path)
    cursor = 0
    points = []
    current = (0, 0)
    while cursor < len(tokens):
        command = tokens[cursor]
        cursor += 1
        if command in ("M", "L"):
            current = (float(tokens[cursor]), float(tokens[cursor + 1]))
            cursor += 2
            points.append(current)
        elif command == "C":
            values = [float(value) for value in tokens[cursor:cursor + 6]]
            cursor += 6
            for step in range(1, 41):
                fraction = step / 40
                inverse = 1 - fraction
                points.append(tuple(
                    inverse ** 3 * current[axis] + 3 * inverse ** 2 * fraction * values[axis]
                    + 3 * inverse * fraction ** 2 * values[axis + 2] + fraction ** 3 * values[axis + 4]
                    for axis in (0, 1)))
            current = tuple(values[4:6])
        elif command == "Z":
            yield points
            points = []
        else:
            raise ValueError(command)


def main():
    directory = ROOT / "assets/branding"
    directory.mkdir(parents=True, exist_ok=True)
    mark = Image.new("RGBA", (SIZE, SIZE))
    drawing = ImageDraw.Draw(mark)
    vector = ET.parse(ROOT / "app/src/main/res/drawable/hellion_mark.xml").getroot()
    svg_paths = []
    for path in vector:
        svg_paths.append('<path fill="' + path.attrib[ANDROID + "fillColor"]
                         + '" d="' + path.attrib[ANDROID + "pathData"] + '"/>')
        for polygon in polygons(path.attrib[ANDROID + "pathData"]):
            drawing.polygon([(round(horizontal * SCALE), round(vertical * SCALE))
                             for horizontal, vertical in polygon], fill=path.attrib[ANDROID + "fillColor"])
    backdrop = Image.new("RGBA", (SIZE, SIZE))
    gradient = ImageDraw.Draw(backdrop)
    for row in range(SIZE):
        fraction = row / (SIZE - 1)
        color = tuple(round(start * (1 - fraction) + end * fraction)
                      for start, end in zip((255, 66, 73), (143, 10, 43)))
        gradient.line((0, row, SIZE, row), fill=color)
    mask = Image.new("L", (SIZE, SIZE))
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, SIZE - 1, SIZE - 1), radius=57 * SCALE, fill=255)
    backdrop.putalpha(mask)
    backdrop.alpha_composite(mark)
    icon = backdrop.resize((1024, 1024), Image.Resampling.LANCZOS)
    icon.save(directory / "hellion-icon.png", optimize=True)
    (directory / "hellion-icon.svg").write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" width="1024" height="1024" viewBox="0 0 256 256">'
        '<defs><linearGradient id="red" x2="0" y2="1">'
        '<stop stop-color="#ff4249"/><stop offset="1" stop-color="#8f0a2b"/>'
        '</linearGradient></defs><rect width="256" height="256" rx="57" fill="url(#red)"/>'
        + ''.join(svg_paths) + '</svg>\n')
    mark.resize((1024, 1024), Image.Resampling.LANCZOS).save(directory / "hellion-mark.png", optimize=True)
    inset = ET.parse(ROOT / "app/src/main/res/mipmap-anydpi-v26/ic_launcher_foreground.xml").getroot()
    padding = float(inset.attrib[ANDROID + "inset"].removesuffix("%")) / 100
    for density, pixels in (("mdpi", 48), ("hdpi", 72), ("xhdpi", 96), ("xxhdpi", 144), ("xxxhdpi", 192)):
        resources = ROOT / ("app/src/main/res/mipmap-" + density)
        for name in ("ic_launcher.png", "ic_launcher_round.png"):
            icon.resize((pixels, pixels), Image.Resampling.LANCZOS).save(resources / name)
        foreground = round(pixels * 2.25)
        content_size = round(foreground * (1 - 2 * padding))
        offset = (foreground - content_size) // 2
        canvas = Image.new("RGBA", (foreground, foreground))
        canvas.alpha_composite(mark.resize((content_size, content_size), Image.Resampling.LANCZOS), (offset, offset))
        canvas.save(resources / "ic_launcher_foreground.png")
    banner = Image.new("RGB", (1280, 640), "#09090e")
    banner.paste(icon.resize((350, 350), Image.Resampling.LANCZOS), (850, 145),
                 icon.resize((350, 350), Image.Resampling.LANCZOS))
    typography = ImageDraw.Draw(banner)
    candidates = [Path("/system/fonts/Roboto-Regular.ttf"), Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")]
    font_path = next((str(path) for path in candidates if path.is_file()), None)
    font = lambda pixels: ImageFont.truetype(font_path, pixels) if font_path else ImageFont.load_default(size=pixels)
    typography.text((70, 145), "H E L L I O N", font=font(82), fill="#fff1ea")
    typography.text((75, 263), "CRIMSON AWAKENING", font=font(32), fill="#ff5353")
    typography.text((75, 339), "Native PC gaming for Android", font=font(27), fill="#c9bcc7")
    typography.text((75, 390), "WINE  /  BOX64  /  FEX  /  FRAME GENERATION", font=font(21), fill="#8c8491")
    typography.rounded_rectangle((75, 461, 346, 511), radius=10, fill="#3b111e", outline="#81243b")
    typography.text((93, 474), "0.1  /  EARLY ACCESS", font=font(21), fill="#ffb0b0")
    banner.save(directory / "hellion-banner.png", optimize=True)
    print("Rendered original HELLION branding and Android density icons.")


if __name__ == "__main__":
    main()
