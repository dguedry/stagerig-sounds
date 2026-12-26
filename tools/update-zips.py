#!/usr/bin/env python3
"""Makes each pack's update: the files that changed since its zip, so nobody
downloads a gigabyte of recordings again for a changed level.

    update-zips.py                         every pack
    update-zips.py "StageRig Pianos" ...   only these

A pack's zip in dist/ is its base: what a release last published whole. Its
update, dist/<Pack>.update, is a small zip of the files in build/ that are new
or differ from the base, each under the pack's folder as in the base, and
`.stagerig-removed` in that folder when the base has files the build has not
(one path a line). install.sh unpacks it over the installed pack. It is always
the whole difference from the base, so one download brings any installed copy
up to date, whichever release it came from. A pack that equals its base has no
update. When an update grows big, zip the pack again (zip-packs.py, or
build-plugins.py --base): that is a new base, which everyone downloads whole.

The name does not end in .zip: StageRig before 0.1.195 takes every .zip in
SHA256SUMS for a pack to offer.
"""
import hashlib, os, subprocess, sys, zipfile, zlib
from pathlib import Path

TOP = Path(__file__).resolve().parent.parent
BUILD, DIST = TOP / 'build', TOP / 'dist'
FIXED_TIME = 1767225600   # 2026-01-01, as zip-packs.py
PACKS = ['StageRig Pianos', 'StageRig Electric Pianos', 'StageRig Band', 'StageRig Drums', 'StageRig Orchestra',
         'StageRig Organs and Mallets', 'StageRig World and Percussion', 'StageRig Sound Effects', 'StageRig Plugins']
REMOVED = '.stagerig-removed'


def sha256(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''): h.update(b)
    return h.hexdigest()


def crc(p):
    c = 0
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''): c = zlib.crc32(b, c)
    return c


def update(pack):
    root = (BUILD / 'plugins' if pack == 'StageRig Plugins' else BUILD) / pack
    stem = pack.replace(' ', '-')
    base, out = DIST / (stem + '.zip'), DIST / (stem + '.update')
    assert root.is_dir() and base.is_file(), (root, base)
    with zipfile.ZipFile(base) as z:
        was = {i.filename: (i.CRC, i.file_size) for i in z.infolist() if not i.is_dir()}
    now = sorted(str(f.relative_to(root.parent)) for f in root.rglob('*') if f.is_file() and f.name != REMOVED)
    changed = [n for n in now if n not in was or was[n][1] != (root.parent / n).stat().st_size or was[n][0] != crc(root.parent / n)]
    removed = sorted(n[len(pack) + 1:] for n in set(was) - set(now))
    if out.exists(): out.unlink()
    listed = root / REMOVED
    if listed.exists(): listed.unlink()
    sums = DIST / 'SHA256SUMS'
    keep = [l for l in sums.read_text().splitlines() if not l.endswith('  ' + out.name)]
    if changed or removed:
        if removed:
            listed.write_text('\n'.join(removed) + '\n')
            changed = sorted(changed + [str(listed.relative_to(root.parent))])
        for n in changed:
            os.utime(root.parent / n, (FIXED_TIME, FIXED_TIME))
        subprocess.run(['zip', '-q', '-X', '-9', '-@', str(out)], cwd=root.parent, check=True, input='\n'.join(changed).encode())
        if listed.exists(): listed.unlink()
        keep.append('%s  %s' % (sha256(out), out.name))
        print('%s: %d changed, %d removed, %.1f MB' % (out.name, len(changed) - bool(removed), len(removed), out.stat().st_size / 1e6))
    else:
        print('%s: as its zip, no update' % pack)
    sums.write_text('\n'.join(sorted(keep, key=lambda l: l.split()[-1])) + '\n')
    return changed, removed


if __name__ == '__main__':
    for pack in sys.argv[1:] or PACKS:
        assert pack in PACKS, pack
        update(pack)
