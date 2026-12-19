#!/usr/bin/env python3
"""Build the installable Blender extension, including verified Pillow wheels."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import tomllib
import zipfile

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / 'tiiny_ai_for_blender'

PLATFORM_TAGS = {
    'windows-x64': r'win_amd64',
    'windows-arm64': r'win_arm64',
    'linux-x64': r'manylinux[^.]*_x86_64(?:\.manylinux[^.]*_x86_64)*',
    'macos-x64': r'macosx_\d+_\d+_x86_64',
    'macos-arm64': r'macosx_\d+_\d+_arm64',
}


def platform_manifest(source, platform):
    """Keep the source manifest intact and select one platform for the ZIP."""
    manifest = tomllib.loads(source)
    if platform not in manifest['platforms']:
        raise ValueError('Unsupported platform: ' + platform)
    wheels = [
        path for path in manifest['wheels']
        if re.fullmatch(PLATFORM_TAGS[platform], Path(path).stem.rsplit('-', 1)[-1])
    ]
    if not wheels:
        raise ValueError('No wheels for ' + platform)
    text = re.sub(r'^platforms\s*=\s*\[[^\]]*\]',
                  'platforms = ' + json.dumps([platform]), source, flags=re.M)
    text = re.sub(r'^wheels\s*=\s*\[[^\]]*\]',
                  'wheels = ' + json.dumps(wheels, indent=2), text, flags=re.M)
    assert tomllib.loads(text) == dict(manifest, platforms=[platform], wheels=wheels)
    return text


def get_wheels(manifest, folder):
    expected = json.loads((ROOT / 'tools/pillow_wheels.json').read_text())
    folder.mkdir(parents=True, exist_ok=True)
    for relative in manifest.get('wheels', []):
        name = Path(relative).name
        path = folder / name
        if not path.is_file():
            distribution, version, python, abi, platform = name.removesuffix('.whl').split('-')
            subprocess.run([sys.executable, '-m', 'pip', 'download', '--no-deps', '--only-binary=:all:',
                            '--platform', platform.split('.')[0], '--python-version', python[2:],
                            '--implementation', 'cp', '--abi', abi, '--dest', str(folder),
                            distribution + '==' + version], check=True)
        if hashlib.sha256(path.read_bytes()).hexdigest() != expected[name]:
            raise RuntimeError('Wheel SHA256 mismatch: ' + name)
        yield relative.removeprefix('./'), path


def build(target, wheel_dir=None, platform=None):
    manifest_text = (PKG / 'blender_manifest.toml').read_text(encoding='utf-8')
    if platform is not None:
        manifest_text = platform_manifest(manifest_text, platform)
    manifest = tomllib.loads(manifest_text)
    assert manifest['id'] == 'tiiny_ai_for_blender' and manifest['type'] == 'add-on'
    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as temporary:
        manifest_path = Path(temporary) / 'blender_manifest.toml'
        manifest_path.write_text(manifest_text, encoding='utf-8')
        entries = [('blender_manifest.toml', manifest_path),
                   ('__init__.py', PKG / '__init__.py'), ('LICENSE', ROOT / 'LICENSE')]
        entries.extend(get_wheels(manifest, Path(wheel_dir) if wheel_dir else Path(temporary)))
        with zipfile.ZipFile(target, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=6) as archive:
            for name, path in entries:
                info = zipfile.ZipInfo(name, date_time=(2026, 1, 1, 0, 0, 0))
                info.compress_type = zipfile.ZIP_STORED if name.endswith('.whl') else zipfile.ZIP_DEFLATED
                info.external_attr = 0o644 << 16
                archive.writestr(info, path.read_bytes())
    with zipfile.ZipFile(target) as archive:
        assert set(archive.namelist()) == {name for name, _ in entries}
        assert archive.testzip() is None
    return target


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path,
                        help='Write a single ZIP (universal if no platform is specified)')
    parser.add_argument('--output-dir', type=Path, default=ROOT / 'dist',
                        help='Directory for platform-specific ZIPs')
    parser.add_argument('--platform', choices=PLATFORM_TAGS,
                        help='Build only the selected platform; default builds all platforms')
    parser.add_argument('--wheel-dir', type=Path, help='Use an existing directory of verified Pillow wheels')
    args = parser.parse_args()
    manifest = tomllib.loads((PKG / 'blender_manifest.toml').read_text())
    if args.output:
        print(build(args.output, args.wheel_dir, args.platform))
        return
    platforms = [args.platform] if args.platform else manifest['platforms']
    for platform in platforms:
        filename = f'{manifest["id"]}-{manifest["version"]}-{platform.replace("-", "_")}.zip'
        print(build(args.output_dir / filename, args.wheel_dir, platform))


if __name__ == '__main__':
    main()
