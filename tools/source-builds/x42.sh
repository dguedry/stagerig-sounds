#!/bin/bash
# Runs inside ubuntu:22.04: builds an x42 / setBfree LV2 bundle from source.
# Robin Gareus's own downloads are built with a registration check (robtk's
# WITH_SIGNATURE) that hides the plugin's window behind "not registered" until
# a licence file is bought; a build from source has no check, as the GPL allows.
#   /src  the source (read only)     /out  where the .lv2 bundles go
#   Every LV2 bundle it installs goes to /out as <name>.lv2 (setBfree installs b_whirl, not b_whirl.lv2).
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive
apt-get update -qq
apt-get install -y -qq --no-install-recommends build-essential pkg-config patchelf lv2-dev \
    libcairo2-dev libpango1.0-dev libglu1-mesa-dev libgl1-mesa-dev libx11-dev \
    libftgl-dev libfreetype6-dev zlib1g-dev libjack-jackd2-dev libsndfile1-dev libsamplerate0-dev \
    libfftw3-dev libasound2-dev git ca-certificates xxd ttf-bitstream-vera >/dev/null
cp -a /src /build && cd /build
git config --global --add safe.directory "*"     # the copy is root's, the clone was not: else no version from git describe
# setBfree's organ window: its font built in (FONTFILE=verabd.h), not read from a path the desktop may lack
if [ -d b_synth ]; then cp /usr/share/fonts/truetype/ttf-bitstream-vera/VeraBd.ttf b_synth/; MAKE_VARS="${MAKE_VARS:-} FONTFILE=verabd.h"; fi
# no WITH_SIGNATURE / LIC_CFLAGS: the window is never locked
make -j"$(nproc)" PREFIX=/usr ${MAKE_VARS:-} LIC_CFLAGS= LIC_LOADLIBES= OPTIMIZATIONS="-O3 -ffast-math -fomit-frame-pointer -fvisibility=hidden" \
    ${MAKE_TARGET:-} >/build/make.log 2>&1 || { tail -40 /build/make.log; exit 1; }
make install DESTDIR=/stage PREFIX=/usr ${MAKE_VARS:-} LIC_CFLAGS= LIC_LOADLIBES= ${MAKE_TARGET:+${MAKE_TARGET}_install} >/dev/null 2>&1 || make install DESTDIR=/stage PREFIX=/usr >/dev/null
L=$(find /stage -type d -path "*/lib/lv2" | head -1)
[ -n "$L" ] || { echo "nothing installed"; exit 1; }
for B in "$L"/*/; do
    B=${B%/}; b=$(basename "$B"); b=${b%.lv2}.lv2
    if grep -rl -E 'x42_license|Unregistered error' "$B"/*.so; then echo "$b still has the registration check"; exit 1; fi
    # libraries a desktop may lack go beside the plugin
    mkdir -p "$B/lib"
    for f in "$B"/*.so; do
        ldd "$f" | awk '/=>/ {print $3}' | grep -E 'libGLU|libftgl|libfftw3' | while read -r l; do cp -Ln "$l" "$B/lib/"; done || true
    done
    if [ -n "$(ls "$B/lib")" ]; then
        for f in "$B"/*.so; do patchelf --set-rpath '$ORIGIN/lib' "$f"; done
        for l in "$B"/lib/*; do patchelf --set-rpath '$ORIGIN' "$l"; done
    else rmdir "$B/lib"; fi
    rm -rf "/out/$b" && cp -a "$B" "/out/$b"
    echo "built $b: $(du -sh "/out/$b" | cut -f1)"; for f in /out/$b/*.so; do echo "  $(basename $f): $(ldd $f | awk '/=>/ {print $1}' | tr '\n' ' ')"; done
done
chown -R "${OWNER:-0}" /out
