#!/usr/bin/env python3
"""Zips built sound packs into dist/ and updates dist/SHA256SUMS.

    zip-packs.py "StageRig Pianos" ["StageRig Drums" ...]

The same pack makes the same zip, byte for byte (one time on every file, one
order), so a release that does not change a pack does not change its checksum.
"""
import hashlib, os, subprocess, sys
from pathlib import Path

TOP = Path(__file__).resolve().parent.parent
BUILD, DIST = TOP / 'build', TOP / 'dist'
FIXED_TIME = 1767225600   # 2026-01-01, as build-plugins.py


def sha256(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''): h.update(b)
    return h.hexdigest()


DIST.mkdir(exist_ok=True)
for pack in sys.argv[1:]:
    root = BUILD / pack
    assert (root / 'CREDITS.txt').is_file() and (root / 'Sounds').is_dir(), root
    zipname = pack.replace(' ', '-') + '.zip'
    out = DIST / zipname
    if out.exists(): out.unlink()
    for f in [root] + sorted(root.rglob('*')):
        os.utime(f, (FIXED_TIME, FIXED_TIME), follow_symlinks=False)
    names = sorted(str(f.relative_to(BUILD)) for f in root.rglob('*'))
    subprocess.run(['zip', '-q', '-X', '-9', '-@', str(out)], cwd=BUILD, check=True, input='\n'.join([pack] + names).encode())
    size = out.stat().st_size
    assert size < 2 * 1024 ** 3, '%s is %d bytes: GitHub takes 2 GB a file at most' % (out, size)
    sums = DIST / 'SHA256SUMS'
    keep = [l for l in (sums.read_text().splitlines() if sums.exists() else []) if not l.endswith('  ' + zipname)]
    keep.append('%s  %s' % (sha256(out), zipname))
    sums.write_text('\n'.join(sorted(keep, key=lambda l: l.split()[-1])) + '\n')
    print('%s: %.0f MB' % (out, size / 1e6))
