#!/bin/bash
# Runs inside ubuntu:22.04: builds Dussek and Weidinger, its brass plugin (their
# VST3s), from source, packs them as their maker's own script does, and adds one
# piano made from Dussek's Grand A: Grand K, the piano of the ready sound
# "StageRig Piano".
#   /src  the source (read only)     /out  where dussek-linux goes
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive
apt-get update -qq
apt-get install -y -qq --no-install-recommends build-essential cmake pkg-config git python3 curl ca-certificates \
    libgl-dev libx11-dev libxext-dev libxrandr-dev libxcursor-dev libdbus-1-dev \
    libjack-jackd2-dev libasound2-dev libpulse-dev >/dev/null
curl -sSf https://sh.rustup.rs | sh -s -- -y --profile minimal --default-toolchain stable >/dev/null 2>&1
. "$HOME/.cargo/env"
rustc --version
cp -a /src /build && cd /build
git config --global --add safe.directory /build
# the patch's new instruments (the alto saxophone): package.sh takes the committed ones (git ls-files)
git add instruments
cmake -S plugin -B plugin/build -DCMAKE_BUILD_TYPE=Release >/dev/null
cmake --build plugin/build -j"$(nproc)" --target dussek-vst3 weidinger-vst3 >/dev/null
# only what every desktop has, as its maker's release checks
for p in dussek weidinger; do
    objdump -p plugin/build/bin/$p.vst3/Contents/x86_64-linux/$p.so | awk '/NEEDED/{print $2}'
done
D=$(plugin/tools/package.sh linux | tail -n 1)
python3 - "$D/instruments" <<'PY'
import json, shutil, sys, os
src, out = sys.argv[1] + '/grand_a', sys.argv[1] + '/grand_k'
os.makedirs(out)
shutil.copy(src + '/data.bin', out); shutil.copy(src + '/LICENSE.md', out)
def interp(x, pts):
    if x <= pts[0][0]: return float(pts[0][1])
    for (a, va), (b, vb) in zip(pts, pts[1:]):
        if x <= b: return va + (vb - va) * (x - a) / (b - a)
    return float(pts[-1][1])
# each key's loudness, A0 to C8: low, middle and high even
LEVEL = [4.04, 5.3, 3.15, 2.61, 7.72, 9.55, 7.74, 6.96, 6.52, 6.26, 6.52, 6, 8.68, 10.31, 5.11, 5.36, 9.94, 8.77, 8.57, 10.89, 8.56, 4.92, 9.31, 7.66, 10.83, 10.85, 8.41, 7.44, 11.35, 9.12, 8.87, 14, 10.55, 10.89, 11.64, 13.71, 15.13, 14.45, 13.76, 14.61, 11.83, 10.92, 13.26, 11.05, 8.79, 10.61, 11.69, 11.23, 11.18, 12.35, 13.13, 12.9, 13.25, 13.61, 15.22, 14.61, 14.95, 14.03, 14.69, 14.66, 13.16, 13.95, 12.55, 12.5, 11.45, 12.32, 11.89, 12.92, 11.5, 12.95, 12.42, 10.02, 9.24, 11.63, 8.59, 10.23, 11.19, 13.51, 10.7, 13.21, 11.17, 10.48, 6.97, 9.31, 7.89, 6.62, 5.97, 6.13]
# the bass tuned up (cents, A0 to B1): as Grand A sounds, each octave there was 3 to 11 cents narrow, more
# the lower it went, so octaves and chords beat; now each key's 4th partial sits 2 cents over the 2nd of the
# key an octave up, the stretch the tenor already has (measured in StageRig, room off)
TUNE = {21: 15.2, 22: 14.9, 23: 8.4, 24: 10.9, 25: 10.0, 26: 9.2, 27: 8.0, 28: 7.4, 29: 6.3, 30: 6.3, 31: 5.4, 32: 4.7, 33: 8.3, 34: 4.9, 35: 3.2}
# the hammer's thump by key: soft in the bass, plain to hear from C5 up
IMPACT = [(21, -6), (48, -4), (72, 0), (84, 6), (93, 11), (108, 13)]
d = json.load(open(src + '/instrument.json'))
d['profile'] = 'grand_k'; d['menu']['name'] = 'Grand K'
for n in d['notes']:
    a = LEVEL[n['note'] - 21]
    n['level_db'] = [[x + a for x in row] for row in n['level_db']]
    n['impact_db'] = interp(n['note'], IMPACT)
    n['string']['f0'] *= 2 ** (TUNE.get(n['note'], 0.0) / 1200)
d['impact']['cutoff_hz'] = 2500.0
# the body rings on under every note (as a grand's soundboard does under the middle and the top):
# its response at the recording's microphones gets, over 2 s, its own board modes from 35 to 160 Hz as
# decaying sines (1.5 s to die away 60 dB; 0.3 s under 90 Hz, where they would boom on low keys), at
# the strength of the response's own 40-250 Hz in its first 50 ms. The low keys' levels above were
# evened again after it, note by note.
import math, struct, hashlib
from array import array
raw = bytearray(open(out + '/data.bin', 'rb').read())
board = d['board']['f']
modes = [struct.unpack_from('<d', raw, board['o'] + 8 * i)[0] for i in range(board['n'])]
modes = [f for f in modes if 35 < f < 160]
PHASE = {"v": [[5.057983, 5.076442, 3.237886, 1.795743, 0.338857, 2.408778, 2.566513, 0.284472], [0.306354, 6.278009, 4.098956, 1.473471, 2.732856, 6.120992, 5.640275, 5.30446]], "h": [[2.465551, 3.097755, 4.251765, 0.382035, 3.490913, 1.705581, 5.527011, 0.403471], [4.267423, 5.466927, 1.428284, 5.626267, 5.480166, 0.116347, 4.445326, 0.007538]]}
SCALE = {"v": [0.0034405568482883697, 0.0045561644816029334], "h": [0.005490768496367652, 0.004768887649959446]}
SR, N = d['reference_sr'], int(2.0 * d['reference_sr'])
for pol in ('v', 'h'):
    e = d['radiation'][pol]['body']
    old = array('f'); old.frombytes(bytes(raw[e['ir']['o']:e['ir']['o'] + 4 * e['ir']['n']]))
    new = array('f')
    for c in range(e['channels']):
        decay = [math.exp(-6.91 / SR / (1.5 if f >= 90 else 0.3)) for f in modes]
        w = [2 * math.pi * f / SR for f in modes]
        amp = [1.0] * len(modes)
        k, ph = SCALE[pol][c], PHASE[pol][c]
        for i in range(N):
            x = old[c * e['len'] + i] if i < e['len'] else 0.0
            x += k * (1 - math.exp(-i / SR / 0.02)) * sum(a * math.sin(wm * i + p) for a, wm, p in zip(amp, w, ph))
            amp = [a * g for a, g in zip(amp, decay)]
            new.append(x)
    e['ir'] = {'o': len(raw), 'n': len(new), 't': 'f32'}
    e['len'] = N
    raw += new.tobytes()
d['data']['bytes'] = len(raw)
d['data']['sha256'] = hashlib.sha256(raw).hexdigest()
open(out + '/data.bin', 'wb').write(raw)
json.dump(d, open(out + '/instrument.json', 'w'))
with open(out + '/LICENSE.md', 'a') as f:
    f.write('\n\nGrand K is Grand A with each key\'s level, the hammer\'s thump, the body\'s low ring and the bass\'s tuning changed by StageRig Sounds\n'
            '(https://github.com/dguedry/stagerig-sounds, tools/source-builds/dussek.sh), under the same license.\n')
PY
rm -rf /out/dussek-linux && cp -a "$D" /out/dussek-linux
chown -R "${OWNER:-0}" /out/dussek-linux
echo "built: $(du -sh /out/dussek-linux | cut -f1)"
