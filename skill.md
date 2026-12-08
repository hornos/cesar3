---
name: caesar3-hungarian-pack
description: Build, install, verify, launch, or uninstall the Hungarian (magyar) language pack for Caesar III (GOG/CD) running on Augustus 4.x. Use when asked to install Hungarian localization for Caesar III, rebuild the language pack from translations, verify Hungarian UI/help coverage or glyphs, or revert Caesar III back to English.
---

# Caesar III Hungarian Language Pack — Agent Skill

This skill installs the Track A Hungarian language pack (`c3.eng`, `C3_mm.eng`,
`c3.sg2`, `c3.555`) into a Caesar III + Augustus 4.x installation without
rebuilding the game engine.

## Repository & Paths

- Pack repository: `/home/sysop/cesar3`
- Default local game directory: `/home/sysop/Games/gog/caesar-iii`
- Installed target: `<game>/Language/Hungarian/`
- Augustus config: `<game>/augustus.ini` (`ui_language_dir=Language/Hungarian`)
- Config backup: `<game>/augustus.ini.bak-prehungarian`
- Root atlas backups (for stock AppImage): `<game>/c3.sg2.bak-prehungarian-atlas`, `<game>/c3.555.bak-prehungarian-atlas`

## Prerequisites

- An existing Caesar III installation containing the English baselines
  `c3.eng` and `C3_mm.eng` plus Augustus 4.0.0+.
- `python3` (standard library only; no pip packages required) and `bash`.

## Quick Install (One-Liner)

Auto-detects the local Caesar III installation (or accepts an explicit path),
builds `dist/` from the user's English baselines if needed, copies the pack
into `<game>/Language/Hungarian/`, installs patched `c3.sg2`/`c3.555` into the
game root (backups `*.bak-prehungarian-atlas`) for the stock AppImage, backs up
`augustus.ini`, and sets `ui_language_dir=Language/Hungarian`:

```sh
/home/sysop/cesar3/scripts/install.sh
```

With an explicit game path:

```sh
/home/sysop/cesar3/scripts/install.sh /path/to/caesar-iii
```

From GitHub (no local clone needed):

```sh
curl -fsSL https://raw.githubusercontent.com/hornos/cesar3/main/scripts/quick-install.sh | bash
```

## Rebuild From Translations

Whenever `translations/c3eng_hu.json` or `translations/c3mm_hu.json` changes,
rebuild `dist/` before installing:

```sh
cd /home/sysop/cesar3
./scripts/build.sh /home/sysop/Games/gog/caesar-iii
./scripts/install.sh /home/sysop/Games/gog/caesar-iii
```

## Verification Checklist

Run these read-only checks after installing:

```sh
GAME="/home/sysop/Games/gog/caesar-iii"

# 1. All pack files present and non-empty
ls -lh "$GAME/Language/Hungarian/"

# 2. Augustus configured to load the pack
grep '^ui_language_dir=' "$GAME/augustus.ini"

# 3. Validate binary formats, limits, and coverage
cd /home/sysop/cesar3
python3 tools/c3text_tool.py check-c3eng --current "$GAME/Language/Hungarian/c3.eng"
python3 tools/c3text_tool.py check-mm    --current "$GAME/Language/Hungarian/C3_mm.eng"
python3 tools/coverage.py "$GAME" "$GAME/Language/Hungarian"
```

Expected results:
- `c3.eng`: `missing: 0`, `3085/4226` translated (~100% of translatable UI),
  text blob `< 200,000` bytes.
- `C3_mm.eng`: `758/834` translated (100% of `content` and `sub`; only 46
  `.smk` video paths and 30 Latin proper names unchanged), text blob
  `< 460,000` bytes.
- `augustus.ini` contains `ui_language_dir=Language/Hungarian`.

## Launching Caesar III (Linux / Augustus AppImage)

On Arch/Omarchy Linux systems where `libjack.so.0` clashes with PipeWire
(`undefined symbol: pw_thread_loop_set_thread_utils`), launch with:

```sh
cd /home/sysop/Games/gog/caesar-iii
LD_PRELOAD=/usr/lib/libpipewire-0.3.so.0 ./augustus-linux.AppImage
```

Visual smoke checks in-game:
- Main menu shows Hungarian labels (`Klikk ide a Kezdéshez`, `Új játék`, etc.).
- Top bar shows `Fájl · Beállítások · Súgó · Tanácsadók`.
- Help pages (`Súgó`) and mission briefings appear in Hungarian with clickable
  `@<id>` links working and double-acute glyphs `Ő ő Ű ű` rendered cleanly.

## Uninstall / Rollback to English

Restores `augustus.ini` from `augustus.ini.bak-prehungarian`, removes
`Language/Hungarian/`, and restores backed-up root atlases
(`c3.sg2`/`c3.555.bak-prehungarian-atlas`) if present:

```sh
/home/sysop/cesar3/scripts/install.sh --uninstall /home/sysop/Games/gog/caesar-iii
```

## Technical Reference

See `spec.md` in the same directory for binary layouts, CP1250 byte/glyph slot
mappings, inline `@P`/`@L`/`@<id>word` markup rules, and Track B upstream
roadmap.

## Track B — Rebuilt Engine with Full Hungarian Support

The stock Augustus 4.0.0 binary does not know `LANGUAGE_HUNGARIAN`; the four
double-acute glyphs (`Ő ő Ű ű`) fall back to circumflex look-alikes and
Augustus' own UI strings stay English. A rebuilt engine fixes both.

- Patch: `trackb/augustus-patches/0001-hungarian-language.patch` (apply to
  Keriew/augustus commit `49d872c`), plus `src/translation/hungarian.c`
  translating all 2,385 engine UI keys.
- Prebuilt binary from this machine: `/tmp/opencode/c3/build/augustus`
  (may not survive a reboot; rebuild with
  `cmake -DCMAKE_BUILD_TYPE=Release -DSDL_VERSION=2 .. && make`).
- Verified in-game: `Detected language: Hungarian`, `Detected encoding: 1250`,
  0 untranslated keys, correct `Ő ő Ű ű` glyphs in both menu and small fonts
  (evidence: `docs/evidence/`).

Launch the rebuilt engine the same way as the AppImage:

```sh
cd /home/sysop/Games/gog/caesar-iii
LD_PRELOAD=/usr/lib/libpipewire-0.3.so.0 /path/to/rebuilt/augustus
```

