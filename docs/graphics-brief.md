# Graphics brief - Dramatic Dungeon: Sakura Taisen - Kimi Arugatame (Nintendo DS)

You redraw Japanese text drawn as graphics in English for a fan patch. Work only on the groups named in your dispatch, one
at a time in the order given, each one finished before the next. Do all the drawing yourself; do not dispatch subagents.
Nobody answers questions: decide, and report what you decided.

## Read first (long files in parts: offset/limit; big command output gets cut at ~4 KB, so print little)
1. `work/gfx/<group>.txt`: your rows.
2. The pilot: `gfx/banners.tsv`, `tools/gfx_banners.py`, and all of `tools/gfx.py` (picture files, `Cells` sprite sets,
   textures, `mask`/`letter` lettering, the `edits(read)` contract). Pilot sheet: `work/gfx/en/banners.png`.
3. `glossary.md` (names exactly as there), `docs/fonts.md`, `docs/re/files.md`, `docs/re/graphics.md`.
4. `docs/synopsis.md` / `docs/synopsis_hub.md` only if a row needs story context.

Original files: `work/unpacked/fs/<ROM path>` and `work/unpacked/cpk/<id>.bin`. Survey sheets: `work/gfx/sheets/`.

## What you deliver per group
- `gfx/<group>.tsv`: source, Japanese, English (tab separated, `#` comments). All English lives here, none in the code.
- `tools/gfx_<group>.py` with `edits(read) -> {file: new bytes}` and `show(b) -> image`, like the pilot. `read(file)` gives
  the original bytes; a file is a ROM path ("icat/x.bin") or a CPK id (int). It must draw everything from the original at
  build time: never save game art into `gfx/` or `tools/`. New files keep the exact size of the original.
  `edits` for the whole group finishes in a few seconds.
- One small assert or check inside the module where data could silently go wrong (text too wide, too many tiles).

You may write only those two files and `work/gfx/<group>/` (scratch). Don't edit `tools/gfx.py`, the build, `glossary.md`
or another group's files; don't run the build, an emulator or git. Edit .py and .tsv with the Write/Edit tools only
(heredocs and sed into source files are blocked). Need a change in shared code: work around it in your module and say so.

## Style
- Match the original's colour, gradient, outline and position. Full words, no abbreviations. Small letters must sit on the
  font's own grid: `gfx.BIG` (Jersey 10, 10 px capitals) and `gfx.SMALL` (Tiny5, 5 px capitals), also at whole multiples; `gfx.tall_mask`
  is Tiny5 at 10 px capitals in 12 rows.
  Another font only from Google Fonts' OFL set, saved under `fonts/` with its licence as `<Name>-OFL.txt`; report it.
- Over artwork, fill the removed Japanese from the pixels around it (inpaint), never with a flat box, unless the original
  has a flat box there.
- If tiles are shared between cells or files, check that every place that uses them still looks right.

## Check, offline
- `python -X utf8 tools/gfx.py <group>` writes `work/gfx/en/<group>.png` (original | English). Zoom with
  `python -X utf8 "$(python tools/skill.py)/scripts/sheet.py" IMG --zoom 3 --crop X,Y,W,H --out work/gfx/<group>/z.png`
  and read the image: every letter readable, nothing left of the Japanese, nothing cut off, no stray pixels.

## Report (your final message, short)
Per group: rows done, rows not done and why, new terms (`JP<TAB>EN`), fonts added, shared-code changes you need, and what
to look at in the running game (which screen shows it).
