"""Restore files written by the IDCHOMES language pack installer.

Preview by default; writes only with --apply.

Usage:
    python3 restore.py --root /path/to/paymenter --backup /root/idchomes-backups/idchomes-lang-20261128-...
    python3 restore.py --root /path/to/paymenter --backup /root/idchomes-backups/idchomes-lang-20261128-... --apply
"""
import argparse
import json
from pathlib import Path
import shutil


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', required=True, help='Paymenter project root')
    parser.add_argument('--backup', required=True, help='Backup directory created by install.py')
    parser.add_argument('--apply', action='store_true')
    args = parser.parse_args()

    root = Path(args.root).resolve()
    backup = Path(args.backup).resolve()

    manifest_file = backup / 'restore-manifest.json'
    if not manifest_file.is_file():
        raise RuntimeError('Not an installer backup directory: ' + str(backup))

    existed = json.loads(manifest_file.read_text(encoding='utf-8'))

    restore = {}
    remove = []
    for name, had in existed.items():
        if had:
            src = backup / name
            if not src.is_file():
                raise RuntimeError('Backup is missing a file it claims to have: ' + name)
            restore[name] = src
        else:
            remove.append(name)

    print('PREVIEW: restore', len(restore), 'files, remove', len(remove), 'files that did not exist before')
    for name in sorted(restore):
        print('  restore ' + name)
    for name in sorted(remove):
        print('  remove  ' + name)

    if not args.apply:
        return

    for name, src in restore.items():
        dest = root / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dest)
    for name in remove:
        dest = root / name
        if dest.is_file():
            dest.unlink()

    # Remove directories that the install created and are now empty.
    candidates = {(root / name).parent for name in remove}
    for _ in range(16):
        shrinking = set()
        for parent in candidates:
            if parent == root or not parent.is_dir():
                continue
            try:
                if not any(parent.iterdir()):
                    parent.rmdir()
                    shrinking.add(parent.parent)
            except OSError:
                pass
        if not shrinking:
            break
        candidates = shrinking

    print()
    print('RESTORED')
    print('Then run: php artisan config:clear && php artisan view:clear && php artisan optimize:clear')


if __name__ == '__main__':
    main()
