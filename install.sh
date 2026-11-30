#!/bin/sh
# Installs the StageRig sound packs, and StageRig Plugins (free synths and
# effects), where StageRig finds them by itself.
#
# For yourself, into ~/.local/share/sounds/sfz (the plugins into
# ~/.local/share/stagerig/StageRig Plugins):
#   curl -fsSL https://github.com/dguedry/stagerig-sounds/releases/latest/download/install.sh | sh
#   curl -fsSL .../install.sh | sh -s -- pianos drums        (only some packs)
#
# For everyone on the computer, into /usr/share/stagerig/instruments (the
# plugins into /usr/lib/stagerig/StageRig Plugins): the
# stagerig-sounds package (sudo apt install stagerig-sounds, or dnf, or pacman)
# runs this as /usr/bin/stagerig-sounds. "sudo stagerig-sounds" tries again
# after a download that stopped; "sudo stagerig-sounds --remove" takes them away.
#
# Run it again to update: a pack already there and unchanged is kept.
# Packs: pianos electric-pianos band drums orchestra organs-and-mallets plugins
set -eu

MODE=user                   # the package's copy says "system"
RELEASE=latest              # the package's copy names its own release
SUMS_FILE=/usr/share/stagerig-sounds/SHA256SUMS

if [ "$RELEASE" = latest ]; then BASE=https://github.com/dguedry/stagerig-sounds/releases/latest/download
else BASE="https://github.com/dguedry/stagerig-sounds/releases/download/$RELEASE"; fi
URL="${STAGERIG_SOUNDS_URL:-$BASE}"
if [ "$MODE" = system ]; then DEST="${STAGERIG_SOUNDS_DEST:-/usr/share/stagerig/instruments}"
else DEST="${STAGERIG_SOUNDS_DEST:-$HOME/.local/share/sounds/sfz}"; fi
# The plugins are programs, not sounds: they have a place of their own
if [ "$MODE" = system ]; then PLUGDEST="${STAGERIG_PLUGINS_DEST:-/usr/lib/stagerig}"
else PLUGDEST="${STAGERIG_PLUGINS_DEST:-$HOME/.local/share/stagerig}"; fi
ALL="pianos electric-pianos band drums orchestra organs-and-mallets plugins"
STAMP=.stagerig-sounds.sha256

say() { printf '%s\n' "$*"; }
die() { printf 'Could not install the sounds: %s\n' "$*" >&2; exit 1; }

REMOVE=0
case "${1:-}" in
    --remove) REMOVE=1; shift ;;
    -h|--help) sed -n '2,/^set -eu$/{/^#/p}' "$0" | sed 's/^# \{0,1\}//'; exit 0 ;;
esac
PACKS="${*:-$ALL}"

if [ "$MODE" = system ] && [ "$(id -u)" != 0 ]; then
    die "the sounds go in $DEST, for everyone on this computer: run it as sudo stagerig-sounds"
fi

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
        plugins) echo StageRig-Plugins ;;
        *) die "there is no pack called '$1'. The packs are: $ALL" ;;
    esac
}
folder_of() { name_of "$1" | tr '-' ' '; }   # StageRig-Pianos -> StageRig Pianos
dest_of() { if [ "$1" = plugins ]; then echo "$PLUGDEST"; else echo "$DEST"; fi; }

for p in $PACKS; do name_of "$p" >/dev/null; done

# The plugins are built for 64-bit PCs (x86_64) only, for now
if [ "$(uname -m)" != x86_64 ] && [ "$REMOVE" = 0 ]; then
    case " $PACKS " in *" plugins "*)
        say "StageRig Plugins are for 64-bit PCs (x86_64) only for now: leaving them out."
        PACKS=$(printf '%s\n' $PACKS | grep -vx plugins | tr '\n' ' ') ;;
    esac
    [ -n "$(printf '%s' "$PACKS" | tr -d ' ')" ] || exit 0
fi

if [ "$REMOVE" = 1 ]; then
    for p in $PACKS; do
        f=$(folder_of "$p"); d=$(dest_of "$p")
        if [ -d "$d/$f" ]; then rm -rf "${d:?}/$f"; say "Removed $d/$f"; fi
    done
    rmdir "$DEST" "$PLUGDEST" 2>/dev/null || true
    exit 0
fi

mkdir -p "$DEST"
TMP=$(mktemp -d "${TMPDIR:-/var/tmp}/stagerig-sounds.XXXXXX")
trap 'rm -rf "$TMP"' EXIT INT TERM

if [ "$MODE" = system ] && [ -f "$SUMS_FILE" ]; then
    cp "$SUMS_FILE" "$TMP/SHA256SUMS"      # the package's own list: what it was made with
else
    say "Downloading the list of packs..."
    fetch "$URL/SHA256SUMS" "$TMP/SHA256SUMS" >/dev/null 2>&1 || die "could not reach $URL (are you online?)"
fi
sum_of() { awk -v z="$1" '$2 == z || $2 == "*" z { print $1 }' "$TMP/SHA256SUMS"; }

todo=""
for p in $PACKS; do
    zip="$(name_of "$p").zip"
    want=$(sum_of "$zip")
    [ -n "$want" ] || die "$zip is not in the list of packs"
    have=$(cat "$(dest_of "$p")/$(folder_of "$p")/$STAMP" 2>/dev/null || true)
    if [ "$have" = "$want" ]; then say "$(folder_of "$p"): already up to date"; else todo="$todo $p"; fi
done
[ -n "$todo" ] || { say "All the sounds are up to date."; exit 0; }

free=$(df -Pk "$DEST" | awk 'NR == 2 { print int($4 / 1024 / 1024) }')
[ "${free:-0}" -ge 8 ] || die "about 8 GB of free disk space is needed for $DEST (there is ${free:-0} GB)"

for p in $todo; do
    zip="$(name_of "$p").zip"
    folder=$(folder_of "$p"); d=$(dest_of "$p")
    mkdir -p "$d"
    say ""; say "Downloading $zip..."
    fetch "$URL/$zip" "$TMP/$zip" || die "the download of $zip stopped. Run this again to retry."
    if command -v sha256sum >/dev/null 2>&1; then
        [ "$(sha256sum "$TMP/$zip" | cut -d' ' -f1)" = "$(sum_of "$zip")" ] \
            || die "$zip did not download completely. Run this again to retry."
    fi
    rm -rf "${d:?}/$folder"
    say "Unpacking into $d/$folder..."
    unpack "$TMP/$zip" "$d"
    sum_of "$zip" > "$d/$folder/$STAMP"
    if [ "$MODE" = system ]; then chmod -R a+rX "$d/$folder"; fi
    rm -f "$TMP/$zip"
done

say ""; say "Done."
if [ -n "$(printf '%s\n' $PACKS | grep -vx plugins)" ]; then
    say "In StageRig, + Add instrument > Ready sound lists the finished sounds"
    say "by kind, and Sampled instrument (built in) lists the instruments themselves."
fi
case " $PACKS " in *" plugins "*) say "The free plugins are in StageRig's plugin list, after StageRig looks for plugins again." ;; esac
