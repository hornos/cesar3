#!/usr/bin/env bash
# Rebuild the Hungarian language pack from the user's own game files.
#
# Usage: ./scripts/build.sh /path/to/caesar-iii
set -euo pipefail

GAME="${1:-}"
if [[ -z "$GAME" || ! -d "$GAME" ]]; then
    echo "usage: $0 /path/to/caesar-iii" >&2
    exit 1
fi

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
TOOL="$ROOT/tools/c3text_tool.py"
OUT="$ROOT/dist"
mkdir -p "$OUT"

if [[ ! -f "$GAME/c3.eng" || ! -f "$GAME/C3_mm.eng" ]]; then
    echo "error: c3.eng / C3_mm.eng not found in $GAME" >&2
    exit 1
fi

echo "[1/3] building c3.eng"
python3 "$TOOL" build-c3eng \
    --src "$GAME/c3.eng" \
    --translations "$ROOT/translations/c3eng_hu.json" \
    --out "$OUT/c3.eng"

echo "[2/3] building C3_mm.eng"
python3 "$TOOL" build-mm \
    --src "$GAME/C3_mm.eng" \
    --translations "$ROOT/translations/c3mm_hu.json" \
    --out "$OUT/C3_mm.eng"

echo "[3/3] copying font atlas and readme"
cp "$ROOT/assets/c3.sg2" "$OUT/c3.sg2"
cp "$ROOT/assets/c3.555" "$OUT/c3.555"
cp "$ROOT/OLVASDEL.txt" "$OUT/OLVASDEL.txt"

echo
echo "done -> $OUT"
ls -l "$OUT"
