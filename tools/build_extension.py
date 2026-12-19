#!/usr/bin/env python3
"""Build the installable Blender extension, including verified Pillow wheels."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import tomllib
import zipfile

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / 'tiiny_ai_for_blender'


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


def build(target, wheel_dir=None):
    manifest = tomllib.loads((PKG / 'blender_manifest.toml').read_text(encoding='utf-8'))
    assert manifest['id'] == 'tiiny_ai_for_blender' and manifest['type'] == 'add-on'
    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as temporary:
        entries = [('blender_manifest.toml', PKG / 'blender_manifest.toml'),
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
    parser.add_argument('--output', type=Path)
    parser.add_argument('--wheel-dir', type=Path, help='Use an existing directory of verified Pillow wheels')
    args = parser.parse_args()
    manifest = tomllib.loads((PKG / 'blender_manifest.toml').read_text())
    target = args.output or ROOT / 'dist' / f'{manifest["id"]}-{manifest["version"]}.zip'
    print(build(target, args.wheel_dir))


if __name__ == '__main__':
    main()
