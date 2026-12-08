# Caesar III — Hungarian language pack specification

Status: **Track A** (language pack, no engine rebuild) — complete.
Target: Caesar III (GOG) + **Augustus 4.0.0**, but the format is the original
Sierra format and works with the stock engine too.

---

## 1. Overview

Caesar III stores localizable text in two binary files:

| File | Contents | Format |
|---|---|---|
| `c3.eng` | UI strings: menus, buttons, tooltips, editor labels, ranks, months | `C3 textfile.` |
| `C3_mm.eng` | Help pages, tutorials, mission briefings, advisor messages | `C3 MMfile.` |

Displayed text is rendered through a **bitmap font atlas** (`c3.sg2` + `c3.555`).
Hungarian needs `Ő ő Ű ű`, which the stock atlas does not contain. The pack
therefore also ships a patched atlas that adds those four glyphs.

Augustus loads an alternative set of these files from a directory named in
`augustus.ini`:

```ini
ui_language_dir=Language/Hungarian
```

Everything under that directory overrides the base game files. This is the
entire installation mechanism — no executable patch, no rebuild.

---

## 2. `c3.eng` — UI text file

All integers little-endian.

```
offset  size        meaning
0       16          magic: "C3 textfile." + zero padding
16      4           unused / version
20      4           unused
24      4           unused
28      1000 × 8    entry table: { int32 offset; int32 in_use; }
8028    …           text data blob
```

- **Entries:** exactly 1000. `in_use != 0` marks a live group.
- **Group data:** at `offset` (relative to `8028`) is a sequence of
  NUL-terminated CP1250 strings. A group runs until the next live entry's
  offset.
- **String index:** the i-th NUL-terminated string in a group is `(group, i)`.
- **Size limits (engine):** minimum 28 028 bytes, maximum text blob 200 000
  bytes (`MAX_TEXT_SIZE` = 228 028).
- **Group structure must be preserved.** `is_unpatched()` probes specific
  slots (`(1,6)`, `(2,0)`, `(2,6)`, `(3,0)`); deleting or reordering groups
  can make the game believe the data is corrupt.

The builder only rewrites the text blob and the 1000 entry offsets. All other
header bytes are copied verbatim.

---

## 3. `C3_mm.eng` — help / message file

```
offset  size        meaning
0       24          magic: "C3 MMfile." + header
24      400 × 80    message entries
32024   …           text data blob
```

Each 80-byte entry contains four int32 text offsets:

| Entry offset | Field | Meaning |
|---|---|---|
| 60 | `video` | movie file name (usually empty) |
| 68 | `title` | short title |
| 72 | `sub`   | subtitle / category |
| 76 | `content` | body text |

- Offset **0 means "no text"** (the engine's `get_message_text()` returns
  `NULL`). Therefore the text blob begins with a non-zero prefix (the original
  files use 16 zero bytes) before the first real string.
- Unused video fields are 0.
- Strings are NUL-terminated CP1250.
- Maximum text blob 460 000 bytes (well under what the files use).

The builder preserves the 24-byte header and all non-text entry bytes, and
rewrites only the four offsets per entry. Identical strings are
deduplicated (interned) into one blob entry.

---

## 4. Encoding and glyphs

The engine stores text as single bytes. With proper Hungarian support (Track B
build), the language is detected via `"Új Játék"` and Augustus switches to the
**Eastern European (CP1250)** encoding, whose font mapping is
`CHAR_TO_FONT_IMAGE_EASTERN`. Under the plain Western fallback (Track A on a
stock binary) the default mapping applies:

| Letter | CP1250 byte | Font slot | Present in stock atlas? |
|---|---|---|---|
| `Ő` | `0xD5` | `0x79` | no |
| `ő` | `0xF5` | `0x60` | no |
| `Ű` | `0xDB` | `0x7D` | no |
| `ű` | `0xFB` | `0x64` | no |

All other Hungarian letters (`á é í ó ö ú ü`) use bytes that already exist in
the stock atlas. The pack's atlas redraws **exactly 40 glyph images**: the four
missing letters × ten font styles. Every other glyph is byte-identical to the
stock atlas; because the redrawn glyphs change size, the `c3.sg2` offset table
is renumbered and `c3.555` grows by 516 bytes.

**Stock-AppImage note.** Augustus 4.0.0's stock AppImage looks for the **lowercase** root files `c3.sg2`/`c3.555` (main atlas localization is not relied upon), and prefers language-dir atlases only when the game loads them from `<ui_language_dir>`. This pack installs the patched atlas at the game root as `c3.sg2`/`c3.555` (backing up originals to `*.bak-prehungarian-atlas`) so `ő`/`ű` render correctly even with the stock AppImage. When present, the installer also overwrites climate variants `c3_north.*`, `C3_North.*`, `c3_south.*`, `C3_south.*` (and matching case variants) with the same patched font atlas; `North African.*` is not a font atlas in this build and is left unchanged.

#### Correcting the `ó`/`Ó` slots in `CHAR_TO_FONT_IMAGE_EASTERN`

Upstream's `CHAR_TO_FONT_IMAGE_EASTERN` table is tuned for the **Polish** atlas,
not the Western atlas this pack is built from. Its `ó` (`0xF3`) entry points at
slot `0x56` (the `é` glyph) and its `Ó` (`0xD3`) entry at `0x6E`, so with the
pack atlas every `ó` rendered as `é` — `kormányzó` appeared as `kormányzé`,
`Tanácsadók` as `Tanácsadék`. The same table maps the CP1250 punctuation bytes
(`„ ” – … •`, non-breaking space) to Polish letters.

The Track B patch therefore fixes the Eastern table to match the glyph slots
actually present in the pack atlas (identical to the DEFAULT table for every
Hungarian letter):

| Byte | Char | Old slot | New slot |
|---|---|---|---|
| `0xF3` | `ó` | `0x56` (é glyph) | `0x5E` (ó glyph) |
| `0xD3` | `Ó` | `0x6E` | `0x78` (Ó glyph) |

CP1250 punctuation is remapped to the ASCII glyphs the Western atlas provides:
`„ “ ”` → `"` (`0x40`), `– —` → `-` (`0x45`), `…` → `.` (`0x4F`), `•` → `*`
(`0x42`), and non-breaking space → blank (`0x00`). Only these ten entries
change; every other Hungarian letter already mapped correctly.
`docs/evidence/hu_o_mapping_fix.png` renders `Kormányzó / Tanácsadók / Súgó`
through the real atlas with the old and new tables side by side (a word with no
`ó`, `Amfiteátrum`, is byte-identical between the two).

### Verified rendering (rebuilt engine, Track B)

A rebuilt Augustus with `LANGUAGE_HUNGARIAN` (see `trackb/`) was launched with
the installed pack and screenshot-verified:

- Large/menu font: `BeŐőŰűllítások ŐŐ Űű` renders with correct double acutes
  (`docs/evidence/hu_glyphs_normal_font.png`).
- Small plain font: `ŐŐŰŰőőűű` renders with correct double acutes
  (`docs/evidence/hu_glyphs_small_font.png`).
- In-city UI: `Fájl Beállítások Súgó Tanácsadók`, `Szűrők`, `Játéksebesség`,
  `Munkanélküliség` all Hungarian (`docs/evidence/hu_city_ui.png`). This
  screenshot was captured **before** the `ó`/`Ó` slot fix above, which is why
  its `Tanácsadók`/`Súgó` appear with an `é`-shaped glyph.
- Offline atlas render proving the fix: `Kormányzó`, `Tanácsadók`, `Súgó`
  drawn with the old and new Eastern tables side by side
  (`docs/evidence/hu_o_mapping_fix.png`).
- Engine log: `Detected language: Hungarian`, `Detected encoding: 1250`,
  `0` "Translation key not found" entries.

On a **stock** 4.0.0 binary (no Hungarian language support) the four special
bytes fall back to Western slots and the glyphs render as `û ô`-style
circumflexes; the rebuilt binary removes that limitation.

### Text conventions inside strings

`C3_mm.eng` body text uses inline control codes:

| Code | Effect |
|---|---|
| `@P` | paragraph break |
| `@L` | line break |
| `@G`, `@H` | additional layout controls (preserved verbatim) |
| `@<digits>word` | clickable cross-reference link; `<digits>` is a message id |

Rules enforced by `tools/validate_translations.py`:

- `@P/@L/@G/@H` counts are unchanged.
- The multiset of `@<digits>` ids is unchanged.
- The word immediately after `@<digits>` is a **single word with no spaces**;
  English compounds joined with `&` become one Hungarian word (no `&`).
- Tabs, `%`, digits and leading/trailing spaces are preserved where they
  matter.
- Output is valid CP1250.

---

## 5. Translation tooling

| Tool | Purpose |
|---|---|
| `tools/c3text_tool.py` | Read/extract/build/check `c3.eng` and `C3_mm.eng` |
| `tools/export_deltas.py` | Produce `translations/*.json` from a built pack vs English |
| `tools/validate_translations.py` | Enforce the markup rules above |
| `tools/merge_translations.py` | Merge validated chunk output into the delta file |
| `scripts/build.sh` | Reproducible build from the user's own originals |
| `scripts/install.sh` | Copy `dist/` into a game install and set the ini |

The translation deltas are plain UTF-8 JSON:

```json
// c3eng_hu.json
[{"group": 25, "index": 2, "text": "Már"}, ...]

// c3mm_hu.json
[{"index": 1, "field": "content", "text": "A fazekas ..."}, ...]
```

Only strings that differ from English are stored, so the repository does not
contain the original English corpus.

### Reproducibility

Both files are rebuilt deterministically from the English baseline plus the
respective delta (the same inputs always produce byte-identical output). The
builder also supports groups that fan packs extended beyond the English string
count, and it keeps the `c3.eng` non-empty-string counter accurate.

---

## 6. Coverage

The baseline is the stock English files. Counts are non-empty fields.

### `c3.eng` (UI)

| Metric | Value |
|---|---|
| English strings | 4,226 |
| Translated | 3,085 (73.0% of all entries; ~100% of translatable UI) |
| Left in English (names, audio refs, universal) | 1,141 |
| Built text blob size | 152,368 bytes (limit 200,000) |

The remaining untranslated entries are **intentionally** not translated:

- **Group 65 (543 strings):** Roman citizen names — proper names.
- **Group 130 (485 strings):** audio/debug/file-reference strings.
- **Group 21 (31 strings):** ancient city names — proper names.
- Plus a handful of universal strings: `OK`, `N/A`, `Dn`, `Mars`, `Caesar III`,
  `Praetor`, month abbreviations that are identical in both languages, empty
  groups, and two engine test strings.

### `C3_mm.eng` (help / messages)

| Metric | Value |
|---|---|
| Non-empty text fields | 834 |
| Translated | 758 (90.9% of all fields; **100.0%** of translatable text) |
| Left unchanged | 76 |
| Built text blob size | 245,283 bytes (limit 460,000) |

All 321 `content` fields and all 146 `sub` fields are translated (100%). The 76
unchanged fields are strictly non-translatable:

- **46 `video` fields:** `.smk` movie file paths (`smk\...`).
- **30 `title` fields:** Latin proper names (`Colosseum`, 19 Roman city names
  from `Brundisium` to `Lindum`, and 10 `Galba` scenario titles).

---

## 7. Build and install

```sh
./scripts/build.sh   /path/to/caesar-iii   # writes dist/
./scripts/install.sh /path/to/caesar-iii   # copies into Language/Hungarian
```

`install.sh` backs up `augustus.ini` to `augustus.ini.bak-prehungarian` and
sets `ui_language_dir=Language/Hungarian`.

### Running on Linux

On this machine the AppImage needs PipeWire preloaded to avoid a JACK symbol
clash:

```sh
LD_PRELOAD=/usr/lib/libpipewire-0.3.so.0 ./augustus-linux.AppImage
```

---

## 8. Known limitations (Track A)

- Augustus' **added** strings (new buildings, new options/messages not present
  in the original files) fall back to English, because the language is
  detected as `Unknown`.
- Player-entered text and clipboard conversion treat `ő/ű` as `õ/û`, since the
  engine still believes the encoding is Western. Cosmetic.
- Audio is unchanged English (no Hungarian recordings exist).

### Track B (implemented here as `trackb/augustus-patches/`)

- Add `LANGUAGE_HUNGARIAN` to Augustus (`locale.h`, `locale.c`,
  `encoding.c`), so encoding is correctly Eastern European and Augustus' own
  strings are translated in `src/translation/hungarian.c` (all 2,385 UI keys).
- Detection string: `Új Játék` = `{ 0xDA, 0x6A, 0x20, 0x4A, 0xE1, 0x74, 0xE9,
  0x6B, 0 }` (matches the pack's main-menu capitalisation).
- The patch also fixes an upstream asset inconsistency: adds the missing
  `Construction_Part_TimberPad_Shadow` / `catapult_fr_n_06_rock` /
  `catapult_fr_n_07_rock` image definitions, case-alias PNG copies for
  `Caravanserai_S_ON_*` and `Double_slash_*`, and placeholder death-frame PNGs
  (`caravanserai_walker_death_06..08`, `overseer_death_05`,
  `caravanserai_overseer_death_05`).
- Build: `cmake -DCMAKE_BUILD_TYPE=Release -DSDL_VERSION=2 && make` against
  commit `49d872c` of Keriew/augustus. Verified: language detected, encoding
  1250, 0 untranslated keys, glyphs correct (see §4).

The atlas patch keeps working unchanged.

---

## 9. Licensing

See [CREDITS.md](CREDITS.md). In short: game assets remain © Sierra /
Activision and are **not** redistributed by the build; the reused fan
translations belong to klei, kuzosa and Nomad and require their permission for
redistribution; the new translations and code in this repo are the work of
this project.
