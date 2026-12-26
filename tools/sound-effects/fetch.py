#!/usr/bin/env python3
"""Fetches the recordings kits.py names: from free-sfx-library, as it was at COMMIT, and
the Crowds from Freesound (the site's high-quality Ogg Vorbis preview of each).

    fetch.py <CATALOG.csv of that commit> <folder to keep them in>

Only the files the kits use (about 440 of free-sfx-library's 7,863), each under its own path;
Freesound's as sounds/freesound/<number>.ogg."""
import csv, os, sys, urllib.parse, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kits

COMMIT = '813cc8a0956de622a273504a2d173e1462894e3b'
RAW = 'https://raw.githubusercontent.com/Robj1925/free-sfx-library/%s/' % COMMIT


def paths(catalog):
    """{path without its ending: the catalogue's row}, a WAV before any other copy."""
    by = {}
    for x in csv.DictReader(open(catalog, encoding='utf-8', errors='replace')):
        k = os.path.splitext(x['path'][len('sounds/'):])[0]
        if k not in by or x['path'].lower().endswith('.wav'): by[k] = x
    for n in kits.FREESOUND: by[kits.fs(n)] = {'path': 'sounds/freesound/%d.ogg' % n}
    return by


def address(p, path):
    if not p.startswith('freesound/'): return RAW + urllib.parse.quote(path)
    n = int(p.split('/')[1])
    return 'https://cdn.freesound.org/previews/%d/%d_%d-hq.ogg' % (n // 1000, n, kits.FREESOUND[n][1])


def main():
    by, out = paths(sys.argv[1]), sys.argv[2]
    for kit, keys in kits.KITS.items():
        for label, p in keys:
            assert p in by, p
            path = by[p]['path']
            to = os.path.join(out, path)
            if os.path.isfile(to) and os.path.getsize(to): continue
            os.makedirs(os.path.dirname(to), exist_ok=True)
            with urllib.request.urlopen(urllib.request.Request(address(p, path), headers={'User-Agent': 'Mozilla/5.0'})) as r, open(to, 'wb') as f:
                f.write(r.read())
            print(path)


if __name__ == '__main__':
    main()
