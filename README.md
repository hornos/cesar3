# Caesar III — Hungarian language pack

A community Hungarian (magyar) localization for **Caesar III** running on
**Augustus 4.x** (and compatible with the original engine).

It installs through Augustus' built-in language-pack mechanism
(`ui_language_dir`), so **no game rebuild is required**.

> Caesar III and its assets are © Sierra Entertainment / Activision. This is a
> non-commercial fan project. See [CREDITS.md](CREDITS.md) and the Licensing
> section of [spec.md](spec.md) before redistributing.

## What you get

- Full Hungarian UI (`c3.eng`) — menus, buttons, tooltips, editor labels.
- Hungarian help and messages (`C3_mm.eng`) — building help, tutorials,
  mission briefings.
- Correct Hungarian glyphs `Ő ő Ű ű` via a patched font atlas
  (`c3.sg2` / `c3.555`).

## Install

Requires a working Caesar III install (GOG or CD) plus Augustus 4.0.0+.

### Easy one-liner (local checkout)

Auto-detects your Caesar III directory (or pass the path explicitly):

```sh
./scripts/install.sh
# or with an explicit path:
./scripts/install.sh /path/to/caesar-iii
```

### Easy one-liner (from GitHub)

```sh
curl -fsSL https://raw.githubusercontent.com/hornos/cesar3/main/scripts/quick-install.sh | bash
```

Or pass an explicit game path:

```sh
curl -fsSL https://raw.githubusercontent.com/hornos/caesar-iii/main/scripts/quick-install.sh | bash -s -- /path/to/caesar-iii
```

The installer builds `dist/` from your original English baselines if needed,
copies the pack into `<game>/Language/Hungarian/`, backs up `augustus.ini` to
`augustus.ini.bak-prehungarian`, sets `ui_language_dir=Language/Hungarian`, and
installs the patched font atlas as **lowercase** root files `c3.sg2`/`c3.555`
(backed up as `c3.sg2.bak-prehungarian-atlas` / `c3.555.bak-prehungarian-atlas`)
so the **stock Augustus AppImage** renders Hungarian accents (`ő`/`ű`, and
correct `ó`/`Ó` with the rebuilt engine) correctly. Climate atlases
(`c3_north.*` / `c3_south.*`) should also be patched if present (the installer
currently patches the root lowercase pair; see [spec.md](spec.md) for details).

To uninstall and revert to English:

```sh
./scripts/install.sh --uninstall /path/to/caesar-iii
```

Manual alternative:

1. Copy `dist/c3.eng`, `dist/C3_mm.eng`, `dist/c3.sg2`, `dist/c3.555` into
   `<game>/Language/Hungarian/`.
2. Copy `dist/c3.sg2`, `dist/c3.555` to the game root as `c3.sg2`, `c3.555`
   (back up the originals first) if you use the stock AppImage.
3. In `<game>/augustus.ini` set:
   ```ini
   ui_language_dir=Language/Hungarian
   ```

## Build from source

Everything is reproducible from **your own** original game files plus the
translation deltas in `translations/`:

```sh
./scripts/build.sh /path/to/caesar-iii
```

| Input | Purpose |
|---|---|
| `translations/c3eng_hu.json` | Hungarian UI strings (delta vs English) |
| `translations/c3mm_hu.json` | Hungarian help/messages (delta vs English) |
| `<game>/c3.eng`, `<game>/C3_mm.eng` | English baselines you already own |
| `assets/c3.sg2`, `assets/c3.555` | Patched font atlas (Hungarian glyphs) |

Output is written to `dist/`.

## Repository layout

```
dist/                 ready-to-install pack (generated)
translations/         Hungarian text deltas (UTF-8 JSON)
translations/augustus/ Augustus engine-string translations (all TR_ keys)
assets/               patched font atlas
trackb/               Augustus engine patch (LANGUAGE_HUNGARIAN) + hungarian.c
docs/evidence/        screenshot proof of Hungarian rendering
tools/                build / validate / export helpers
scripts/              build.sh, install.sh, quick-install.sh
work/                 scratch space for translation chunks (git-ignored)
spec.md               file-format and localization specification
skill.md              agent skill for installing and verifying the pack
CREDITS.md            authors of the reused fan translations
```

## Status / coverage

See [spec.md](spec.md#coverage) for the exact per-file coverage report.
