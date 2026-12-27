#!/usr/bin/env python3
"""Builds the StageRig Plugins pack from the plugins in tools/plugins.py.

    tools/build-plugins.py              the pack, in build/plugins (then update-zips.py: what changed)
    tools/build-plugins.py --base       and dist/StageRig-Plugins.zip: the pack whole, a new base
    tools/build-plugins.py --sources    and the source of every plugin in it,
                                        dist/StageRig-Plugins-Source.zip

Each plugin's Linux build is downloaded (once, into build/plugin-downloads),
checked against its sha256, and the files `take` names are copied into
build/plugins/StageRig Plugins/: vst3/, lv2/, Surge's SurgeXTData/, each
plugin's licence in licences/<plugin>/, the ready sounds made with them in
Sounds/ (tools/plugin-sounds.py), the demo setup in Demo/ (tools/make-demo.py),
CREDITS.txt, and plugins.json (what
StageRig's download dialog and anyone else can read: each plugin's name,
version, kind, licence and formats, and in `ids` how StageRig names each of
its plugins on every computer, "vst3:<hash>", "clap:<id>" or "lv2:<uri>", so a sound
that uses one can be told it is free in this pack). The zip's line in dist/SHA256SUMS is
written or replaced.

The pack installs into ~/.local/share/stagerig (install.sh) or
/usr/lib/stagerig (the stagerig-sounds package), and StageRig looks for
plugins in "StageRig Plugins" there before anywhere else.

The source: a plugin's own source archive where its release has one, else a
recursive git clone of its tag (submodules included), as a .tar.gz. A
release must carry it beside the pack: the GPL asks that whoever passes a
plugin on also passes on its source."""

import argparse, glob, hashlib, json, os, re, shutil, subprocess, sys, tempfile, urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from plugins import PLUGINS, SOUNDFONTS
from dx7 import CARTRIDGES, URL as DX7_URL

TOP = Path(__file__).resolve().parent.parent
DOWNLOADS = TOP / 'build' / 'plugin-downloads'
DX7_DOWNLOADS = TOP / 'build' / 'dx7-downloads'
SOURCES = TOP / 'build' / 'plugin-sources'
CLONES = TOP / 'build' / 'plugin-clones'
BUILT = TOP / 'build' / 'plugin-built'
RECIPES = TOP / 'tools' / 'source-builds'
BUILD_IMAGE = 'ubuntu:22.04'     # glibc 2.35: what it builds runs on Ubuntu 22.04 and later
STAGE = TOP / 'build' / 'plugins'
PACK = 'StageRig Plugins'
DIST = TOP / 'dist'
ZIP = 'StageRig-Plugins.zip'
SOURCE_ZIP = 'StageRig-Plugins-Source.zip'
FIXED_TIME = 1767225600   # 2026-01-01, on every file in the pack
LICENCE_NAMES = ('LICENSE', 'LICENSE.md', 'LICENSE.txt', 'LICENCE', 'LICENCE.md', 'COPYING', 'COPYING.txt', 'COPYING.LESSER.txt',
                 'LICENSE-gpl3', 'LICENSE.gpl3', 'LICENSE-mit', 'gpl.txt', 'GPL.txt')


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for block in iter(lambda: f.read(1 << 20), b''):
            h.update(block)
    return h.hexdigest()


def fetch(url, dest):
    tmp = dest.with_suffix(dest.suffix + '.part')
    print('  downloading', url)
    req = urllib.request.Request(url, headers={'User-Agent': 'stagerig-sounds-build'})
    with urllib.request.urlopen(req, timeout=60) as r, open(tmp, 'wb') as f:
        shutil.copyfileobj(r, f)
    tmp.rename(dest)


def download(p):
    DOWNLOADS.mkdir(parents=True, exist_ok=True)
    name = p.get('file') or p['url'].rsplit('/', 1)[1]
    dest = DOWNLOADS / name
    if not dest.exists():
        fetch(p['url'], dest)
    got = sha256(dest)
    if got != p['sha256']:
        sys.exit('%s: %s has sha256 %s, not %s as plugins.py says. A changed download is a new version: '
                 'check it, then put its checksum in plugins.py.' % (p['name'], dest, got, p['sha256']))
    return dest


def clone(p):
    """The plugin's repository at its ref, submodules too, with our patch applied."""
    CLONES.mkdir(parents=True, exist_ok=True)
    dest = CLONES / p['key']
    stamp = dest / '.stagerig-ref'
    patch = RECIPES / (p['build'] + '.patch')
    want = '%s %s' % (p['ref'], sha256(patch) if patch.exists() else '-')
    if stamp.exists() and stamp.read_text() == want:
        return dest
    if dest.exists():
        shutil.rmtree(dest)
    print('  cloning', p['repo'], p['ref'])
    subprocess.run(['git', 'clone', '-q', '--depth', '1', '--recurse-submodules', '--shallow-submodules',
                    '-c', 'advice.detachedHead=false', '-b', p['ref'],
                    'https://github.com/%s.git' % p['repo'], str(dest)], check=True)
    if patch.exists():
        subprocess.run(['git', 'apply', str(patch)], cwd=dest, check=True)
    stamp.write_text(want)
    return dest


def build(p):
    """Compiles a plugin in a container, as tools/source-builds/<build>.sh says; the folder it made."""
    src = clone(p)
    out = BUILT / p['key']
    script = RECIPES / (p['build'] + '.sh')
    stamp = out / '.stagerig-built'
    want = '%s %s %s' % ((src / '.stagerig-ref').read_text(), sha256(script), BUILD_IMAGE)
    if stamp.exists() and stamp.read_text() == want:
        return out
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    print('  building in', BUILD_IMAGE, '(a few minutes)')
    log = BUILT / (p['key'] + '.log')
    with open(log, 'w') as f:
        r = subprocess.run(['docker', 'run', '--rm', '--cpus', os.environ.get('STAGERIG_BUILD_CPUS', '6'), '--memory', os.environ.get('STAGERIG_BUILD_MEMORY', '10g'),
                            '-e', 'OWNER=%d:%d' % (os.getuid(), os.getgid()),
                            '-v', '%s:/src:ro' % src, '-v', '%s:/out' % out, '-v', '%s:/b.sh:ro' % script,
                            BUILD_IMAGE, 'bash', '/b.sh'], stdout=f, stderr=subprocess.STDOUT)
    if r.returncode != 0:
        sys.exit('%s: the build failed; see %s' % (p['name'], log))
    stamp.write_text(want)
    return out


def unpack(archive, into):
    n = archive.name
    if n.endswith('.zip'):
        subprocess.run(['unzip', '-q', str(archive), '-d', str(into)], check=True)
    elif n.endswith('.7z'):
        subprocess.run(['7z', 'x', '-y', '-bso0', '-bsp0', '-o' + str(into), str(archive)], check=True)
    elif n.endswith('.deb'):
        subprocess.run(['dpkg-deb', '-x', str(archive), str(into)], check=True)
    else:
        subprocess.run(['tar', '-xf', str(archive), '-C', str(into)], check=True)


def licences(p, tree, dest):
    """The licence files the download carries; else the repository's own, at the version shipped."""
    found = [Path(f) for f in glob.glob(str(tree / '**' / '*'), recursive=True)
             if Path(f).name in LICENCE_NAMES and Path(f).is_file() and '.lv2/' not in f and '.vst3/' not in f
             and '/instruments/' not in f]
    found.sort(key=lambda f: len(f.parts))      # the plugin's own before any deeper down (an instrument's, a library's)
    dest.mkdir(parents=True, exist_ok=True)
    for f in found[:3]:
        shutil.copy2(f, dest / f.name)
    if found:
        return
    for name in ('LICENSE', 'COPYING', 'LICENSE.md', 'LICENCE.md', 'LICENSE.txt', 'gpl.txt', 'COPYING.txt'):
        # gh first: it is signed in and does not hang; plain https where there is no gh
        got = subprocess.run(['gh', 'api', '-H', 'Accept: application/vnd.github.raw',
                              'repos/%s/contents/%s?ref=%s' % (p['repo'], name, p['ref'])],
                             capture_output=True) if shutil.which('gh') else None
        if got is not None and got.returncode == 0 and got.stdout:
            (dest / name).write_bytes(got.stdout)
            return
        if got is None:
            try:
                fetch('https://raw.githubusercontent.com/%s/%s/%s' % (p['repo'], p['ref'], name), dest / name)
                return
            except Exception:
                pass
    sys.exit('%s: no licence file in the download or in %s at %s' % (p['name'], p['repo'], p['ref']))


def lv2_uris(bundle):
    """The plugins an LV2 bundle's manifest.ttl declares, as their URIs."""
    text = (bundle / 'manifest.ttl').read_text(errors='replace')
    prefixes = dict(re.findall(r'@prefix\s+([\w-]*):\s*<([^>]+)>', text))
    uris = []
    for m in re.finditer(r'(<[^>]+>|[\w-]*:[\w.\-/]+)\s+a\s+(?:lv2:Plugin|<http://lv2plug.in/ns/lv2core#Plugin>)', text):
        s = m.group(1)
        if s.startswith('<'):
            uri = s[1:-1]
        else:
            pre, name = s.split(':', 1)
            uri = prefixes.get(pre, pre + ':') + name
        if uri not in uris:
            uris.append(uri)
    return uris


def ids_of(root, folder, name):
    """How StageRig names each plugin in a bundle on every computer (see StageRig's PluginId)."""
    bundle = root / folder / name
    if folder == 'lv2':
        return [dict(id='lv2:' + u) for u in lv2_uris(bundle)]
    if folder == 'vst3':
        r = subprocess.run([sys.executable, '-I', str(Path(__file__).with_name('vst3ids.py')), str(bundle)],
                           capture_output=True, text=True, timeout=120)
        found = [dict(id=l.split(' ', 1)[0], name=l.split(' ', 1)[1]) for l in r.stdout.splitlines() if l.startswith('vst3:')]
        if not found:
            sys.exit('%s: no VST3 class found (%s)' % (bundle, r.stderr.strip()[-300:]))
        return found
    if folder == 'clap':
        r = subprocess.run([sys.executable, '-I', str(Path(__file__).with_name('clapids.py')), str(bundle)],
                           capture_output=True, text=True, timeout=120)
        found = [dict(id=l.split(' ', 1)[0], name=l.split(' ', 1)[1]) for l in r.stdout.splitlines() if l.startswith('clap:')]
        if not found:
            sys.exit('%s: no CLAP plugin found (%s)' % (bundle, r.stderr.strip()[-300:]))
        return found
    return []


def stage():
    if STAGE.exists():
        shutil.rmtree(STAGE)
    root = STAGE / PACK
    root.mkdir(parents=True)
    listed = []
    for p in PLUGINS:
        print(p['name'], p['version'])
        with tempfile.TemporaryDirectory(dir=TOP / 'build') as tmp:
            if p.get('build'):
                tree = build(p)
                archive = tree
            else:
                archive = download(p)
                tree = Path(tmp)
                unpack(archive, tree)
            formats = set()
            ids = []
            for pattern, folder in p['take']:
                matches = sorted(glob.glob(str(tree / pattern)))
                if not matches:
                    sys.exit('%s: nothing in %s matches %s' % (p['name'], archive.name, pattern))
                for m in matches:
                    m = Path(m)
                    target = root / folder / (m.name if folder in ('vst3', 'lv2', 'clap') else '')
                    if target.exists() and folder in ('vst3', 'lv2', 'clap'):
                        sys.exit('%s: %s is in the pack twice' % (p['name'], target.relative_to(root)))
                    if m.is_dir():
                        shutil.copytree(m, target, symlinks=False, dirs_exist_ok=True)
                    else:
                        target.parent.mkdir(parents=True, exist_ok=True)
                        shutil.copy2(m, target)
                    if folder in ('vst3', 'lv2', 'clap'):
                        formats.add(folder.upper())
                        ids += ids_of(root, folder, m.name)
            # what StageRig Sounds adds to it, kept in this repository
            for mine, folder in p.get('own', []):
                shutil.copytree(RECIPES / mine, root / folder)
            licences(p, tree, root / 'licences' / p['key'])
            # Its sound banks, where the maker publishes them apart from the plugin
            for x in p.get('extras', []):
                with tempfile.TemporaryDirectory(dir=TOP / 'build') as xt:
                    got = download(dict(x, name=p['name']))
                    unpack(got, Path(xt))
                    for pattern, folder in x['take']:
                        matches = sorted(glob.glob(str(Path(xt) / pattern)))
                        if not matches:
                            sys.exit('%s: nothing in %s matches %s' % (p['name'], got.name, pattern))
                        for m in matches:
                            shutil.copytree(m, root / folder, symlinks=False, dirs_exist_ok=True)
        listed.append(dict(name=p['name'], version=p['version'], kind=p['kind'], about=p['about'], maker=p['maker'],
                           licence=p['licence'], formats=sorted(formats), ids=ids,
                           home='https://github.com/' + p['repo'], source='%s at %s' % (p['repo'], p['ref']),
                           **({'data': p['data']} if p.get('data') else {})))
    for s in SOUNDFONTS:
        print(s['name'], s['version'])
        for url, digest, where in s['files']:
            got = download(dict(name=s['name'], url=url, sha256=digest,
                                file='%s-%s-%s' % (s['key'], s['version'], url.rsplit('/', 1)[1])))
            (root / where).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(got, root / where)
    (root / 'plugins.json').write_text(json.dumps(dict(plugins=listed), indent=1, ensure_ascii=False) + '\n')
    lines = ['StageRig Plugins', '================', '',
             'Free plugins for StageRig, gathered by StageRig Sounds',
             '(https://github.com/dguedry/stagerig-sounds) from their makers\' own Linux',
             'builds, unchanged. Each is the work of the people named below, under its',
             'own licence; the licence texts are in licences/. Their source, at these',
             'versions, is ' + SOURCE_ZIP + ' in the same release as this pack.', '']
    for kind, title in (('instrument', 'Instruments'), ('effect', 'Effects')):
        lines += [title, '-' * len(title), '']
        for p in (q for q in PLUGINS if q['kind'] == kind):
            lines += ['%s %s' % (p['name'], p['version']), '  ' + p['about'], '  By ' + p['maker'],
                      '  Licence: ' + p['licence'], '  https://github.com/' + p['repo'], '']
            if p.get('credit'):
                lines[-1:-1] = ['  ' + l for l in p['credit']]
    lines += ['Soundfonts', '----------', '']
    for s in SOUNDFONTS:
        lines += ['%s %s' % (s['name'], s['version']), '  ' + s['about'], '  By ' + s['maker'],
                  '  Licence: ' + s['licence'], '  ' + s['home'], '']
    lines += dx7_cartridges(root)
    (root / 'CREDITS.txt').write_text('\n'.join(lines))
    # The ready sounds made with these plugins (tools/plugin-sounds.py), in the pack's Sounds folder
    subprocess.run([sys.executable, str(Path(__file__).with_name('plugin-sounds.py')), 'write',
                    str(Path(__file__).with_name('plugin-sound-exports'))], check=True)
    # The demo StageRig opens after its first download (tools/make-demo.py): it needs
    # the sound packs built in build/ too, for their ready sounds
    subprocess.run([sys.executable, str(Path(__file__).with_name('make-demo.py'))], check=True)
    return root


def dx7_cartridges(root):
    """The DX7 cartridges (tools/dx7.py) for Dexed, in DX7 cartridges/: fetched once,
    checked, named for what is in them. Returns their lines for CREDITS.txt."""
    DX7_DOWNLOADS.mkdir(parents=True, exist_ok=True)
    for folder, group, name, title, want in CARTRIDGES:
        got = DX7_DOWNLOADS / group / (name + '.syx')
        got.parent.mkdir(parents=True, exist_ok=True)
        if not got.exists():
            fetch(DX7_URL % (group, name), got)
        if sha256(got) != want:
            sys.exit('%s: sha256 %s, not %s as dx7.py says' % (got, sha256(got), want))
        target = root / 'DX7 cartridges' / folder / (title + '.syx')
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(got, target)
    folders = sorted(set(c[0] for c in CARTRIDGES))
    return ['DX7 cartridges', '--------------', '',
            'Voice data for Dexed (DX7 bulk dumps, 32 voices each), as published at',
            'https://yamahablackboxes.com/collection/yamaha-dx7-synthesizer/patches/ :',
            '  ' + ', '.join(folders) + '.',
            'The factory and VRC voices are Yamaha Corporation\'s, made for the DX7; the',
            'E! card soundbank is GreyMatter Response\'s. They are included unchanged so the',
            'voices play in Dexed; no licence is stated for them. Yamaha and DX7 are',
            'trademarks of Yamaha Corporation. On request of a rights holder they are removed.', '']


def size(path):
    return sum(f.stat().st_size for f in Path(path).rglob('*') if f.is_file() and not f.is_symlink())


def zip_pack():
    DIST.mkdir(exist_ok=True)
    out = DIST / ZIP
    if out.exists():
        out.unlink()
    # The same plugins make the same zip, byte for byte: one time on every file and
    # one order, so a release that changes no plugin changes no checksum, and
    # nobody downloads the pack again for nothing.
    for f in [STAGE / PACK] + sorted((STAGE / PACK).rglob('*')):
        os.utime(f, (FIXED_TIME, FIXED_TIME), follow_symlinks=False)
    names = sorted(str(f.relative_to(STAGE)) for f in (STAGE / PACK).rglob('*'))
    subprocess.run(['zip', '-q', '-X', '-9', '-@', str(out)], cwd=STAGE, check=True,
                   input='\n'.join([PACK] + names).encode())
    sums = DIST / 'SHA256SUMS'
    keep = [l for l in (sums.read_text().splitlines() if sums.exists() else []) if not l.endswith('  ' + ZIP)]
    keep.append('%s  %s' % (sha256(out), ZIP))
    sums.write_text('\n'.join(sorted(keep, key=lambda l: l.split()[-1])) + '\n')
    return out


def sources():
    SOURCES.mkdir(parents=True, exist_ok=True)
    files = []
    for p in PLUGINS:
        if p.get('build'):
            # What was built: the repository as patched, and how it was built
            stem = '%s-%s-source' % (p['key'], p['ref'].lstrip('v'))
            dest = SOURCES / (stem + '.tar.gz')
            src = clone(p)
            subprocess.run(['tar', '--exclude=.git', '--exclude=.stagerig-ref', '--transform', 's,^%s,%s,' % (src.name, stem),
                            '-czf', str(dest), src.name], cwd=src.parent, check=True)
            files += [RECIPES / (p['build'] + '.sh')] + ([RECIPES / (p['build'] + '.patch')] if (RECIPES / (p['build'] + '.patch')).exists() else [])
        elif p.get('source'):
            dest = SOURCES / p['source'].rsplit('/', 1)[1]
            if not dest.exists():
                fetch(p['source'], dest)
        else:
            stem = '%s-%s-source' % (p['key'], p['ref'].lstrip('v'))
            dest = SOURCES / (stem + '.tar.gz')
            if not dest.exists():
                print('  cloning', p['repo'], p['ref'])
                with tempfile.TemporaryDirectory(dir=TOP / 'build') as tmp:
                    url = 'https://github.com/%s.git' % p['repo']
                    if re.fullmatch(r'[0-9a-f]{40}', p['ref']):     # a commit, not a tag
                        run = lambda *a: subprocess.run(['git', '-C', stem] + list(a), cwd=tmp, check=True)
                        subprocess.run(['git', 'init', '-q', stem], cwd=tmp, check=True)
                        run('fetch', '-q', '--depth', '1', url, p['ref'])
                        run('checkout', '-q', 'FETCH_HEAD')
                        run('submodule', '-q', 'update', '--init', '--recursive', '--depth', '1')
                    else:
                        subprocess.run(['git', 'clone', '-q', '--depth', '1', '--recurse-submodules', '--shallow-submodules',
                                        '-b', p['ref'], url, stem], cwd=tmp, check=True)
                    subprocess.run(['tar', '--exclude=.git'] + ['--exclude=%s/%s' % (stem, x) for x in p.get('leave_out', [])] +
                                   ['-czf', str(dest), stem], cwd=tmp, check=True)
        files.append(dest)
    out = DIST / SOURCE_ZIP
    if out.exists():
        out.unlink()
    subprocess.run(['zip', '-q', '-0', '-j', str(out)] + [str(f) for f in files], check=True)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('--base', action='store_true', help='zip the pack whole: a new base, which everyone downloads again '
                                                        '(without it, update-zips.py makes the small update)')
    ap.add_argument('--sources', action='store_true', help='also gather every plugin\'s source')
    a = ap.parse_args()
    root = stage()
    print('\n%s: %d plugins, %.0f MB unpacked' % (root, len(PLUGINS), size(root) / 1e6))
    if a.base:
        out = zip_pack()
        print('%s: %.0f MB' % (out, out.stat().st_size / 1e6))
    else:
        print('dist/%s is left as it is: tools/update-zips.py "%s" makes the update from it' % (ZIP, PACK))
    if a.sources:
        out = sources()
        print('%s: %.0f MB' % (out, out.stat().st_size / 1e6))


if __name__ == '__main__':
    main()
