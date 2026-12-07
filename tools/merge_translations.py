#!/usr/bin/env python3
"""Merge validated chunk translations into a single c3mm translation file.

Reads work/chunk_*.json (English source) plus work/trans_*.json (translator
output), validates them, and writes translations/c3mm_hu.json containing
{index, field, text} for every item whose Hungarian differs from English.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from validate_translations import check_item  # noqa: E402


def main():
    root = Path(__file__).resolve().parent.parent
    work = root / 'work'
    out = root / 'translations' / 'c3mm_hu.json'
    out.parent.mkdir(parents=True, exist_ok=True)

    merged = {}
    # Start from the translations already present in the built pack so the
    # merge only adds/overrides, never drops existing work.
    if out.exists():
        for x in json.loads(out.read_text(encoding='utf-8')):
            merged[(x['index'], x['field'])] = x['text']
    issues = 0
    for cp in sorted(work.glob('chunk_*.json')):
        num = cp.stem.split('_')[1]
        tp = work / f'trans_{num}.json'
        if not tp.exists():
            print(f"skip {cp.name}: no {tp.name}")
            issues += 1
            continue
        src = json.loads(cp.read_text(encoding='utf-8'))
        dst = json.loads(tp.read_text(encoding='utf-8'))
        dmap = {(x.get('index'), x.get('field')): x for x in dst}
        for s in src:
            d = dmap.get((s['index'], s['field']))
            if d is None:
                print(f"missing {s['index']}/{s['field']} in {tp.name}")
                issues += 1
                continue
            errs = check_item(s, d)
            if errs:
                print(f"{tp.name} {s['index']}/{s['field']}: {'; '.join(errs)}")
                issues += len(errs)
                continue
            hu = d['hu']
            if hu.rstrip() != s['en'].rstrip():
                merged[(s['index'], s['field'])] = hu

    # Manual overrides applied last (short titles etc.).
    manual = root / 'translations' / 'manual_mm.json'
    if manual.exists():
        for x in json.loads(manual.read_text(encoding='utf-8')):
            merged[(x['index'], x['field'])] = x['text']

    data = [{'index': i, 'field': f, 'text': t}
            for (i, f), t in sorted(merged.items())]
    out.write_text(json.dumps(data, ensure_ascii=False, indent=1) + '\n',
                   encoding='utf-8')
    print(f"\nwrote {out} with {len(data)} translated fields ({issues} issue(s))")
    return 1 if issues else 0


if __name__ == '__main__':
    sys.exit(main())
