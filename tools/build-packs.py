#!/usr/bin/env python3
"""Builds the StageRig sound packs from the libraries as their makers ship them.

    build-packs.py <sfzcheck> <out dir> [pack name ...]

For each program, sfizz loads it under strace and every file it opens (the
SFZ, what it includes, every sample) is copied; nothing else is. The program
gets the name StageRig will show; every other .sfz it uses becomes .sfzh (with
the #include lines to match), so StageRig lists only the programs we chose.
Each program is then loaded again from the pack and must have the same
regions and samples as the original, or the build stops.
"""
import os, re, sys, shutil, subprocess, codecs, wave
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from packs import PACKS, CREDITS, TO_FLAC, NOTES, ADD, OURS
from even import even

CHECK, OUT = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
ONLY = sys.argv[3:]
AUDIO = ('.wav', '.flac', '.ogg', '.aif', '.aiff')
DOCS = re.compile(r'(licen[cs]e|readme|copying|credits|changelog|notice).*|.*\.(txt|md|pdf|html?)$', re.I)

def check(path):
    out = subprocess.run([CHECK, path], capture_output=True, text=True, errors='replace').stdout
    m = re.search(r'loaded (\d), regions (\d+), preloaded samples (\d+)', out)
    u = re.search(r'ignored opcodes:(.*)', out)
    return (m.groups() if m else None), sorted((u.group(1) if u else '').split())

def opened(path):
    log = OUT + '/.strace'
    subprocess.run(['strace', '-f', '-qq', '-s', '4096', '-e', 'trace=openat', '-o', log, CHECK, path], capture_output=True)
    files = set()
    for line in open(log, encoding='latin-1'):
        m = re.search(r'openat\(AT_FDCWD, "((?:[^"\\]|\\.)*)", ([^)]*)\) = \d+', line)
        if not m or 'O_DIRECTORY' in m.group(2): continue
        p = codecs.escape_decode(m.group(1).encode('latin-1'))[0].decode('utf-8', 'surrogateescape')
        if os.path.isfile(p): files.add(os.path.realpath(p))
    os.remove(log)
    return files

def leading_silence(f):
    """Frames before a sample speaks (WAV only): 3 ms before it is first heard
    (a hundredth of its peak), or 25 ms before it reaches a tenth, whichever
    is later. A flute's low notes swell in for 150 ms; a player at a keyboard
    hears that as the key being late. A pluck keeps its whole attack."""
    try:
        w = wave.open(f)
    except Exception:
        return 0
    rate, width, ch = w.getframerate(), w.getsampwidth(), w.getnchannels()
    data = w.readframes(min(w.getnframes(), rate))     # the first second is enough
    import numpy as np
    if width == 2: a = np.frombuffer(data, '<i2').astype(np.float32) / 32768
    elif width == 3:
        b = np.frombuffer(data, np.uint8).reshape(-1, 3).astype(np.int32)
        a = ((b[:, 0] | (b[:, 1] << 8) | (b[:, 2] << 16)) << 8 >> 8).astype(np.float32) / 8388608
    elif width == 4: a = np.frombuffer(data, '<i4').astype(np.float32) / 2147483648
    else: return 0
    a = np.abs(a.reshape(-1, ch)).max(axis=1)
    if a.size == 0 or a.max() == 0: return 0
    heard, tenth = np.argmax(a >= a.max() * 0.01), np.argmax(a >= a.max() * 0.1)
    n = max(heard - int(rate * 0.003), tenth - int(rate * 0.025))
    return n if n > int(rate * 0.003) else 0

def trim(sfz):
    """offset= on each region whose sample starts silent, unless the file sets offsets itself."""
    text = open(sfz, encoding='latin-1').read()
    if re.search(r'\boffset\s*=', text): return 0
    base, default, out, n = os.path.dirname(sfz), '', [], 0
    for line in text.split('\n'):
        d = re.match(r'\s*default_path\s*=\s*(.*?)\s*$', line)
        if d: default = d.group(1).replace('\\', '/')
        s = re.match(r'(\s*sample\s*=\s*)(.*?)\s*$', line)
        if s:
            f = os.path.join(base, default, s.group(2).replace('\\', '/'))
            k = leading_silence(f) if os.path.isfile(f) else 0
            if k:
                line = line.rstrip() + '\noffset=%d' % k; n += 1
        out.append(line)
    open(sfz, 'w', encoding='latin-1').write('\n'.join(out))
    return n

def remap(sfz, keys):
    text = open(sfz, encoding='latin-1').read()
    text = re.sub(r'\bkey=(\d+)', lambda m: 'key=%d' % keys.get(int(m.group(1)), int(m.group(1))), text)
    open(sfz, 'w', encoding='latin-1').write(text)

def keep_wav(f):
    """True if a WAV should stay WAV: it carries loop points (a smpl chunk with loops),
    which a FLAC copy may lose, or it is not integer PCM (FLAC cannot hold float)."""
    with open(f, 'rb') as w:
        if w.read(12)[8:12] != b'WAVE': return True
        while True:
            h = w.read(8)
            if len(h) < 8: return False
            n = int.from_bytes(h[4:], 'little')
            if h[:4] == b'fmt ':
                fmt = w.read(n); w.seek(n & 1, 1)
                tag = int.from_bytes(fmt[:2], 'little')
                if tag == 0xFFFE: tag = int.from_bytes(fmt[24:26], 'little')   # extensible: its sub-format
                if tag != 1: return True
                continue
            if h[:4] == b'smpl': return int.from_bytes(w.read(n)[28:32], 'little') > 0   # loop count
            w.seek(n + (n & 1), 1)

def to_flac(dst):
    """Losslessly packs a library's WAVs as FLAC, so the zip stays under GitHub's 2 GB a file.
    WAVs with loop points, and float ones, stay WAV; the SFZ files are pointed at the new names."""
    wavs = [os.path.join(d, f) for d, _, fs in os.walk(dst) for f in fs if f.lower().endswith('.wav')]
    kept = {os.path.basename(f) for f in wavs if keep_wav(f)}   # a name kept anywhere stays WAV everywhere
    done = set()
    for f in wavs:
        if os.path.basename(f) in kept: continue
        subprocess.run(['flac', '-s', '-8', '-f', '--keep-foreign-metadata', '-o', f[:-4] + '.flac', f], check=True)
        os.remove(f); done.add(os.path.basename(f))
    ref = re.compile(r'([^/\\=\s"]+)\.wav\b', re.I)
    for d, _, fs in os.walk(dst):
        for f in fs:
            if not f.lower().endswith(('.sfz', '.sfzh', '.txt')): continue
            p = os.path.join(d, f)
            t = open(p, encoding='latin-1').read()
            t2 = ref.sub(lambda m: m.group(1) + '.flac' if m.group(0) in done else m.group(0), t)
            if t2 != t: open(p, 'w', encoding='latin-1').write(t2)
    return len(done)

INCLUDE = re.compile(r'(#include\s+")([^"]+?)\.sfz(")', re.I)

def build(name, libs):
    top = os.path.join(OUT, name)
    if os.path.exists(top): shutil.rmtree(top)
    credits, listing = [], []
    added = [key for key, _, _, ps in libs if any(p[0] in ADD.get(key, {}) for p in ps)]     # libraries with a program of ours in this pack
    evened = [p[1] for _, _, _, ps in libs for p in ps if p[2] in ('even', 'even short')]
    for key, root, folder, programs in libs:
        root = os.path.realpath(os.path.expanduser(root))
        for rel, text in ADD.get(key, {}).items():
            to = os.path.join(root, rel)
            os.makedirs(os.path.dirname(to), exist_ok=True)
            if isinstance(text, str):
                with open(to, 'w') as f: f.write(text)
            else: shutil.copy2(text, to)
        dst = os.path.join(top, folder)
        files = set()
        for rel, show, *_ in programs:
            src = os.path.join(root, rel)
            assert os.path.isfile(src), src
            got = opened(src)
            assert os.path.realpath(src) in got, 'strace did not see ' + src
            files |= got
        for f in sorted(files):
            if not f.startswith(root + '/'):
                if f.lower().endswith(AUDIO + ('.sfz', '.sfzh')): raise SystemExit('outside the library: ' + f)
                continue                                # the system's own libraries
            to = os.path.join(dst, os.path.relpath(f, root))
            os.makedirs(os.path.dirname(to), exist_ok=True)
            shutil.copy2(f, to)
        if key in TO_FLAC: print('  %d recordings packed as FLAC' % to_flac(dst))
        for f in os.listdir(root):                      # the maker's licence and readme
            if os.path.isfile(os.path.join(root, f)) and DOCS.match(f) and not f.lower().endswith(AUDIO + ('.sfz',)):
                shutil.copy2(os.path.join(root, f), os.path.join(dst, f))
        if key in OURS and os.path.isdir(os.path.join(root, 'licenses')):      # the licence texts of what it was made from
            shutil.copytree(os.path.join(root, 'licenses'), os.path.join(dst, 'licenses'))
        chosen = {os.path.join(dst, p[0]): p[1] for p in programs}
        # Every SFZ but the chosen programs becomes .sfzh, and what includes it says so.
        for d, _, fs in os.walk(dst):
            for f in fs:
                p = os.path.join(d, f)
                if not f.lower().endswith(('.sfz', '.sfzh')): continue
                t = open(p, encoding='latin-1').read()
                t2 = INCLUDE.sub(r'\1\2.sfzh\3', t)
                if t2.startswith('A0 bankname:'): t2 = '// ' + t2     # a broken first line in jRhodes
                if t2 != t: open(p, 'w', encoding='latin-1').write(t2)
                if f.lower().endswith('.sfz') and p not in chosen: os.rename(p, p[:-4] + '.sfzh')
        for rel, show, do_trim, *keys in programs:
            src, old = os.path.join(root, rel), os.path.join(dst, rel)
            new = os.path.join(os.path.dirname(old), show + '.sfz')
            os.rename(old, new)
            t = trim(new) if do_trim is True else 0
            if do_trim in ('even', 'even short'): print('  evened by up to %.0f dB:' % even(new, do_trim == 'even short'), show)
            if keys: remap(new, keys[0])
            a, b = check(src), check(new)
            ok = a[0] and b[0] and a == b
            print('  %-34s %s regions %s, samples %s%s' % (show, 'OK ' if ok else 'BAD', b[0][1] if b[0] else '?', b[0][2] if b[0] else '?',
                                                         ', %d starts trimmed' % t if t else ''))
            if not ok: raise SystemExit('%s differs from %s: %s vs %s' % (new, src, b, a))
            listing.append((show, os.path.relpath(new, top)))
        credits.append(key)
    with open(os.path.join(top, 'CREDITS.txt'), 'w') as c:
        c.write('%s\n%s\n\nFree sounds for StageRig, made from these libraries. Thank you to their makers.\n\n' % (name, '=' * len(name)))
        for key in credits:
            title, who, lic, url = CREDITS[key]
            c.write('%s\n  by %s\n  licence: %s\n  from: %s\n\n' % (title, who, lic, url))
        c.write('Changes for StageRig: the programs were renamed; programs and samples they do\n'
                'not use were left out; the other .sfz files they include were renamed .sfzh,\n'
                'so StageRig lists only the programs; a kit mapped its own way had its drums\n'
                'moved to their General MIDI keys; and on sustained orchestral instruments an\n'
                'offset= skips the silence or slow swell a sample starts with, so the note\n'
                'speaks when the key is pressed. The samples themselves are unchanged.\n\n'
                + (''.join('%s: its WAV recordings are stored as FLAC, which is lossless (the same\n'
                           'sound, bit for bit, in less space); the looped ones stay WAV.\n\n' % CREDITS[k][0]
                           for k in credits if k in TO_FLAC))
                + ('These programs also have each note\'s level, start and tuning evened out (the .sfz\n'
                   'files only; the recordings are as they were): %s.\n\n' % ', '.join(evened) if evened else '')
                + ''.join('%s: %s\n\n' % (CREDITS[k][0], NOTES[k]) for k in credits if k in NOTES and (k in added or k in OURS)) +
                'Programs:\n' + ''.join('  %s  (%s)\n' % x for x in listing))
    size = sum(os.path.getsize(os.path.join(d, f)) for d, _, fs in os.walk(top) for f in fs)
    print('%s: %d programs, %.0f MB' % (name, len(listing), size / 1e6))

os.makedirs(OUT, exist_ok=True)
for name, libs in PACKS:
    if ONLY and name not in ONLY: continue
    print(name)
    build(name, libs)
