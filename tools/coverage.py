#!/usr/bin/env python3
"""Report translation coverage of a built pack against the English baseline."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import c3text_tool as t  # noqa: E402


def c3eng_report(base, current):
    bm, cm = t.c3eng_map(base), t.c3eng_map(current)
    total = len(bm)
    translated = sum(1 for k in bm
                     if t.rs(cm.get(k, b'')) != t.rs(bm[k])
                     and t.rs(cm.get(k, b'')).strip())
    return total, translated


def mm_report(base, current):
    bm, cm = t.mm_map(base), t.mm_map(current)
    keys = [k for k in bm if bm[k].strip()]
    translated = sum(1 for k in keys
                     if t.rs(cm.get(k, b'')) != t.rs(bm[k])
                     and t.rs(cm.get(k, b'')).strip())
    return len(keys), translated


def main():
    game = sys.argv[1] if len(sys.argv) > 1 else '/home/sysop/Games/gog/caesar-iii'
    root = Path(__file__).resolve().parent.parent
    pack = Path(sys.argv[2]) if len(sys.argv) > 2 else root / 'dist'
    for kind, base_name, cur_name, fn in (
            ('c3.eng', 'c3.eng', pack / 'c3.eng', c3eng_report),
            ('C3_mm.eng', 'C3_mm.eng', pack / 'C3_mm.eng', mm_report)):
        total, tr = fn(Path(game) / base_name, cur_name)
        pct = 100 * tr / total if total else 0
        print(f"{kind}: {tr}/{total} translated ({pct:.1f}%), "
              f"{total - tr} left in English")


if __name__ == '__main__':
    main()
