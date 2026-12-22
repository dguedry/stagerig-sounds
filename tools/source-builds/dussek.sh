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
LEVEL = [4.37, 6.2, 7.7, 7.54, 8.39, 8.88, 7.83, 6.43, 7.19, 8.97, 9.17, 8.37, 9.41, 10.49, 8.09, 8.99, 10.31, 8.8, 8.56, 10.79, 9.42, 9.74, 11.72, 9.66, 9.73, 11.31, 8.17, 8.21, 11.61, 10.79, 10.3, 11.47, 9.75, 10.96, 11.75, 13.76, 15.04, 14.46, 13.7, 14.61, 11.83, 10.92, 13.26, 11.05, 8.79, 10.61, 11.69, 11.23, 11.18, 12.35, 13.13, 12.9, 13.25, 13.61, 15.22, 14.61, 14.95, 14.03, 14.69, 14.66, 13.16, 13.95, 12.55, 12.5, 11.45, 12.32, 11.89, 12.92, 11.5, 12.95, 12.42, 10.02, 9.24, 11.63, 8.59, 10.23, 11.19, 13.51, 10.7, 13.21, 11.17, 10.48, 6.97, 9.31, 7.89, 6.62, 5.97, 6.13]
# the hammer's thump by key: soft in the bass, plain to hear from C5 up
IMPACT = [(21, -6), (48, -4), (72, 0), (84, 6), (93, 11), (108, 13)]
d = json.load(open(src + '/instrument.json'))
d['profile'] = 'grand_k'; d['menu']['name'] = 'Grand K'
for n in d['notes']:
    a = LEVEL[n['note'] - 21]
    n['level_db'] = [[x + a for x in row] for row in n['level_db']]
    n['impact_db'] = interp(n['note'], IMPACT)
d['impact']['cutoff_hz'] = 2500.0
json.dump(d, open(out + '/instrument.json', 'w'))
with open(out + '/LICENSE.md', 'a') as f:
    f.write('\n\nGrand K is Grand A with each key\'s level and the hammer\'s thump changed by StageRig Sounds\n'
            '(https://github.com/dguedry/stagerig-sounds, tools/source-builds/dussek.sh), under the same license.\n')
PY
rm -rf /out/dussek-linux && cp -a "$D" /out/dussek-linux
chown -R "${OWNER:-0}" /out/dussek-linux
echo "built: $(du -sh /out/dussek-linux | cut -f1)"
