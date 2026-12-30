from pathlib import Path
import os
import subprocess
import tempfile


def main():
    tests = Path(__file__).resolve().parent
    engine = tests.parent
    with tempfile.TemporaryDirectory() as directory:
        build = Path(directory)
        compiler = [os.environ.get('CXX', 'c++'), '-std=c++17', '-O2', '-Wall', '-Wextra',
                    '-I', str(build), '-I', str(engine)]
        if os.environ.get('VULKAN_HEADERS'):
            compiler.extend(['-I', os.environ['VULKAN_HEADERS']])
        subprocess.run(compiler + [tests / 'pacer.cpp', '-o', build / 'pacer'], check=True)
        subprocess.run([build / 'pacer'], check=True, timeout=10)
        shader = ['glslangValidator', '-V', '--target-env', 'vulkan1.1', '-Os', engine / 'midpoint.comp']
        subprocess.run(shader + ['-o', build / 'midpoint.spv'], check=True)
        subprocess.run(['spirv-val', '--target-env', 'vulkan1.1', build / 'midpoint.spv'], check=True)
        subprocess.run(shader + ['--vn', 'demon_midpoint', '-x', '-o', build / 'demon_midpoint.h'], check=True)
        subprocess.run(compiler + ['-c', engine / 'demonfg.cpp', '-o', build / 'engine.o'], check=True)
        print('PASS: Demon FG Vulkan 1.1 shader and engine compilation', flush=True)
        if os.environ.get('DEMON_VULKAN_LIBRARY'):
            for flags in ([], ['-DDEMON_WIDE_TEST']):
                subprocess.run(compiler + flags + [tests / 'offscreen.cpp', build / 'engine.o',
                                                   os.environ['DEMON_VULKAN_LIBRARY'], '-o', build / 'gpu'], check=True)
                subprocess.run([build / 'gpu'], check=True, timeout=45)


if __name__ == '__main__':
    main()
