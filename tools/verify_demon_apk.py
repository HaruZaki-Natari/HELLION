import argparse
from pathlib import Path
import subprocess
import tempfile
import zipfile


def verify_renderers(apk, shader):
    with zipfile.ZipFile(apk) as package:
        for library in ('libvulkan_renderer.so', 'libludashix11.so'):
            entry = 'lib/arm64-v8a/' + library
            if package.namelist().count(entry) != 1:
                raise ValueError(f'Expected exactly one {entry}')
            if not shader or shader not in package.read(entry):
                raise ValueError(f'{library} does not contain the current Demon FG shader')


def main():
    parser = argparse.ArgumentParser(description='Check both ARM64 renderers with the build-time glslangValidator.')
    parser.add_argument('apk', type=Path)
    args = parser.parse_args()
    source = Path(__file__).resolve().parents[1] / 'app/src/main/cpp/winlator/renderer/vulkan/demonfg/midpoint.comp'
    with tempfile.TemporaryDirectory() as directory:
        shader = Path(directory) / 'midpoint.spv'
        subprocess.run(['glslangValidator', '-V', '--target-env', 'vulkan1.1', '-Os', '-o', shader, source], check=True)
        try:
            verify_renderers(args.apk, shader.read_bytes())
        except ValueError as error:
            raise SystemExit(str(error)) from error
    print('PASS: current Demon FG shader embedded in both ARM64 renderers')


if __name__ == '__main__':
    main()
