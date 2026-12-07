#!/usr/bin/env python3
"""Extract / build / check Caesar III language files.

Supports:
  * c3.eng     - "C3 textfile." format (UI strings)
  * C3_mm.eng  - "C3 MMfile." format (help / messages / briefings)

The rebuilt files stay byte-compatible with the original engine and with
Augustus, so they can be dropped into a language pack directory.

Only the standard library is used.
"""
import argparse
import json
import struct
from pathlib import Path

# ---------------------------------------------------------------------------
# c3.eng
# ---------------------------------------------------------------------------
C3ENG_MAGIC = b'C3 textfile.'
C3ENG_HEADER = 28
C3ENG_ENTRIES = 1000
C3ENG_ENTRY_SIZE = 8
C3ENG_DATA_START = C3ENG_HEADER + C3ENG_ENTRIES * C3ENG_ENTRY_SIZE  # 8028
C3ENG_MIN_SIZE = 28028
C3ENG_MAX_DATA = 200000
C3ENG_MAX_SIZE = C3ENG_DATA_START + C3ENG_MAX_DATA


def read_c3eng(path):
    d = Path(path).read_bytes()
    if d[:len(C3ENG_MAGIC)] != C3ENG_MAGIC:
        raise ValueError(f"{path}: bad magic")
    if not (C3ENG_MIN_SIZE <= len(d) <= C3ENG_MAX_SIZE):
        raise ValueError(f"{path}: size {len(d)} out of range "
                         f"[{C3ENG_MIN_SIZE},{C3ENG_MAX_SIZE}]")
    data = d[C3ENG_DATA_START:]
    entries = [struct.unpack_from('<ii', d, C3ENG_HEADER + i * C3ENG_ENTRY_SIZE)
               for i in range(C3ENG_ENTRIES)]
    groups = []
    for i, (off, in_use) in enumerate(entries):
        if not in_use:
            continue
        end = len(data)
        for j in range(i + 1, C3ENG_ENTRIES):
            if entries[j][1]:
                end = entries[j][0]
                break
        raw = data[off:end]
        parts = raw.split(b'\x00')
        if parts and parts[-1] == b'' and raw.endswith(b'\x00'):
            parts = parts[:-1]
        groups.append({'index': i, 'offset': off, 'in_use': in_use,
                       'bytes': raw, 'strings': parts})
    return {'path': str(path), 'raw': d, 'data': data,
            'entries': entries, 'groups': groups}


def c3eng_map(path):
    e = read_c3eng(path)
    out = {}
    for g in e['groups']:
        for idx, sb in enumerate(g['strings']):
            out[(g['index'], idx)] = sb
    return out


def build_c3eng(src_path, translations, out_path):
    """Rebuild c3.eng replacing strings via {(group, index): bytes} mapping.

    The group/entry structure is preserved exactly; only the text blob is
    re-emitted and entry offsets recomputed.
    """
    e = read_c3eng(src_path)
    # Allow the translation map to extend a group beyond the source string
    # count (fan packs sometimes add extra slots). Compute the needed length
    # per group first.
    max_idx = {g['index']: len(g['strings']) for g in e['groups']}
    for (gidx, idx) in translations:
        if gidx in max_idx:
            max_idx[gidx] = max(max_idx[gidx], idx + 1)
    groups = []
    for g in e['groups']:
        gidx = g['index']
        n = max_idx[gidx]
        strings = []
        for idx in range(n):
            src = g['strings'][idx] if idx < len(g['strings']) else b''
            strings.append(translations.get((gidx, idx), src))
        groups.append(strings)

    # Build new text blob. Empty in-use groups (original raw == b'') get
    # zero-length representation (offset points at the next byte) instead of
    # a stray NUL, which keeps a no-op rebuild byte-identical to the source.
    blob = bytearray()
    offsets = {}
    for gi, strings in enumerate(groups):
        gidx = e['groups'][gi]['index']
        offsets[gidx] = len(blob)
        if e['groups'][gi]['bytes'] == b'' and not any(
                (gidx, i) in translations for i in range(len(strings))):
            continue
        for s in strings:
            blob += s + b'\x00'
    if len(blob) > C3ENG_MAX_DATA:
        raise ValueError(f"text blob too large: {len(blob)} > {C3ENG_MAX_DATA}")

    header = bytearray(e['raw'][:C3ENG_DATA_START])
    # offset 20 holds the number of non-empty strings; keep it accurate.
    nonempty = sum(1 for strings in groups for s in strings if s != b'')
    struct.pack_into('<i', header, 20, nonempty)
    for i in range(C3ENG_ENTRIES):
        off, in_use = struct.unpack_from('<ii', header, C3ENG_HEADER + i * C3ENG_ENTRY_SIZE)
        if in_use and i in offsets:
            struct.pack_into('<i', header, C3ENG_HEADER + i * C3ENG_ENTRY_SIZE, offsets[i])
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    Path(out_path).write_bytes(bytes(header) + bytes(blob))
    return len(blob)


# ---------------------------------------------------------------------------
# C3_mm.eng
# ---------------------------------------------------------------------------
MM_MAGIC = b'C3 MMfile.'
MM_HEADER = 24
MM_ENTRIES = 400
MM_ENTRY_SIZE = 80
MM_DATA_START = MM_HEADER + MM_ENTRIES * MM_ENTRY_SIZE  # 32024
MM_MIN_SIZE = 32024
MM_MAX_DATA = 460000
MM_MAX_SIZE = MM_DATA_START + MM_MAX_DATA

MM_FIELDS = {'video': 60, 'title': 68, 'sub': 72, 'content': 76}


def read_mm(path):
    d = Path(path).read_bytes()
    if d[:len(MM_MAGIC)] != MM_MAGIC:
        raise ValueError(f"{path}: bad magic")
    if not (MM_MIN_SIZE <= len(d) <= MM_MAX_SIZE):
        raise ValueError(f"{path}: size {len(d)} out of range "
                         f"[{MM_MIN_SIZE},{MM_MAX_SIZE}]")
    body = d[MM_DATA_START:]
    msgs = []
    for i in range(MM_ENTRIES):
        e = d[MM_HEADER + i * MM_ENTRY_SIZE: MM_HEADER + (i + 1) * MM_ENTRY_SIZE]

        def i16(o):
            return struct.unpack_from('<h', e, o)[0]

        def i32(o):
            return struct.unpack_from('<i', e, o)[0]

        m = {'type': i16(0), 'msgtype': i16(2)}
        for name, off in MM_FIELDS.items():
            m[name + '_off'] = i32(off)

        def txt(off):
            if off <= 0 or off >= len(body):
                return b''
            end = body.find(b'\x00', off)
            return body[off:end] if end != -1 else body[off:]

        for name in MM_FIELDS:
            m[name] = txt(m[name + '_off'])
        msgs.append(m)
    return {'path': str(path), 'raw': d, 'body': body, 'msgs': msgs}


def mm_map(path):
    m = read_mm(path)
    out = {}
    for i, msg in enumerate(m['msgs']):
        for name in MM_FIELDS:
            out[(i, name)] = msg[name]
    return out


def build_mm(src_path, translations, out_path):
    """Rebuild C3_mm.eng replacing {(index, field): bytes}.

    All non-text layout bytes are preserved. Only the 4 text offsets in each
    80-byte entry are rewritten, and a fresh NUL-separated text blob is built.
    """
    m = read_mm(src_path)
    # Offset 0 means "no text" to the engine, so the blob must start with a
    # non-zero prefix. The original files use 16 zero bytes before the first
    # string; preserve whatever prefix precedes the first real offset.
    used = [msg[f + '_off'] for msg in m['msgs'] for f in MM_FIELDS
            if msg[f + '_off'] > 0]
    prefix_len = min(used) if used else 16
    # Deduplicate: identical byte sequences can share one offset.
    blob = bytearray(m['body'][:prefix_len])
    seen = {}

    new_offsets = {}  # (index, field) -> offset

    def intern(s):
        if not s:
            return 0
        if s in seen:
            return seen[s]
        off = len(blob)
        blob.extend(s)
        blob.append(0)
        seen[s] = off
        return off

    for i, msg in enumerate(m['msgs']):
        for name in MM_FIELDS:
            key = (i, name)
            val = translations.get(key, msg[name])
            new_offsets[key] = intern(val)

    if len(blob) > MM_MAX_DATA:
        raise ValueError(f"message blob too large: {len(blob)} > {MM_MAX_DATA}")

    header = bytearray(m['raw'][:MM_DATA_START])
    for i in range(MM_ENTRIES):
        base = MM_HEADER + i * MM_ENTRY_SIZE
        for name, off_in_entry in MM_FIELDS.items():
            struct.pack_into('<i', header, base + off_in_entry, new_offsets[(i, name)])
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    Path(out_path).write_bytes(bytes(header) + bytes(blob))
    return len(blob)


# ---------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------
def dec(b):
    return b.decode('cp1250', errors='replace')


def enc(s):
    return s.encode('cp1250', errors='replace')


def rs(b):
    return b.rstrip(b' ')


# ---------------------------------------------------------------------------
# commands
# ---------------------------------------------------------------------------
def cmd_extract_c3eng(a):
    e = read_c3eng(a.input)
    out = []
    for g in e['groups']:
        for idx, sb in enumerate(g['strings']):
            out.append({'group': g['index'], 'index': idx,
                        'bytes_cp1250_hex': sb.hex(), 'text': dec(sb)})
    Path(a.output).write_text(json.dumps(out, ensure_ascii=False, indent=2) + '\n',
                              encoding='utf-8')
    print(f"extracted {len(out)} strings -> {a.output}")


def cmd_extract_mm(a):
    m = read_mm(a.input)
    out = [{'index': i,
            'title': dec(msg['title']), 'subtitle': dec(msg['sub']),
            'content': dec(msg['content']), 'video': dec(msg['video'])}
           for i, msg in enumerate(m['msgs'])]
    Path(a.output).write_text(json.dumps(out, ensure_ascii=False, indent=2) + '\n',
                              encoding='utf-8')
    print(f"extracted {len(out)} messages -> {a.output}")


def cmd_check_c3eng(a):
    bm, cm = c3eng_map(a.base), c3eng_map(a.current)
    missing = [k for k in sorted(bm) if k not in cm]
    still, changed = [], []
    for k in sorted(bm):
        if k not in cm:
            continue
        if rs(bm[k]) == rs(cm[k]):
            still.append((k, dec(cm[k])))
        else:
            changed.append((k, dec(bm[k]), dec(cm[k])))
    print(f"baseline strings: {len(bm)}")
    print(f"missing:          {len(missing)}")
    print(f"unchanged:        {len(still)}")
    print(f"changed:          {len(changed)}")
    if a.out:
        Path(a.out).write_text(json.dumps(
            {'missing': missing,
             'unchanged': [{'group': g, 'index': i, 'text': t} for (g, i), t in still]},
            ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        print("wrote", a.out)


def cmd_check_mm(a):
    bm, cm = mm_map(a.base), mm_map(a.current)
    still = []
    total = translated = 0
    for k in sorted(bm):
        if not bm[k].strip():
            continue
        total += 1
        if rs(bm[k]) == rs(cm.get(k, b'')):
            still.append({'index': k[0], 'field': k[1], 'en': dec(bm[k])})
        else:
            translated += 1
    print(f"non-empty fields: {total}  translated: {translated}  unchanged: {len(still)}")
    if a.out:
        Path(a.out).write_text(json.dumps({'unchanged': still}, ensure_ascii=False,
                                          indent=2) + '\n', encoding='utf-8')
        print("wrote", a.out)


def cmd_build_c3eng(a):
    tr = {(x['group'], x['index']): enc(x['text'])
          for x in json.loads(Path(a.translations).read_text(encoding='utf-8'))}
    n = build_c3eng(a.src, tr, a.out)
    print(f"built {a.out}  (text blob {n} bytes, limit {C3ENG_MAX_DATA})")


def cmd_build_mm(a):
    tr = {}
    for x in json.loads(Path(a.translations).read_text(encoding='utf-8')):
        if 'field' in x and 'text' in x:
            tr[(x['index'], x['field'])] = enc(x['text'])
            continue
        for name in MM_FIELDS:
            if name in x:
                tr[(x['index'], name)] = enc(x[name])
    n = build_mm(a.src, tr, a.out)
    print(f"built {a.out}  (text blob {n} bytes, limit {MM_MAX_DATA})")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest='cmd', required=True)

    p = sub.add_parser('extract-c3eng'); p.add_argument('input'); p.add_argument('output')
    p.set_defaults(func=cmd_extract_c3eng)

    p = sub.add_parser('extract-mm'); p.add_argument('input'); p.add_argument('output')
    p.set_defaults(func=cmd_extract_mm)

    p = sub.add_parser('check-c3eng')
    p.add_argument('--base', default='/home/sysop/Games/gog/caesar-iii/c3.eng')
    p.add_argument('--current', required=True); p.add_argument('--out')
    p.set_defaults(func=cmd_check_c3eng)

    p = sub.add_parser('check-mm')
    p.add_argument('--base', default='/home/sysop/Games/gog/caesar-iii/C3_mm.eng')
    p.add_argument('--current', required=True); p.add_argument('--out')
    p.set_defaults(func=cmd_check_mm)

    p = sub.add_parser('build-c3eng'); p.add_argument('--src', required=True)
    p.add_argument('--translations', required=True); p.add_argument('--out', required=True)
    p.set_defaults(func=cmd_build_c3eng)

    p = sub.add_parser('build-mm'); p.add_argument('--src', required=True)
    p.add_argument('--translations', required=True); p.add_argument('--out', required=True)
    p.set_defaults(func=cmd_build_mm)

    a = ap.parse_args()
    a.func(a)


if __name__ == '__main__':
    main()
