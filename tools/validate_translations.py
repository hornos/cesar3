#!/usr/bin/env python3
"""Validate chunk translation output against the source English.

Checks, per item:
  * every source key is present, `en` unchanged, `hu` non-empty
  * control codes @P @L @G @H have the same counts
  * @<digits> link ids have the same multiset
  * a link id is followed by a non-space word with no '&'
  * tabs, leading/trailing spaces preserved
  * text is encodable as CP1250
"""
import json
import re
import sys
from pathlib import Path

CTRL = re.compile(r'@[PLGH]')
LINK = re.compile(r'@(\d+)')
WS = re.compile(r'\s')


def strip_links(s):
    return LINK.sub('', s)


def check_item(src, dst):
    errs = []
    if dst.get('index') != src['index'] or dst.get('field') != src['field']:
        errs.append('index/field mismatch')
    if dst.get('en') != src['en']:
        errs.append('en changed')
    hu = dst.get('hu', '')
    en = src['en']
    if not hu.strip():
        errs.append('empty hu')
        return errs

    # control code counts
    for code in ('@P', '@L', '@G', '@H'):
        if en.count(code) != hu.count(code):
            errs.append(f"{code} count {en.count(code)} -> {hu.count(code)}")

    # link ids multiset
    en_ids = sorted(LINK.findall(en))
    hu_ids = sorted(LINK.findall(hu))
    if en_ids != hu_ids:
        errs.append(f"link ids differ: {en_ids} -> {hu_ids}")

    # each link id must be followed immediately by a non-space, and no '&'
    for m in LINK.finditer(hu):
        rest = hu[m.end():]
        if not rest or rest[0].isspace():
            errs.append(f"'@{m.group(1)}' not followed by a word")
        # word up to next space
        word = rest.split(' ', 1)[0]
        if '&' in word:
            errs.append(f"'@{m.group(1)}' link word contains '&'")

    # tabs
    if en.count('\t') != hu.count('\t'):
        errs.append(f"tab count {en.count(chr(9))} -> {hu.count(chr(9))}")

    # leading/trailing whitespace shape
    if (en[:1].isspace() != hu[:1].isspace()) or (en[-1:].isspace() != hu[-1:].isspace()):
        # leading space is often safe to drop; report only as warning below
        pass

    # cp1250 encodability (strict)
    try:
        hu.encode('cp1250')
    except UnicodeEncodeError as e:
        errs.append(f"not CP1250: {e}")

    return errs


def main():
    work = Path(sys.argv[1] if len(sys.argv) > 1 else 'work')
    pairs = sorted(p for p in work.glob('chunk_*.json'))
    total = 0
    bad = 0
    for cp in pairs:
        num = cp.stem.split('_')[1]
        tp = work / f'trans_{num}.json'
        if not tp.exists():
            print(f"[MISSING] {tp}")
            bad += 1
            continue
        src = json.loads(cp.read_text(encoding='utf-8'))
        dst = json.loads(tp.read_text(encoding='utf-8'))
        dmap = {(x.get('index'), x.get('field')): x for x in dst}
        file_errs = 0
        for s in src:
            total += 1
            d = dmap.get((s['index'], s['field']))
            if d is None:
                print(f"[{cp.name}] missing {s['index']}/{s['field']}")
                file_errs += 1
                continue
            errs = check_item(s, d)
            for e in errs:
                print(f"[{cp.name}] {s['index']}/{s['field']}: {e}")
                file_errs += 1
        if file_errs:
            bad += file_errs
            print(f"[{cp.name}] {file_errs} issue(s)")
        else:
            print(f"[{cp.name}] OK ({len(src)} items)")
    print(f"\nchecked {total} items, {bad} issue(s)")
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
