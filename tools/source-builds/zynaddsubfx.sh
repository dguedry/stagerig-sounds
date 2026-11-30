#!/bin/bash
# Runs inside ubuntu:22.04: builds ZynAddSubFX's LV2 plugin with its FLTK editor,
# and makes ZynAddSubFX.lv2 self-contained: the editor, the banks and presets,
# and the libraries desktops do not all have, beside the plugin.
#   /src  the source, patched (read only)     /out  where ZynAddSubFX.lv2 goes
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive
apt-get update -qq
apt-get install -y -qq --no-install-recommends build-essential cmake pkg-config patchelf \
    libfftw3-dev liblo-dev libmxml-dev zlib1g-dev libfltk1.3-dev fluid libgl-dev libglu1-mesa-dev libxpm-dev libx11-dev \
    libasound2-dev libjack-jackd2-dev >/dev/null
cp -a /src /build && cd /build
mkdir -p b && cd b
cmake .. -DCMAKE_BUILD_TYPE=Release -DGuiModule=fltk -DCompileTests=OFF -DCMAKE_INSTALL_PREFIX=/usr -DPluginLibDir=lib >/dev/null
make -j"$(nproc)" >/dev/null
make install DESTDIR=/stage >/dev/null
B=/stage/usr/lib/lv2/ZynAddSubFX.lv2
ls "$B"
cp /stage/usr/bin/zynaddsubfx-ext-gui "$B/"
cp -a /build/instruments/banks "$B/banks"
[ -d /stage/usr/share/zynaddsubfx/presets ] && cp -a /stage/usr/share/zynaddsubfx/presets "$B/presets" || true
# The libraries not every desktop has go in lib/, found through $ORIGIN
mkdir -p "$B/lib"
for f in "$B"/*.so "$B/zynaddsubfx-ext-gui"; do
    ldd "$f" | awk '/=>/ {print $3}' | grep -E 'libfftw3|liblo\.|libmxml|libfltk|libXpm|libjpeg|libpng|libfontconfig_|libXft|libXinerama|libXfixes|libXcursor|libXrender' | while read -r l; do cp -Ln "$l" "$B/lib/"; done || true
done
for f in "$B"/*.so; do patchelf --set-rpath '$ORIGIN/lib' "$f"; done
patchelf --set-rpath '$ORIGIN/lib' "$B/zynaddsubfx-ext-gui"
for l in "$B"/lib/*; do patchelf --set-rpath '$ORIGIN' "$l"; done
rm -rf /out/ZynAddSubFX.lv2 && cp -a "$B" /out/
chown -R "${OWNER:-0}" /out/ZynAddSubFX.lv2
echo "built: $(du -sh /out/ZynAddSubFX.lv2 | cut -f1)"
