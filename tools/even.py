"""Evens out a sampled program for live playing, note by note (build-packs.py, programs marked 'even').

The recordings of some libraries jump in level from one key to the next, start
with a slow swell, or are a little out of tune. For each region of a program this adds, after what
the file says: volume= (one loudness, as the ear hears it, for every note and
every strength of touch recorded), offset= (so the note speaks soon after the key) and, where the note
is clearly off, tune=. The recordings are untouched.
"""
import os, re, wave
import numpy as np

MOST_DB = 30.0

def read(f):
    with wave.open(f) as w:
        rate, width, ch, n = w.getframerate(), w.getsampwidth(), w.getnchannels(), w.getnframes()
        d = w.readframes(min(n, rate * 4))
    if width == 2: a = np.frombuffer(d, '<i2').astype(np.float64) / 32768
    elif width == 3:
        b = np.frombuffer(d, np.uint8).reshape(-1, 3).astype(np.int32)
        a = ((b[:, 0] | (b[:, 1] << 8) | (b[:, 2] << 16)) << 8 >> 8) / 8388608.0
    else: raise ValueError('%s: %d bytes a sample' % (f, width))
    return a.reshape(-1, ch).mean(axis=1), rate

def speaks(x, rate, short):
    """The frame where the note is heard well: a third of its level."""
    h = rate // 200
    e = np.sqrt(np.convolve(x ** 2, np.ones(h * 2) / (h * 2), 'same')[::h] + 1e-18)
    top = e[:int((0.6 if short else 1.5) * rate / h)].max()
    return int(np.argmax(e >= top * 0.33)) * h

def loud(x, rate, short):
    """Its level to the ear over the part that is heard: BS.1770's head shelf and bass cut, near enough."""
    n = int((0.25 if short else 1.0) * rate)
    X = np.fft.rfft(x[:n], 1 << 17); f = np.fft.rfftfreq(1 << 17, 1 / rate)
    shelf = 1 + (10 ** 0.4 - 1) * (f ** 2 / (f ** 2 + 1600.0 ** 2)); cut = f ** 4 / (f ** 2 + 38.0 ** 2) ** 2
    return 10 * np.log10(np.sum(np.abs(X) ** 2 * shelf * cut) / n + 1e-15)

def cents_off(x, rate, key, short):
    """How sharp the recording is of its key, in cents: heard in four stretches of it,
    and 0 where they do not agree or it is too little to hear (vibrato, a bow's scrape)."""
    n = 1 << 18; f0 = 440 * 2 ** ((key - 69) / 12); cs = np.arange(-120, 121, 2)
    at = np.array([h * f0 * n / rate for h in range(1, 17) if h * f0 < 5000])[:, None] * 2 ** (cs / 1200)
    whole = at.astype(int); part = at - whole; found = []
    for a, b in ((.02, .2), (.05, .3), (.1, .4), (.15, .5)) if short else ((.1, .7), (.4, 1.2), (.8, 1.8), (.2, 2.2)):
        p = x[int(a * rate):int(b * rate)]
        if len(p) < rate // 12: continue
        X = np.abs(np.fft.rfft(p * np.hanning(len(p)), n))
        found.append(int(cs[np.sqrt(X[whole] * (1 - part) + X[whole + 1] * part).sum(axis=0).argmax()]))
    if len(found) < 3: return 0
    found.sort(); c = float(np.median(found))
    # (nearly a semitone off is heard even where the stretches differ a little)
    near = sum(abs(f - c) <= (20 if abs(c) > 50 else 8) for f in found) >= len(found) - 1
    return c if near and abs(c) >= 12 else 0

def even(sfz, short):
    t = open(sfz, encoding='latin-1').read().replace('\r', '')
    t = re.sub(r'//[^\n]*', '', t)
    base = os.path.dirname(sfz); default = re.search(r'default_path\s*=\s*(.*?)\s*$', t, re.M)
    default = default.group(1).replace('\\', '/') if default else ''
    parts = re.split(r'(<\w+>)', t)
    ops = lambda b: dict(re.findall(r'(\w+)=(.*?)(?=\s+\w+=|\s*$)', b, re.M))
    inherit = {'global': {}, 'master': {}, 'group': {}}; regions = []
    for i in range(1, len(parts), 2):
        kind, o = parts[i][1:-1], ops(parts[i + 1])
        if kind in inherit: inherit[kind] = o
        if kind == 'region':
            r = {}
            for k in ('global', 'master', 'group'): r.update(inherit[k])
            r.update(o); r['at'] = i + 1; regions.append(r)
    for r in regions:
        x, rate = read(os.path.join(base, default, r['sample'].replace('\\', '/')))
        key = int(r['pitch_keycenter']); start = int(r.get('offset', 0))
        soon = int((0.012 if short else 0.035) * rate)
        r['off'] = max(start, speaks(x, rate, short) - soon)
        y = x[r['off']:]
        r['db'] = loud(y, rate, short) + float(r.get('volume', 0))
        r['cents'] = cents_off(y, rate, key, short)
    # One loudness for all: how hard a key is struck is StageRig's sampler's to add, whichever recording plays.
    mid = float(np.median([r['db'] for r in regions])); moved = []
    for r in regions:
        by = max(-MOST_DB, min(MOST_DB, mid - r['db'])); moved.append(abs(by))
        add = '\nvolume=%.1f\noffset=%d' % (float(r.get('volume', 0)) + by, r['off'])
        if r['cents']: add += '\ntune=%d' % -r['cents']
        # past its start, a sustained note fades in over a moment, not a click
        add += '\nampeg_attack=%s' % ('0.003' if short else '0.03')
        parts[r['at']] = parts[r['at']].rstrip() + add + '\n\n'
    open(sfz, 'w', encoding='latin-1').write('// evened out for StageRig: volume, offset, tune and attack set by tools/even.py\n' + ''.join(parts))
    return max(moved)
