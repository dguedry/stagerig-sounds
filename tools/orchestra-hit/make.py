#!/usr/bin/env python3
"""Makes the Orchestra Hit samples: one stab of the whole orchestra for every key,
mixed from VSCO 2 CE's short strings and brass, timpani and winds.

    make.py <folder of rendered notes> <out folder>

The rendered notes are one file per instrument, "<its program's name>.f32": every
key of its range at full strength, 83968 stereo float frames each, back to back,
as render.cpp (built against sfizz) writes them from the built Orchestra pack:
    render "<pack>/VSCO 2 CE/Violins - Short.sfz" "Violins - Short.f32" 55 86 120 0.5 1.75
The out folder is libraries/orchestra-hit, where packs.py takes them from.
Four hits, each its own voicing over the key played:
  minor      the hit of Stravinsky's Infernal Dance: the root in octaves from the
             basses to the piccolo, the minor third and the fifth in the middle
  major      the same with a major third
  open       root and fifth only, for any key
  petrushka  the root's major chord below, the major chord a tritone away above
"""
import sys, os, subprocess, wave
import numpy as np

SRC, OUT = sys.argv[1], sys.argv[2]
SR, FRAMES = 48000, 83968
LOW, HIGH = 36, 72                       # the keys sampled: C2 to C5
# instrument: (lowest key, highest key, sustained?, pan -1..1)
INS = {
    'Double Bass - Short': (24, 60, False, 0.35), 'Tuba - Short': (29, 62, False, 0.2), 'Timpani': (36, 60, False, 0.0),
    'Cellos - Short': (36, 77, False, 0.25), 'Bassoon': (34, 75, True, 0.1), 'Trombone - Short': (34, 70, False, 0.3),
    'French Horn - Short': (33, 77, False, -0.3), 'Violas - Short': (48, 86, False, 0.1), 'Trumpet - Short': (52, 84, False, 0.2),
    'Violins - Short': (55, 86, False, -0.35), 'Flute': (60, 96, True, -0.1), 'Piccolo': (67, 91, True, -0.15),
}
def voicing(kind):
    t = {'minor': 3, 'major': 4}.get(kind)
    third = lambda base: base + t if t else base + 7          # open: a fifth where the third would be
    low = [('Double Bass - Short', -12, 1.0), ('Double Bass - Short', 0, 0.7), ('Tuba - Short', -12, 0.9), ('Timpani', 0, 1.1),
           ('Cellos - Short', 0, 0.9), ('Bassoon', 0, 0.35)]
    if kind == 'petrushka':
        return low + [('Trombone - Short', 0, 0.9), ('Trombone - Short', 7, 0.7), ('French Horn - Short', 12, 0.8), ('French Horn - Short', 16, 0.7),
                      ('Cellos - Short', 12, 0.6), ('Violas - Short', 16, 0.7), ('Violas - Short', 19, 0.6),
                      ('Trumpet - Short', 18, 0.9), ('Trumpet - Short', 22, 0.8), ('Violins - Short', 25, 0.9), ('Violins - Short', 30, 0.8),
                      ('Flute', 34, 0.3), ('Piccolo', 37, 0.25)]
    return low + [('Cellos - Short', 12, 0.7), ('Trombone - Short', 0, 0.9), ('Trombone - Short', 7, 0.6),
                  ('French Horn - Short', 12, 0.8), ('French Horn - Short', third(12), 0.6),
                  ('Violas - Short', 12, 0.7), ('Violas - Short', third(12), 0.6),
                  ('Trumpet - Short', 19, 0.6), ('Trumpet - Short', 24, 0.95),
                  ('Violins - Short', 24, 0.9), ('Violins - Short', third(24), 0.5), ('Violins - Short', 31, 0.5), ('Violins - Short', 36, 0.8),
                  ('Flute', 36, 0.3), ('Piccolo', 48, 0.25)]

_cache = {}
def note(ins, key):
    """One note, its start at 10 ms, as loud as any other (by the first 300 ms)."""
    lo, hi, sus, pan = INS[ins]
    while key > hi: key -= 12
    while key < lo: key += 12
    if (ins, key) in _cache: return _cache[(ins, key)]
    if ins not in _cache: _cache[ins] = np.memmap(os.path.join(SRC, ins + '.f32'), np.float32, 'r').reshape(-1, FRAMES, 2)
    a = np.array(_cache[ins][key - lo])
    env = np.abs(a).max(axis=1)
    start = int(np.argmax(env > 0.1 * env.max()))
    lead = int(0.010 * SR)
    out = np.zeros_like(a)
    if start >= lead: out[:FRAMES - (start - lead)] = a[start - lead:]
    else: out[lead - start:] = a[:FRAMES - (lead - start)]
    if sus: out *= np.exp(-np.arange(FRAMES) / (0.16 * SR))[:, None]       # a held wind note, made a stab
    body = out[lead:lead + int(0.3 * SR)]
    out /= max(1e-6, float(np.sqrt((body ** 2).mean())))
    out[:, 0] *= min(1.0, 1.0 - pan); out[:, 1] *= min(1.0, 1.0 + pan)
    _cache[(ins, key)] = out
    return out

def hit(kind, key):
    mix = np.zeros((FRAMES, 2), np.float32)
    for ins, off, gain in voicing(kind):
        mix += gain * note(ins, key + off)
    n = int(1.6 * SR)
    mix = mix[:n]
    fade = int(0.5 * SR)
    mix[-fade:] *= (np.cos(np.linspace(0, np.pi, fade)) * 0.5 + 0.5)[:, None]
    mix /= np.abs(mix).max()
    mix = np.tanh(1.6 * mix) / np.tanh(1.6)                 # a little of the tape it would have been on
    return mix * 10 ** (-1.0 / 20)

NAMES = 'C C# D D# E F F# G G# A A# B'.split()
os.makedirs(OUT, exist_ok=True)
for kind in ('minor', 'major', 'open', 'petrushka'):
    for key in range(LOW, HIGH + 1):
        a = hit(kind, key)
        name = 'hit %s %d %s%d' % (kind, key, NAMES[key % 12], key // 12 - 1)
        wav = os.path.join(OUT, name + '.wav')
        with wave.open(wav, 'wb') as w:
            w.setnchannels(2); w.setsampwidth(3); w.setframerate(SR)
            i = np.clip(np.round(a * 8388607), -8388608, 8388607).astype('<i4')
            w.writeframes(i.view(np.uint8).reshape(-1, 4)[:, :3].tobytes())
        subprocess.run(['flac', '--totally-silent', '-8', '-f', '--delete-input-file', wav], check=True)
    print(kind, 'done')
