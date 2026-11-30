#!/bin/bash
# Builds the stagerig-sounds package for apt, dnf and pacman:
#
#   packaging/build.sh <version>        e.g. 1.1, for the release tag v1.1
#
# Run it after dist/ holds that release's zips and SHA256SUMS. Writes
# dist/stagerig-sounds_<v>_all.deb, dist/stagerig-sounds-<v>-1.noarch.rpm and
# dist/stagerig-sounds-<v>-1-any.pkg.tar.zst (the rpm and Arch ones built in
# Fedora and Arch containers, with docker).
#
# The package is small: the command that downloads the packs (install.sh,
# set to install for everyone and to this release), the packs' checksums, and
# nothing else: the plugins come in the Plugins pack. Installing it downloads the packs
# into /usr/share/stagerig/instruments; removing it takes them away. The packs
# themselves are too big for StageRig's package repositories, which put the
# packages on GitHub Pages (1 GB in all); they stay on this repository's releases.
#
# StageRig's release workflow puts these packages in its signed apt, dnf and
# pacman repositories with its own: it takes them from this repository's
# latest release.
set -euo pipefail
V="${1:?the version, e.g. 1.1}"
HERE="$(cd "$(dirname "$0")" && pwd)"
TOP="$(dirname "$HERE")"
DIST="$TOP/dist"
[ -f "$DIST/SHA256SUMS" ] || { echo "no $DIST/SHA256SUMS"; exit 1; }
for z in $(awk '{print $2}' "$DIST/SHA256SUMS"); do [ -f "$DIST/$z" ] || { echo "no $DIST/$z"; exit 1; }; done

WORK="$(mktemp -d)"
trap 'rm -rf "${WORK:?}"' EXIT

# The files every package holds
mkdir -p "$WORK/src"
sed -e 's/^MODE=user /MODE=system /' -e "s/^RELEASE=latest /RELEASE=v$V /" "$TOP/install.sh" > "$WORK/src/stagerig-sounds"
grep -q '^MODE=system ' "$WORK/src/stagerig-sounds" && grep -q "^RELEASE=v$V " "$WORK/src/stagerig-sounds"
cp "$DIST/SHA256SUMS" "$WORK/src/SHA256SUMS"
cp "$TOP/LICENSE" "$WORK/src/LICENSE"
cp "$HERE/README.package" "$WORK/src/README"

# Debian, Ubuntu, Mint
D="$WORK/deb"
install -Dm755 "$WORK/src/stagerig-sounds" "$D/usr/bin/stagerig-sounds"
install -Dm644 "$WORK/src/SHA256SUMS" "$D/usr/share/stagerig-sounds/SHA256SUMS"
install -Dm644 "$WORK/src/README" "$D/usr/share/doc/stagerig-sounds/README"
install -Dm644 "$HERE/debian/copyright" "$D/usr/share/doc/stagerig-sounds/copyright"
mkdir -p "$D/DEBIAN"
sed "s/@VERSION@/$V/" "$HERE/debian/control" > "$D/DEBIAN/control"
install -m755 "$HERE/debian/postinst" "$HERE/debian/prerm" "$D/DEBIAN/"
dpkg-deb --root-owner-group -Zxz --build "$D" "$DIST/stagerig-sounds_${V}_all.deb"

# Fedora
mkdir -p "$WORK/rpm"
cp "$WORK/src/"* "$HERE/rpm/stagerig-sounds.spec" "$WORK/rpm/"
docker run --rm -v "$WORK/rpm":/src:ro -v "$DIST":/out fedora:latest sh -euc "
  dnf install -y -q rpm-build >/dev/null
  mkdir -p ~/rpmbuild/SOURCES && cp /src/* ~/rpmbuild/SOURCES/
  rpmbuild -bb --define 'version_ $V' ~/rpmbuild/SOURCES/stagerig-sounds.spec
  cp ~/rpmbuild/RPMS/noarch/*.rpm /out/
  chown $(id -u):$(id -g) /out/stagerig-sounds-*.noarch.rpm"

# Arch, Manjaro, EndeavourOS
mkdir -p "$WORK/arch"
cp "$WORK/src/"* "$HERE/arch/PKGBUILD" "$HERE/arch/stagerig-sounds.install" "$WORK/arch/"
sed -i "s/^pkgver=.*/pkgver=$V/" "$WORK/arch/PKGBUILD"     # pkgrel stays as the PKGBUILD says: raise it for a package-only change
chmod -R a+rwX "$WORK/arch"
docker run --rm -v "$WORK/arch":/pkg -v "$DIST":/out archlinux:latest sh -euc "
  pacman -Sy --noconfirm --needed -q binutils fakeroot >/dev/null
  useradd -m b && cd /pkg && su b -c 'makepkg --nodeps --noconfirm'
  cp /pkg/*.pkg.tar.zst /out/
  chown $(id -u):$(id -g) /out/stagerig-sounds-*.pkg.tar.zst"

ls -la "$DIST"/stagerig-sounds[-_]*
