#!/usr/bin/env bash
# Install the built Hungarian pack into a Caesar III / Augustus install.
#
# Usage: ./scripts/install.sh /path/to/caesar-iii
set -euo pipefail

GAME="${1:-}"
if [[ -z "$GAME" || ! -d "$GAME" ]]; then
    echo "usage: $0 /path/to/caesar-iii" >&2
    exit 1
fi

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
DIST="$ROOT/dist"

if [[ ! -f "$DIST/c3.eng" ]]; then
    echo "dist/ not built yet; running build first"
    "$ROOT/scripts/build.sh" "$GAME"
fi

DEST="$GAME/Language/Hungarian"
mkdir -p "$DEST"
cp "$DIST/c3.eng" "$DIST/C3_mm.eng" "$DIST/c3.sg2" "$DIST/c3.555" "$DEST/"

INI="$GAME/augustus.ini"
if [[ -f "$INI" && ! -f "$INI.bak-prehungarian" ]]; then
    cp "$INI" "$INI.bak-prehungarian"
fi

# set or replace ui_language_dir
if [[ -f "$INI" ]] && grep -q '^ui_language_dir' "$INI"; then
    sed -i 's|^ui_language_dir.*|ui_language_dir=Language/Hungarian|' "$INI"
elif [[ -f "$INI" ]]; then
    printf 'ui_language_dir=Language/Hungarian\n' >> "$INI"
else
    printf 'ui_language_dir=Language/Hungarian\n' > "$INI"
fi

echo "installed into $DEST"
echo "ui_language_dir=Language/Hungarian set in $INI"
