#!/bin/bash
# Runs inside ubuntu:22.04: builds Calf's LV2 plugins with their GTK editors,
# and makes calf.lv2 self-contained: Calf's data (styles, layouts, presets,
# SoundFonts) in data/ beside the plugin, where the patched Calf looks first,
# and the libraries desktops do not all have in lib/.
#   /src  the source, patched (read only)     /out  where calf.lv2 goes
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive
apt-get update -qq
apt-get install -y -qq --no-install-recommends build-essential cmake pkg-config patchelf \
    libgtk2.0-dev libcairo2-dev libfluidsynth-dev lv2-dev libexpat1-dev >/dev/null
cp -a /src /build && cd /build
mkdir -p b && cd b
cmake .. -DCMAKE_BUILD_TYPE=Release -DCMAKE_INSTALL_PREFIX=/usr -DWANT_JACK=OFF -DWANT_LASH=OFF \
    -DWANT_SORDI=OFF -DWANT_DEBUG=OFF | grep -iE 'gui|lv2|fluid|not found' || true
make -j"$(nproc)" >/dev/null
make install DESTDIR=/stage >/dev/null
B=$(find /stage -type d -name calf.lv2 | head -1)
echo "bundle: $B"; ls "$B" | head
# The GUI library may live outside the bundle, named by the bundle's .ttl
grep -rhoE '<[^>]*\.so>' "$B"/*.ttl | sort -u || true
# calf.so and calflv2gui.so are links to /usr/lib/calf: the files themselves go in the bundle
for f in "$B"/*.so; do
    if [ -L "$f" ]; then
        t=$(readlink "$f")
        case "$t" in /*) t="/stage$t" ;; *) t="$(dirname "$f")/$t" ;; esac
        cp --remove-destination -L "$t" "$f"
    fi
done
mkdir -p "$B/data"
cp -a /stage/usr/share/calf/. "$B/data/"
for so in $(grep -rhoE '<[^>]*\.so>' "$B"/*.ttl | tr -d '<>' | sort -u); do
    case "$so" in /*) cp -L "/stage$so" "$B/" ;; esac
done
sed -i -E 's#<(/[^>]*/)([^/>]+\.so)>#<\2>#g' "$B"/*.ttl
mkdir -p "$B/lib"
for f in "$B"/*.so; do
    ldd "$f" | awk '/=>/ {print $3}' | grep -E 'libfluidsynth|libinstpatch|libSDL2|libreadline|libsndio|libportaudio|libmysofa|libjack' | while read -r l; do cp -Ln "$l" "$B/lib/"; done || true
done
for f in "$B"/*.so; do patchelf --set-rpath '$ORIGIN/lib' "$f"; done
for l in "$B"/lib/*; do [ -e "$l" ] && patchelf --set-rpath '$ORIGIN' "$l"; done
rm -rf /out/calf.lv2 && cp -a "$B" /out/
chown -R "${OWNER:-0}" /out/calf.lv2
echo "built: $(du -sh /out/calf.lv2 | cut -f1)"
