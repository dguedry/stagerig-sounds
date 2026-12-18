#!/usr/bin/env python3
"""Trumpet - Slurred: notes that hold. A held note keeps its level, and a trill on it does not die away.

The recordings are a player's whole breath, fading as it runs out. Each is levelled -- the slow fade
taken out, the vibrato left in -- and given a sustain loop: a stretch of about a second from the
steady part whose two ends are alike, the same place in the wave and in the vibrato, which the note
goes round, crossfaded, for as long as the key is down. The levelled recordings are written to
libraries/iowa-trumpet/held (the pack has them as Brass/Trumpet/held/), cut off after the loop, and
"Trumpet - Slurred.sfz" here is rewritten to play them. Run again after any change to the .sfz's
regions or to make-high-notes.py; it starts from the recordings each time.

The .sfz also has a bend of its own, apart from the pitch wheel: CC 117 up and CC 118 down, ten steps
a semitone. StageRig's Voice plays a lip trill with it, as one note with its pitch flipped.

  make-held-notes.py [libraries folder, default ../../libraries]
"""
import sys, os, re, wave
import numpy as np

FADE = 0.1          # the loop's crossfade, seconds

def read(path):
    w = wave.open(path); n, sr, ch, sw = w.getnframes(), w.getframerate(), w.getnchannels(), w.getsampwidth()
    raw = w.readframes(n)
    if sw == 3:
        a = np.frombuffer(raw, dtype=np.uint8).reshape(-1, 3).astype(np.int32)
        x = a[:, 0] | (a[:, 1] << 8) | (a[:, 2] << 16); x = np.where(x >= 1 << 23, x - (1 << 24), x) / float(1 << 23)
    elif sw == 2: x = np.frombuffer(raw, dtype=np.int16) / 32768.0
    else: raise SystemExit(path + ": sample width %d" % sw)
    return x.reshape(-1, ch), sr

def write(path, x, sr):
    v = np.clip(np.round(x * (1 << 23)), -(1 << 23), (1 << 23) - 1).astype(np.int32).reshape(-1)
    b = np.empty((len(v), 3), dtype=np.uint8)
    b[:, 0] = v & 255; b[:, 1] = (v >> 8) & 255; b[:, 2] = (v >> 16) & 255
    w = wave.open(path, 'wb'); w.setnchannels(x.shape[1]); w.setsampwidth(3); w.setframerate(sr); w.writeframes(b.tobytes()); w.close()

def level(x, sr):
    """The slow fade out of it: the loudness over 0.4 s held where it was at 0.4 s."""
    mono = x.mean(1)
    win = int(0.4 * sr)
    csum = np.concatenate(([0.0], np.cumsum(mono ** 2)))
    centre = np.arange(len(mono))
    lo = np.clip(centre - win // 2, 0, len(mono)); hi = np.clip(centre + win // 2, 0, len(mono))
    env = np.sqrt((csum[hi] - csum[lo]) / np.maximum(1, hi - lo)) + 1e-9
    t0 = int(0.4 * sr)
    if t0 >= len(mono): return x
    gain = np.ones(len(mono))
    gain[t0:] = np.clip(env[t0] / env[t0:], 0.5, 5.0)
    return x * gain[:, None]

def find(mono, sr):
    X = int(FADE * sr)
    best = None
    for start in np.arange(0.45, 2.0, 0.02):
        s = int(start * sr)
        a = mono[s - X:s + X]
        lo, hi = s + int(0.6 * sr), min(s + int(2.2 * sr), len(mono) - X - int(0.9 * sr))
        if hi - lo < sr // 10: continue
        region = mono[lo - X:hi + X]
        size = 1 << (len(region) + len(a) - 2).bit_length()
        valid = len(region) - len(a) + 1
        corr = np.fft.irfft(np.fft.rfft(region, size) * np.conj(np.fft.rfft(a, size)), size)[:valid]
        csum = np.concatenate(([0.0], np.cumsum(region ** 2)))
        power = csum[2 * X:2 * X + valid] - csum[:valid]
        alike = corr / (np.sqrt(power * (a ** 2).sum()) + 1e-12)
        gain = 20 * np.log10(np.sqrt(power / (a ** 2).sum()) + 1e-12)
        score = alike - 0.1 * np.abs(gain)
        k = int(score.argmax())
        if best is None or score[k] > best[0]: best = (float(score[k]), s, lo + k, float(alike[k]), float(gain[k]))
    return best

def main():
    here = os.path.dirname(os.path.abspath(__file__))
    libs = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, '../../libraries')
    sources = {'susvib': os.path.join(libs, 'vsco2-ce/x/VSCO-2-CE-1.1.0/Brass/Trumpet/susvib'), 'high': os.path.join(libs, 'iowa-trumpet/high')}
    outDir = os.path.join(libs, 'iowa-trumpet/held')
    os.makedirs(outDir, exist_ok=True)
    for old in os.listdir(outDir):
        if old.endswith('.wav'): os.remove(os.path.join(outDir, old))
    sfz = os.path.join(here, 'Trumpet - Slurred.sfz')
    found, out = {}, []
    for line in open(sfz):
        if line.startswith('ampeg_dynamic=1'): out.append('ampeg_dynamic=1 pitch_oncc117=1270 pitch_smoothcc117=2 pitch_oncc118=-1270 pitch_smoothcc118=2\n'); continue
        line = re.sub(r' loop_mode=\S+ loop_start=\d+ loop_end=\d+ loop_crossfade=\S+', '', line)
        m = re.match(r'(<region> sample=Brass/Trumpet/)(\w+)/(.+?\.wav)( .*)$', line.rstrip('\n'))
        if not m: out.append(line); continue
        name = m.group(3)
        folder = m.group(2) if m.group(2) != 'held' else ('high' if name.startswith('Trumpet ') else 'susvib')
        if name not in found:
            x, sr = read(os.path.join(sources[folder], name))
            x = level(x, sr)
            b = find(x.mean(1), sr)
            if b is not None and b[3] >= 0.6:
                write(os.path.join(outDir, name), x[:b[2] + int(0.3 * sr)], sr)
                found[name] = b
            else: found[name] = None
            print('%-40s %5.2f s  %s' % (name, len(x) / sr, 'no loop' if b is None else 'loop %.2f to %.2f s, alike %.3f, %+.1f dB%s' % (b[1] / sr, b[2] / sr, b[3], b[4], '' if b[3] >= 0.6 else '  (left as it was)')))
        b = found[name]
        if b is None: out.append('%s%s/%s%s\n' % (m.group(1), folder, name, m.group(4))); continue
        out.append('%sheld/%s%s loop_mode=loop_continuous loop_start=%d loop_end=%d loop_crossfade=%.2f\n' % (m.group(1), name, m.group(4), b[1], b[2], FADE))
    open(sfz, 'w').writelines(out)

main()
