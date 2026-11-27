#!/bin/sh
# Installs the StageRig sound packs where StageRig finds them by itself:
# ~/.local/share/sounds/sfz. Run it again to update; a pack already there is
# replaced by the new one.
#
#   curl -fsSL https://github.com/dguedry/stagerig-sounds/releases/latest/download/install.sh | sh
#   curl -fsSL .../install.sh | sh -s -- pianos drums        (only some packs)
#
# Packs: pianos electric-pianos band drums orchestra organs-and-mallets
set -eu

URL="${STAGERIG_SOUNDS_URL:-https://github.com/dguedry/stagerig-sounds/releases/latest/download}"
DEST="$HOME/.local/share/sounds/sfz"
ALL="pianos electric-pianos band drums orchestra organs-and-mallets"
PACKS="${*:-$ALL}"

say() { printf '%s\n' "$*"; }
die() { printf 'Could not install the sounds: %s\n' "$*" >&2; exit 1; }

fetch() {   # url file
    if command -v curl >/dev/null 2>&1; then curl -fL --retry 3 --progress-bar -o "$2" "$1"
    elif command -v wget >/dev/null 2>&1; then wget -q --show-progress -O "$2" "$1"
    else die "neither curl nor wget is installed"; fi
}

unpack() {  # zip folder
    if command -v unzip >/dev/null 2>&1; then unzip -q -o "$1" -d "$2"
    elif command -v bsdtar >/dev/null 2>&1; then bsdtar -xf "$1" -C "$2"
    elif command -v python3 >/dev/null 2>&1; then python3 -m zipfile -e "$1" "$2"
    else die "unzip is not installed (sudo apt install unzip, sudo dnf install unzip or sudo pacman -S unzip)"; fi
}

name_of() { # pianos -> StageRig-Pianos
    case "$1" in
        pianos) echo StageRig-Pianos ;;
        electric-pianos) echo StageRig-Electric-Pianos ;;
        band) echo StageRig-Band ;;
        drums) echo StageRig-Drums ;;
        orchestra) echo StageRig-Orchestra ;;
        organs-and-mallets) echo StageRig-Organs-and-Mallets ;;
        *) die "there is no pack called '$1'. The packs are: $ALL" ;;
    esac
}

for p in $PACKS; do name_of "$p" >/dev/null; done
mkdir -p "$DEST"
TMP=$(mktemp -d "${TMPDIR:-/tmp}/stagerig-sounds.XXXXXX")
trap 'rm -rf "$TMP"' EXIT INT TERM

free=$(df -Pk "$DEST" | awk 'NR == 2 { print int($4 / 1024 / 1024) }')
[ "${free:-0}" -ge 8 ] || die "about 8 GB of free disk space is needed in your home folder (there is ${free:-0} GB)"

say "Downloading the list of packs..."
fetch "$URL/SHA256SUMS" "$TMP/SHA256SUMS" >/dev/null 2>&1 || die "could not reach $URL (are you online?)"

for p in $PACKS; do
    zip="$(name_of "$p").zip"
    say ""; say "Downloading $zip..."
    fetch "$URL/$zip" "$TMP/$zip" || die "the download of $zip stopped. Run this again to retry."
    if command -v sha256sum >/dev/null 2>&1; then
        (cd "$TMP" && grep " $zip\$" SHA256SUMS | sha256sum -c --status) || die "$zip did not download completely. Run this again to retry."
    fi
    folder=$(printf '%s' "${zip%.zip}" | tr '-' ' ')
    rm -rf "${DEST:?}/$folder"
    say "Unpacking into $DEST/$folder..."
    unpack "$TMP/$zip" "$DEST"
    rm -f "$TMP/$zip"
done

say ""; say "Done. In StageRig, Add instrument > Sampled instrument (built in) lists the"
say "new sounds by kind: Pianos & Keys, Strings, Brass and the rest."
