#!/usr/bin/env bash
# Install (or uninstall) the Caesar III Hungarian language pack for Augustus.
#
# Usage:
#   ./scripts/install.sh [/path/to/caesar-iii]
#   ./scripts/install.sh --uninstall [/path/to/caesar-iii]
set -euo pipefail

UNINSTALL=0
GAME=""

while [[ $# -gt 0 ]]; do
    case "$1" in
        --uninstall|--revert|-u)
            UNINSTALL=1
            shift
            ;;
        -h|--help)
            sed -n '2,7p' "$0"
            exit 0
            ;;
        *)
            GAME="$1"
            shift
            ;;
    esac
done

detect_game_dir() {
    local candidates=(
        "$PWD"
        "$HOME/Games/gog/caesar-iii"
        "$HOME/Games/caesar-iii"
        "$HOME/GOG Games/Caesar 3"
        "$HOME/.local/share/Steam/steamapps/common/Caesar 3"
    )
    for d in "${candidates[@]}"; do
        if [[ -d "$d" && ( -f "$d/c3.eng" || -f "$d/C3.eng" ) ]]; then
            echo "$d"
            return 0
        fi
    done
    return 1
}

if [[ -z "$GAME" ]]; then
    if ! GAME="$(detect_game_dir)"; then
        echo "error: could not auto-detect Caesar III directory; pass it explicitly:" >&2
        echo "  $0 /path/to/caesar-iii" >&2
        exit 1
    fi
    echo "auto-detected Caesar III at: $GAME"
fi

if [[ ! -d "$GAME" ]]; then
    echo "error: directory not found: $GAME" >&2
    exit 1
fi

INI="$GAME/augustus.ini"
DEST="$GAME/Language/Hungarian"

if [[ "$UNINSTALL" -eq 1 ]]; then
    # Restore root atlas backups (for stock AppImage / non-localized atlas loading)
    for f in c3.sg2 c3.555; do
        if [[ -f "$GAME/$f.bak-prehungarian-atlas" ]]; then
            mv "$GAME/$f.bak-prehungarian-atlas" "$GAME/$f"
            echo "restored $GAME/$f from backup"
        else
            # If no backup exists, leave the file in place (user may have their own copy)
            :
        fi
    done
    if [[ -f "$INI.bak-prehungarian" ]]; then
        mv "$INI.bak-prehungarian" "$INI"
        echo "restored $INI from backup"
    elif [[ -f "$INI" ]]; then
        sed -i '/^ui_language_dir=Language\/Hungarian$/d' "$INI"
        echo "removed ui_language_dir from $INI"
    fi
    if [[ -d "$DEST" ]]; then
        rm -rf "$DEST"
        echo "removed $DEST"
    fi
    echo "Hungarian language pack uninstalled."
    exit 0
fi

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
DIST="$ROOT/dist"

if [[ ! -f "$DIST/c3.eng" || ! -f "$DIST/C3_mm.eng" ]]; then
    echo "dist/ not built yet; running build first..."
    "$ROOT/scripts/build.sh" "$GAME"
fi

mkdir -p "$DEST"
rm -f "$DEST/c3_mm.eng"
cp "$DIST/c3.eng" "$DIST/C3_mm.eng" "$DIST/c3.sg2" "$DIST/c3.555" "$DEST/"
[[ -f "$DIST/OLVASDEL.txt" ]] && cp "$DIST/OLVASDEL.txt" "$DEST/"

if [[ -f "$INI" && ! -f "$INI.bak-prehungarian" ]]; then
    cp "$INI" "$INI.bak-prehungarian"
    echo "backed up $INI -> $INI.bak-prehungarian"
fi

# For stock AppImage (which loads root c3.sg2/c3.555 by lowercase name), install patched atlas
# into the game root. This fixes ő/ű glyphs on stock builds even without language atlas localization.
for f in c3.sg2 c3.555; do
    if [[ -f "$GAME/$f" && ! -f "$GAME/$f.bak-prehungarian-atlas" ]]; then
        cp "$GAME/$f" "$GAME/$f.bak-prehungarian-atlas"
        echo "backed up root $GAME/$f -> $GAME/$f.bak-prehungarian-atlas"
    fi
    if [[ -f "$DIST/$f" ]]; then
        cp "$DIST/$f" "$GAME/$f"
        echo "installed patched $f -> $GAME/$f"
    fi
done
# Also patch climate variants when present (same atlas used for Hungarian text in font group)
for f in c3_north.sg2 c3_north.555 C3_North.sg2 C3_North.555 c3_south.sg2 c3_south.555 C3_south.sg2 C3_south.555; do
    if [[ -f "$GAME/$f" ]]; then
        if [[ -f "$DIST/c3.sg2" && "$f" == *.sg2 ]]; then
            cp "$DIST/c3.sg2" "$GAME/$f"
        fi
        if [[ -f "$DIST/c3.555" && "$f" == *.555 ]]; then
            cp "$DIST/c3.555" "$GAME/$f"
        fi
        echo "patched climate atlas $f"
    fi
done

if [[ -f "$INI" ]] && grep -q '^ui_language_dir' "$INI"; then
    sed -i 's|^ui_language_dir.*|ui_language_dir=Language/Hungarian|' "$INI"
elif [[ -f "$INI" ]]; then
    printf 'ui_language_dir=Language/Hungarian\n' >> "$INI"
else
    printf 'ui_language_dir=Language/Hungarian\n' > "$INI"
fi

echo
echo "Installed Hungarian language pack into: $DEST"
ls -lh "$DEST"
echo
echo "Patched root atlases installed: $GAME/c3.sg2, $GAME/c3.555 (backed up as *.bak-prehungarian-atlas)"
echo "Config ($INI):"
grep '^ui_language_dir' "$INI"
echo
echo "To launch on Linux (if PipeWire/JACK symbol clash occurs):"
echo "  cd \"$GAME\" && LD_PRELOAD=/usr/lib/libpipewire-0.3.so.0 ./augustus-linux.AppImage"
echo "To uninstall:"
echo "  \"$ROOT/scripts/install.sh\" --uninstall \"$GAME\""
