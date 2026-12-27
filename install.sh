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
# Run it again to update: a pack already there and unchanged is kept, and one
# whose recordings have not changed gets only its changed files (a small
# download: <pack>.update, the difference from the pack's zip).
# Packs: pianos electric-pianos band drums orchestra organs-and-mallets world-and-percussion sound-effects plugins
set -eu

MODE=user                   # the package's copy says "system"
RELEASE=latest              # the package's copy names its own release
SUMS_FILE=/usr/share/stagerig-sounds/SHA256SUMS

if [ "$RELEASE" = latest ]; then BASE=https://github.com/dguedry/stagerig-sounds/releases/latest/download
else BASE="https://github.com/dguedry/stagerig-sounds/releases/download/$RELEASE"; fi
URL="${STAGERIG_SOUNDS_URL:-$BASE}"
# A pack's zip is big and seldom changes, so a release does not carry it again:
# it stays in the release that last published it whole, named here per pack.
# What a release carries itself is small: the list, the updates, this command.
zip_release() {
    case "$1" in
        StageRig-Sound-Effects.zip) echo v1.39 ;;
        *) echo v1.21 ;;
    esac
}
zip_url() {     # where a pack's zip is: with STAGERIG_SOUNDS_URL, there, beside the rest
    if [ -n "${STAGERIG_SOUNDS_URL:-}" ]; then echo "$URL/$1"
    else echo "https://github.com/dguedry/stagerig-sounds/releases/download/$(zip_release "$1")/$1"; fi
}
if [ "$MODE" = system ]; then DEST="${STAGERIG_SOUNDS_DEST:-/usr/share/stagerig/instruments}"
else DEST="${STAGERIG_SOUNDS_DEST:-$HOME/.local/share/sounds/sfz}"; fi
# The plugins are programs, not sounds: they have a place of their own
if [ "$MODE" = system ]; then PLUGDEST="${STAGERIG_PLUGINS_DEST:-/usr/lib/stagerig}"
else PLUGDEST="${STAGERIG_PLUGINS_DEST:-$HOME/.local/share/stagerig}"; fi
ALL="pianos electric-pianos band drums orchestra organs-and-mallets world-and-percussion sound-effects plugins"
STAMP=.stagerig-sounds.sha256
USTAMP=.stagerig-update.sha256      # which update is unpacked over the pack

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
        world-and-percussion) echo StageRig-World-and-Percussion ;;
        sound-effects) echo StageRig-Sound-Effects ;;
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

# Some plugins read their sound banks only from a fixed folder, not from beside
# the plugin: OB-Xf from ~/.local/share/Surge Synth Team/OB-Xf (or
# /usr/share/...), Odin 2 from ~/.local/share/odin2/Soundbanks. The pack carries
# them in "Plugin data"; a link puts each where its plugin looks, unless that
# place is taken already (a plugin installed some other way keeps its own).
# StageRig makes the per-user ones for a system install. (Also in plugins.json.)
data_links() { # what: each line "folder in the pack|where the plugin looks"
    PD="$PLUGDEST/StageRig Plugins/Plugin data"
    if [ "$MODE" = system ]; then
        echo "$PD/Surge Synth Team/OB-Xf|/usr/share/Surge Synth Team/OB-Xf"
    else
        echo "$PD/Surge Synth Team/OB-Xf|${XDG_DATA_HOME:-$HOME/.local/share}/Surge Synth Team/OB-Xf"
        echo "$PD/odin2/Factory Presets|$HOME/.local/share/odin2/Soundbanks/Factory Presets"
    fi
}
link_data() {
    data_links | while IFS='|' read -r from to; do
        [ -d "$from" ] || continue
        if [ -L "$to" ]; then
            case "$(readlink "$to")" in "$PLUGDEST/StageRig Plugins/"*) rm -f "$to" ;; *) continue ;; esac
        elif [ -e "$to" ]; then continue; fi
        mkdir -p "$(dirname "$to")" && ln -s "$from" "$to" && say "Linked $to"
    done
}
unlink_data() {
    data_links | while IFS='|' read -r from to; do
        if [ -L "$to" ] && [ "$(readlink "$to")" = "$from" ]; then rm -f "$to"; say "Removed the link $to"; fi
    done
}

if [ "$REMOVE" = 1 ]; then
    case " $PACKS " in *" plugins "*) unlink_data ;; esac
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

# todo: packs to download whole; utodo: packs that need only their update
todo=""; utodo=""
for p in $PACKS; do
    zip="$(name_of "$p").zip"
    want=$(sum_of "$zip")
    [ -n "$want" ] || die "$zip is not in the list of packs"
    uwant=$(sum_of "$(name_of "$p").update")
    have=$(cat "$(dest_of "$p")/$(folder_of "$p")/$STAMP" 2>/dev/null || true)
    uhave=$(cat "$(dest_of "$p")/$(folder_of "$p")/$USTAMP" 2>/dev/null || true)
    if [ "$have" != "$want" ]; then
        todo="$todo $p"
        if [ -n "$uwant" ]; then utodo="$utodo $p"; fi
    elif [ -n "$uwant" ] && [ "$uhave" != "$uwant" ]; then utodo="$utodo $p"
    else say "$(folder_of "$p"): already up to date"; fi
done
case " $PACKS " in *" plugins "*) [ -d "$PLUGDEST/StageRig Plugins" ] && link_data ;; esac
[ -n "$todo$utodo" ] || { say "All the sounds are up to date."; exit 0; }

if [ -n "$todo" ]; then
    free=$(df -Pk "$DEST" | awk 'NR == 2 { print int($4 / 1024 / 1024) }')
    [ "${free:-0}" -ge 8 ] || die "about 8 GB of free disk space is needed for $DEST (there is ${free:-0} GB)"
fi

for p in $todo; do
    zip="$(name_of "$p").zip"
    folder=$(folder_of "$p"); d=$(dest_of "$p")
    mkdir -p "$d"
    # Installed for everyone already (the package), and this is for yourself: the
    # same pack is on the disk, so it is copied from there, not downloaded again
    # (StageRig's own update runs this for yourself, and found no pack at home:
    # a small update became the whole download).
    if [ "$MODE" = user ]; then
        if [ "$p" = plugins ]; then sys="${STAGERIG_SYSTEM_PLUGINS:-/usr/lib/stagerig}/$folder"
        else sys="${STAGERIG_SYSTEM_SOUNDS:-/usr/share/stagerig/instruments}/$folder"; fi
        if [ -d "$sys" ] && [ "$(cat "$sys/$STAMP" 2>/dev/null || true)" = "$(sum_of "$zip")" ]; then
            say ""; say "Copying $folder from $sys (already on this computer)..."
            rm -rf "${d:?}/$folder"
            if cp -a "$sys" "$d/$folder" 2>/dev/null; then continue; fi
            rm -rf "${d:?}/$folder"       # could not be copied: downloaded after all
        fi
    fi
    say ""; say "Downloading $zip..."
    fetch "$(zip_url "$zip")" "$TMP/$zip" || die "the download of $zip stopped. Run this again to retry."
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

# The changed files of each pack, over it: small, whatever the pack's size
for p in $utodo; do
    upd="$(name_of "$p").update"
    folder=$(folder_of "$p"); d=$(dest_of "$p")
    say ""; say "Downloading what changed in $folder..."
    fetch "$URL/$upd" "$TMP/$upd" || die "the download of $upd stopped. Run this again to retry."
    if command -v sha256sum >/dev/null 2>&1; then
        [ "$(sha256sum "$TMP/$upd" | cut -d' ' -f1)" = "$(sum_of "$upd")" ] \
            || die "$upd did not download completely. Run this again to retry."
    fi
    unpack "$TMP/$upd" "$d"
    # files the pack no longer has, one path a line, each inside the pack's folder
    if [ -f "$d/$folder/.stagerig-removed" ]; then
        while IFS= read -r gone; do
            case "$gone" in ''|/*|*..*) continue ;; esac
            rm -rf "${d:?}/$folder/$gone"
        done < "$d/$folder/.stagerig-removed"
        rm -f "$d/$folder/.stagerig-removed"
    fi
    sum_of "$upd" > "$d/$folder/$USTAMP"
    if [ "$MODE" = system ]; then chmod -R a+rX "$d/$folder"; fi
    rm -f "$TMP/$upd"
done

case " $todo $utodo " in *" plugins "*) link_data ;; esac

say ""; say "Done."
if [ -n "$(printf '%s\n' $PACKS | grep -vx plugins)" ]; then
    say "In StageRig, + Add instrument > Ready sound lists the finished sounds"
    say "by kind, and Sampled instrument (built in) lists the instruments themselves."
fi
case " $PACKS " in *" plugins "*) say "The free plugins are in StageRig's plugin list, after StageRig looks for plugins again." ;; esac
