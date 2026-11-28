"""IDCHOMES language pack installer.

Copies lang/ and the IdcAdminI18n extension into a Paymenter installation.
Preview by default; writes only with --apply; backs up everything it touches.
Never enables the extension, never touches the database, never modifies core files.

Usage:
    python3 install.py --root /path/to/paymenter
    python3 install.py --root /path/to/paymenter --apply --backup /root/idchomes-backups
"""
import argparse
import datetime
import json
from pathlib import Path
import shutil

REQUIRED_DIRS = ['lang', 'extensions/Others/IdcAdminI18n']


def collect(source: Path):
    """Return {relative_path: bytes} for everything this pack installs."""
    out = {}
    for top in REQUIRED_DIRS:
        base = source / top
        if not base.is_dir():
            raise RuntimeError('Package is incomplete, missing directory: ' + top)
        for path in base.rglob('*'):
            if path.is_file() and '__pycache__' not in path.parts:
                out[path.relative_to(source).as_posix()] = path.read_bytes()
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', required=True, help='Paymenter project root')
    parser.add_argument('--backup', help='Required on apply; must be outside the site directory')
    parser.add_argument('--apply', action='store_true')
    args = parser.parse_args()

    source = Path(__file__).resolve().parent
    root = Path(args.root).resolve()

    if not (root / 'artisan').is_file():
        raise RuntimeError('Not a Paymenter installation (artisan not found)')
    if not (root / 'lang' / 'en').is_dir():
        raise RuntimeError('Not a Paymenter installation (lang/en not found)')

    incoming = collect(source)

    # Only write files that actually differ.
    changes = {}
    for name, data in incoming.items():
        dest = root / name
        if not dest.resolve().is_relative_to(root):
            raise RuntimeError('Unsafe destination: ' + name)
        if dest.is_symlink():
            raise RuntimeError('Refusing to overwrite a symlink: ' + name)
        if not dest.exists() or dest.read_bytes() != data:
            changes[name] = data

    print('PREVIEW:', len(changes), 'files to write of', len(incoming), 'packaged')
    for name in sorted(changes):
        print('  ' + name)
    print()
    print('No database changes. Extension is copied but NOT enabled.')
    print('Enable it yourself in Admin -> Extensions -> Available Extensions.')

    if not args.apply:
        return

    if not args.backup:
        raise RuntimeError('--backup is required with --apply')
    base = Path(args.backup).resolve()
    if base.is_relative_to(root) or root.is_relative_to(base):
        raise RuntimeError('Backup must be a separate private directory, outside the site')

    backup = base / datetime.datetime.now().strftime('idchomes-lang-%Y%m%d-%H%M%S-%f')
    backup.mkdir(parents=True)

    existed = {}
    for name in changes:
        dest = root / name
        existed[name] = dest.exists()
        if dest.exists():
            target = backup / name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(dest, target)
    (backup / 'restore-manifest.json').write_text(
        json.dumps(existed, indent=2), encoding='utf-8')

    try:
        for name, data in changes.items():
            dest = root / name
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(data)
    except Exception:
        for name, had in existed.items():
            dest = root / name
            if had:
                shutil.copy2(backup / name, dest)
            elif dest.is_file():
                dest.unlink()
        raise

    print()
    print('FILES_INSTALLED; backup:', backup)
    print()
    print('Next steps:')
    print('  1. chown the written paths to the PHP user (e.g. www / 1000:1000).')
    print('  2. php artisan config:clear && php artisan view:clear && php artisan optimize:clear')
    print('  3. Admin -> Extensions -> Available Extensions -> install & enable "IDC.Homes Admin i18n".')
    print('  4. Admin -> Settings -> add zh / zh_TW / zh-Jiang to allowed languages.')


if __name__ == '__main__':
    main()
