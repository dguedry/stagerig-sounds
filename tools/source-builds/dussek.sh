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
# each key's loudness, A0 to C8, struck softly, medium and hard (dB): all keys on one line, and the low
# keys as much louder struck hard as the rest. The low keys' loudness is mostly in TONE below, after the
# strings: here it would raise the phantom partials, which grow with the strike's square, until the bass
# swelled after each strike
LEVEL = [(-6.86, -6.86, -8.01), (-3.73, -3.73, -4.8), (-3.73, -3.73, -4.71), (-3.48, -3.48, -4.37), (-0.5, -0.5, -1.31), (-2.59, -2.59, -3.32), (0.07, 0.07, -0.57), (-1.92, -1.92, -2.49), (-2.02, -2.02, -2.5), (0.36, 0.36, -0.04), (-1.49, -1.49, -1.8), (-4.76, -4.76, -4.98), (-5.44, -5.44, -5.58), (-3.17, -3.17, -3.23), (-5.55, -5.55, -5.52), (-7.39, -7.39, -7.28), (-3.26, -3.37, -3.16), (-4.06, -3.92, -3.62), (-7.35, -6.69, -6.62), (-7.53, -7.77, -7.76), (-1.69, -1.06, 0.01), (0.34, 1.57, 3.02), (-2.61, -0.52, 1.21), (1.13, 2.64, 3.62), (-2.61, -0.49, 0.35), (3.07, 4.53, 5.88), (2.62, 4.26, 5.89), (0.93, 3, 8.34), (10.09, 12.24, 15.92), (8.49, 10.06, 15.37), (9.68, 11.25, 13.48), (9.09, 9.41, 12.01), (11.63, 12.64, 15.13), (10.51, 10.57, 13.92), (7.51, 6.96, 9.84), (15.76, 14.66, 16.66), (11.5, 10.66, 12.9), (14.02, 13.92, 15.64), (13.21, 11.93, 13.9), (7.41, 6.73, 8.55), (14.09, 13.1, 14.04), (9.9, 9.53, 10.9), (9.31, 9.13, 10.13), (7.85, 7.43, 8.25), (14.31, 12.64, 13.37), (10.94, 10.18, 13.48), (9.03, 8.65, 9.39), (17.91, 16.17, 16.97), (11.93, 10.87, 11.33), (12.45, 11.72, 13.16), (14.5, 12.94, 14.33), (10.54, 10.54, 10.54), (18.84, 18.84, 18.84), (13.24, 13.24, 13.24), (19.6, 19.6, 19.6), (14.13, 14.13, 14.13), (21.27, 21.27, 21.27), (23.37, 23.37, 23.37), (18.07, 18.07, 18.07), (19.88, 19.88, 19.88), (19, 19, 19), (18.98, 18.98, 18.98), (21.46, 21.46, 21.46), (22.71, 22.71, 22.71), (18.52, 18.52, 18.52), (22.26, 22.26, 22.26), (23.01, 23.01, 23.01), (16.52, 16.52, 16.52), (20.25, 20.25, 20.25), (24.01, 24.01, 24.01), (16.13, 16.13, 16.13), (27.47, 27.47, 27.47), (17.18, 17.18, 17.18), (22.3, 22.3, 22.3), (19.2, 19.2, 19.2), (18.37, 18.37, 18.37), (18.12, 18.12, 18.12), (25.81, 25.81, 25.81), (22.4, 22.4, 22.4), (30.81, 30.81, 30.81), (19.71, 19.71, 19.71), (28.28, 28.28, 28.28), (24.11, 24.11, 24.11), (19.21, 19.21, 19.21), (15.25, 15.25, 15.25), (17.53, 17.53, 17.53), (13.6, 13.6, 13.6), (8.13, 8.13, 8.13)]
# the tuning (cents on each key's strings, A0 to C8), as a tuner would by ear, with A4 at 440 Hz: as Grand A
# plays here its keys lie off their strings' pitches by up to 7 cents each way (the bridge pulls them), so
# octaves beat; now each octave's partials meet from A0 to C5 (the 4th and 2nd, or the 2nd and the next
# octave's fundamental), the bass a cent wide, and the treble's fundamentals rise on one smooth stretch to
# 42 cents at C8 (measured in StageRig, room off, and checked by playing it again)
TUNE = {21: 10.1, 22: 8.7, 23: 3.4, 24: 6.1, 25: 5.4, 26: 2.0, 27: 5.0, 28: 3.2, 29: 2.3, 30: 1.1, 31: 0.0, 32: -2.8, 33: 2.1, 34: 1.0, 35: 1.6, 36: -0.3, 37: -0.3, 38: -0.5, 39: -1.8, 40: -1.6, 41: -1.6, 42: -2.4, 43: -2.8, 44: -4.7, 45: -2.2, 46: -1.4, 47: -0.4, 48: -0.1, 49: -0.2, 50: 0.7, 51: 0.4, 52: 0.0, 53: -0.3, 54: -0.4, 55: -0.8, 56: -2.0, 57: -1.6, 58: -1.7, 59: -1.4, 60: -1.1, 61: -1.7, 62: -0.7, 63: -0.8, 64: -1.2, 65: -1.3, 66: -1.2, 67: -1.5, 68: -2.6, 69: -2.0, 70: -2.7, 71: -2.1, 72: -1.8, 73: -3.1, 74: -4.0, 75: -2.2, 76: -2.0, 77: -1.3, 78: -0.5, 79: -0.3, 80: -0.2, 81: 0.3, 82: 0.9, 83: 0.4, 84: 0.0, 85: 0.6, 86: 0.7, 87: 1.2, 88: 2.3, 89: 1.9, 90: 1.3, 91: 4.0, 92: 4.0, 93: 5.2, 94: 4.8, 95: 5.0, 96: 5, 97: 5.7, 98: 6.4, 99: 7.7, 100: 7.6, 101: 7.6, 102: 8.7, 103: 8.2, 104: 6.9, 105: 2.9, 106: 1.2, 107: -0.6, 108: 0.2}
# each note's strings coupled at the bridge a third as strongly, and their unison a third as wide: in Grand A
# the coupling split each note into two pitches 5 to 9 cents apart, so most notes from B2 up beat about once
# a second, and the treble's unisons beat as well; now they beat no more than a well tuned grand's
COUPLING, UNISON = 0.3, 0.3
# one hammer for the whole keyboard: the felt softer on every key alike (dB), and its thump heard on every key, from the middle up most
FELT = -3.0
IMPACT = [(21, 0.0), (36, 0.0), (48, 2.0), (60, 7.0), (72, 8.0), (84, 6.0), (96, 5.0), (108, 5.0)]
# the low strings lose their ring a little sooner, as a concert grand's do (b1, 1/s, all of it up to B2,
# half of it at D3, none above)
RING = 0.35
# the tone by register (dB added to Grand A's own correction: its 15 registers, A0 to A7, by its 61 bands
# from 20 Hz to 20 kHz), so one brightness runs over all keys: in Grand A the bass is short of overtones,
# the middle dull and the top bright. Set by measuring what StageRig plays, the strings' partials apart
# from the hammer's noise, against a concert grand's balance
TONE = [
    [-2.04, -17.08, -23.7, -27.74, -26.49, -17.49, -0.84, 9.06, 7.51, 2.78, 3.24, 8.09, 10.29, 11.23, 12.17, 11.88, 10.61, 10.43, 14.22, 19.72, 21.77, 21.04, 20.89, 22.98, 26.39, 26.38, 25.9, 24.04, 21.89, 14.78, 3.48, -3.94, -1.29, 9.07, 21.9, 29.86, 33.64, 32.37, 25.31, 14.74, 5.2, -1.81, -7.4, -12, -13.2, -14.31, -16.5, -16.52, -13.68, -9.81, -8.37, -7.86, -6.56, -2.38, 2.22, 4.8, 5.62, 5.62, 5.62, 5.62, 5.62],
    [6.36, -0.17, -5.83, -8.89, -8.5, -5.59, -0.22, 7.41, 11.87, 16.81, 20.13, 19.09, 14.53, 11.55, 9.18, 8.46, 6.11, 2.79, 2.79, 8.12, 16.93, 24.22, 25.13, 21.41, 20.23, 21.37, 22.96, 22.72, 20.61, 15.21, 9.07, 5.91, 5.61, 9.74, 16.57, 20.85, 21.9, 18.83, 11.57, 2.72, -4.53, -6.69, -3.93, 2.98, 5.8, 0.68, -8.55, -13.01, -11.39, -8.19, -8.15, -7.52, -5.89, -1.91, 2.24, 4.52, 5.02, 5.02, 5.02, 5.02, 5.02],
    [8.35, 6.4, 4.03, 1.62, -0.38, -1.61, -1.86, 0.61, 3.67, 7.6, 12.92, 17.62, 14.84, 9.75, 11.18, 15.06, 16.57, 16.57, 17.25, 18.68, 21.41, 24.91, 26.87, 28.51, 31.22, 33.24, 32.34, 26.92, 19.83, 14.6, 13.35, 16.26, 20.49, 22.43, 21.9, 19.21, 17.59, 17.02, 14.74, 12.05, 9.86, 9.7, 10.01, 9.01, 5.87, 0.72, -1.26, 0.5, 4.17, 8.09, 9.19, 7.98, 9.06, 12.26, 15.81, 17.58, 17.91, 17.91, 17.91, 17.91, 17.91],
    [10.7, 10.63, 10.6, 10.6, 10.6, 10.61, 10.87, 12.46, 15.54, 18, 19.74, 22.01, 20.72, 15.08, 8.84, 5.35, 2.47, 4.69, 12.59, 18.09, 22.49, 25.28, 26.57, 25.57, 25.23, 27.07, 30.41, 31.03, 29.43, 26.01, 21.81, 18.47, 18.05, 19.07, 19.44, 16.95, 14.26, 12.49, 10.83, 10.75, 13.42, 16.13, 16.58, 16.34, 17.49, 18.57, 13.75, 6.17, 4.35, 6.55, 6.88, 4.68, 4.15, 7.57, 13.08, 16.52, 17.83, 17.83, 17.83, 17.83, 17.83],
    [7.98, 6.92, 5.7, 4.39, 3.09, 1.78, 0.48, -0.82, -2.11, -3.19, -2.89, -1.16, -0.35, 0.18, 3.37, 5.47, 6.87, 6.26, 1.32, -0.28, 9.91, 18.8, 21.99, 20.67, 17.5, 14.78, 12.51, 10.83, 12.05, 15.86, 18.69, 19.66, 20.24, 19.98, 17.08, 12.15, 8.66, 6.81, 5.2, 5.59, 8.95, 14.33, 10.97, 7.21, 4.84, 4.01, 3.47, 4.85, 9.29, 12.75, 12.91, 11.78, 11.93, 13.99, 17.6, 20.18, 22.1, 23.87, 26.23, 27.99, 28.83],
    [-3.42, -4.17, -5.03, -5.95, -6.87, -7.79, -8.7, -9.62, -10.54, -11.45, -12.37, -13.29, -14.19, -15.09, -15.97, -15.03, -13.47, -7.2, -4.74, -2.59, 0.07, 3.03, 5.81, 6.73, 6.08, 5.13, 4.09, 2.98, 1.99, 2.62, 4.25, 5.37, 5.37, 4.44, 4.43, 4.94, 5.28, 3.86, 0.57, -1.35, -1.79, -1.04, 0.56, 3, 6.29, 6.71, 7.38, 10.71, 15.81, 18.54, 17.96, 17, 17.62, 19.64, 23.12, 25.34, 26.34, 26.34, 26.34, 26.34, 26.34],
    [-5.6, -5.69, -5.78, -5.87, -5.96, -6.04, -6.13, -6.22, -6.31, -6.4, -6.49, -6.58, -6.67, -6.76, -6.84, -6.91, -6.87, -6.79, -3.55, -0.84, 4.27, 5.88, 7.64, 8.18, 6.06, 3.64, 2.85, 2.63, 2.04, 1.61, 2.36, 4.06, 4.76, 2.76, 0.76, 0.22, 1.83, 4.59, 6.29, 6.2, 3.97, 1.6, 0.23, 0, 1.3, 4.74, 10.22, 13.16, 17.06, 19.85, 20.35, 20.07, 20.44, 21.82, 22.94, 23.35, 23.61, 23.61, 23.61, 23.61, 23.61],
    [-7.88, -7.66, -7.37, -7.05, -6.74, -6.42, -6.11, -5.79, -5.48, -5.16, -4.85, -4.53, -4.22, -3.9, -3.59, -3.27, -2.96, -2.64, -2.33, -2.12, -2.03, 2.27, 5.69, 8.37, 5.9, 3.65, 1.8, 1.81, 3.59, 4.97, 5.48, 5.56, 6.19, 7.13, 7.87, 7.36, 5.66, 3.53, 1.63, 1.83, 4.7, 8.08, 8.77, 6.39, 4.06, 4.13, 5.75, 8.67, 10.82, 12.8, 12.67, 12.74, 13.59, 14.7, 16.06, 16.77, 17.13, 17.13, 17.13, 17.13, 17.13],
    [-7.91, -7.85, -7.74, -7.61, -7.48, -7.34, -7.21, -7.08, -6.95, -6.82, -6.69, -6.56, -6.43, -6.3, -6.17, -6.03, -5.9, -5.77, -5.64, -5.51, -5.38, -4.92, -1.94, 3.26, 4.36, 2.1, 3.37, 3.67, 3.09, 1.69, 0.98, 1.09, 1.44, 2.66, 4.62, 5.97, 5.76, 4.78, 3.83, 3.05, 2.75, 3.02, 3.31, 3.97, 5.41, 7.6, 9.27, 10.01, 9.9, 8.9, 6.66, 5.68, 6.31, 7.24, 8.22, 8.64, 8.89, 8.89, 8.89, 8.89, 8.89],
    [-7.95, -7.8, -7.63, -7.45, -7.27, -7.34, -8.83, -10.31, -10.53, -10.35, -10.17, -9.98, -9.8, -9.62, -9.43, -9.25, -9.07, -8.88, -8.7, -8.52, -8, -5.48, 0.74, 8.49, 14.1, 16.48, 16.24, 10.56, 4.25, 1.4, -2.06, -5.47, -6.83, -5.05, -1.32, 0.12, -0.7, -2.13, -1.91, 1.28, 5.02, 5.85, 2.55, -2.12, -4.4, -2.72, 2.04, 7.49, 10.22, 10.68, 8.1, 6.9, 7.23, 7.64, 8.84, 9.51, 10.01, 10.01, 10.01, 10.01, 10.01],
    [-7.96, -7.91, -7.83, -7.75, -7.66, -7.97, -10.39, -12.8, -13.33, -13.25, -13.16, -13.08, -12.99, -12.91, -12.83, -12.74, -12.66, -12.58, -12.49, -12.41, -11.83, -8.48, -1.15, 7.03, 12.92, 15.38, 16.51, 16.59, 16.59, 14.81, 7.97, 0.65, -1.72, -3.1, -4.77, -6.94, -9.04, -11.2, -12.86, -11.38, -6.43, -1.21, -0.47, -3.65, -5.76, -5.42, -4.74, -4.98, -6.1, -5.05, -2.28, -2.95, -2.32, -1.97, -0.82, -0.19, 0.3, 0.3, 0.3, 0.3, 0.3],
    [-7.99, -7.97, -7.95, -7.92, -7.89, -8.26, -10.73, -13.21, -13.79, -13.76, -13.74, -13.71, -13.68, -13.66, -13.63, -13.61, -13.58, -13.55, -13.53, -13.5, -12.98, -9.65, -2.24, 6.03, 12.01, 14.46, 15.54, 15.57, 15.59, 15.62, 15.64, 15.52, 13.6, 6.41, -0.98, -5.37, -7.35, -9.51, -12.24, -13.94, -12.3, -9.31, -7.88, -8.02, -7.7, -5.73, -3.51, -3.03, -4.84, -7.12, -8.6, -11.19, -12.36, -12.71, -12.63, -12.54, -12.49, -12.49, -12.49, -12.49, -12.49],
    [-8, -8, -8, -7.99, -7.99, -8.38, -10.88, -13.38, -13.98, -13.98, -13.98, -13.98, -13.97, -13.97, -13.97, -13.97, -13.97, -13.96, -13.96, -13.96, -13.46, -10.18, -2.87, 5.3, 11.17, 13.57, 14.63, 14.63, 14.63, 14.63, 14.63, 14.64, 14.64, 14.64, 14.58, 12.86, 6.06, -1.07, -5.7, -7.76, -9.96, -11.41, -11.67, -11.6, -10.24, -6.46, -1.66, 0.99, -0.96, -4.97, -9.02, -12.38, -14.59, -15.56, -16.73, -17.34, -17.74, -17.74, -17.74, -17.74, -17.74],
    [-8.01, -8.03, -8.05, -8.07, -8.1, -8.51, -11.04, -13.56, -14.2, -14.22, -14.25, -14.27, -14.3, -14.32, -14.34, -14.37, -14.39, -14.42, -14.44, -14.47, -14, -10.76, -3.56, 4.51, 10.28, 12.62, 13.65, 13.62, 13.6, 13.57, 13.55, 13.52, 13.5, 13.47, 13.45, 13.43, 13.4, 13.35, 11.59, 4.78, -2.46, -5.51, -6, -5.6, -3.85, -1.05, 0.87, 1.03, 1.2, 3.76, 8.91, 6.12, 4.88, 4.47, 3.93, 3.57, 3.35, 3.35, 3.35, 3.35, 3.35],
    [-8.03, -8.09, -8.16, -8.25, -8.33, -8.8, -11.38, -13.96, -14.65, -14.74, -14.82, -14.9, -14.98, -15.06, -15.14, -15.23, -15.31, -15.39, -15.47, -15.55, -15.14, -11.98, -4.91, 3.01, 8.65, 10.91, 11.87, 11.79, 11.71, 11.63, 11.55, 11.47, 11.38, 11.3, 11.22, 11.14, 11.06, 10.98, 10.89, 10.81, 10.69, 9, 2.74, -2.81, -0.15, 3.83, 8.88, 15.21, 23.75, 36.16, 36.97, 34.45, 33.13, 32.7, 32.9, 32.96, 33.04, 33.04, 33.04, 33.04, 33.04],
]
d = json.load(open(src + '/instrument.json'))
d['profile'] = 'grand_k'; d['menu']['name'] = 'Grand K'
for n in d['notes']:
    n['level_db'] = [[x + a for x, a in zip(row, LEVEL[n['note'] - 21])] for row in n['level_db']]
    n['excitation']['felt_K'] *= 10 ** (FELT / 20)
    n['string']['b1'] += RING * min(1, (53 - n['note']) / 6) if n['note'] < 51 else 0
    n['impact_db'] = interp(n['note'], IMPACT)
    n['string']['f0'] *= 2 ** (TUNE.get(n['note'], 0.0) / 1200)
    n['string']['kappa_reactive'] *= COUPLING
    n['string']['detune_cents'] = [c * UNISON for c in n['string']['detune_cents']]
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
tone = d['correction']['C_db']
for i, add in enumerate(x for row in TONE for x in row):
    at = tone['o'] + 8 * i
    struct.pack_into('<d', raw, at, struct.unpack_from('<d', raw, at)[0] + add)
d['data']['bytes'] = len(raw)
d['data']['sha256'] = hashlib.sha256(raw).hexdigest()
open(out + '/data.bin', 'wb').write(raw)
json.dump(d, open(out + '/instrument.json', 'w'))
with open(out + '/LICENSE.md', 'a') as f:
    f.write('\n\nGrand K is Grand A with each key\'s level, the hammer\'s felt and thump, the tone by register, the body\'s low ring, the tuning, the strings\' coupling and the bass strings\' damping changed by StageRig Sounds\n'
            '(https://github.com/dguedry/stagerig-sounds, tools/source-builds/dussek.sh), under the same license.\n')
PY
rm -rf /out/dussek-linux && cp -a "$D" /out/dussek-linux
chown -R "${OWNER:-0}" /out/dussek-linux
echo "built: $(du -sh /out/dussek-linux | cut -f1)"
