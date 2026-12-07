#!/usr/bin/env python3
"""Export translation deltas from a built pack against the English baseline.

Produces the JSON input consumed by `c3text_tool.py build-c3eng/build-mm`.
Only strings that differ from the English original are stored, so the repo
contains the fan/Hungarian text and nothing of the original English corpus.

Usage:
  export_deltas.py c3eng --base C3.eng --current c3.eng --out translations/c3eng_hu.json
  export_deltas.py mm    --base C3_mm.eng --current c3_mm.eng --out translations/c3mm_hu.json
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import c3text_tool as t  # noqa: E402


def export_c3eng(base, current):
    bm, cm = t.c3eng_map(base), t.c3eng_map(current)
    out = []
    for key in sorted(set(bm) | set(cm)):
        base_s = t.rs(bm.get(key, b''))
        cur_s = t.rs(cm.get(key, b''))
        if cur_s != base_s and cur_s.strip():
            out.append({'group': key[0], 'index': key[1],
                        'text': cur_s.decode('cp1250', 'replace')})
    return out


def export_mm(base, current):
    bm, cm = t.mm_map(base), t.mm_map(current)
    out = []
    for (idx, field) in sorted(bm):
        base_s = t.rs(bm[(idx, field)])
        cur_s = t.rs(cm.get((idx, field), b''))
        if cur_s != base_s and cur_s.strip():
            out.append({'index': idx, 'field': field,
                        'text': cur_s.decode('cp1250', 'replace')})
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('kind', choices=['c3eng', 'mm'])
    ap.add_argument('--base', required=True)
    ap.add_argument('--current', required=True)
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    data = export_c3eng(a.base, a.current) if a.kind == 'c3eng' \
        else export_mm(a.base, a.current)
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(data, ensure_ascii=False, indent=1) + '\n',
                           encoding='utf-8')
    print(f"{a.kind}: wrote {len(data)} translated fields -> {a.out}")


if __name__ == '__main__':
    main()
