# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 6. Translate, not started.
- **Done:** phase 0 (setup), phase 1 (recon: `docs/re/`; `tools/unpack.py`, `unpack_cpk.py`, `crilayla.py`,
  `gfx_sheets.py`), phase 2 (debug tool: `tools/debug/`, 160 scenes, string viewer; `docs/re/scripts.md`),
  phase 3 (identity build: `tools/build.py`, `ndsrom.py`, `cpk.py`; `tests/test_identity.py`; smoke boots the build),
  phase 4 (extract: `tools/textfmt.py`, `extract.py` -> `script/*.json`, ~25,000 entries; `tests/test_extract.py`),
  phase 5 (proportional ASCII engine `tools/engine.py`, insertion `insert.py`, marker build, 48 boxes in `docs/boxes.tsv`,
  width gate `tools/boxgate.py`; `docs/re/text.md` §Engine, §Boxes).
- **Next:** phase 6. First: copy the skill's `batches.py` into `tools/` and point its widths at `boxgate.group()` /
  `docs/boxes.tsv`; map the speaker ids `cNN` in `script/ov*.json` to names; fill `glossary.md`. Graphics text
  (`docs/re/graphics.md`) is redrawn beside the script batches.
- **For the translators:**
  - A story choice and the copy it is compared with need the same English, and no choice may start with the full text of
    another choice of its question (`docs/re/text.md` §Engine). The gate checks the first rule only.
  - `verb` (item commands) holds 6 bytes and 40 px, `effect_icon` 36 px, `effect_label` 28 px, `w40`-`w56` menus are
    tight: "engine work first" (D4) means widening those windows or moving the verb table, not abbreviating.
  - Item descriptions show on the top screen too: 208 px, not the 216 of the item window.
  - `debug` strings never show: leave them.
  - The gate counts `%s` as 0 px: check lines with names once the names are translated.
- **Debug tool gaps:** ending/credits not reached; allies' dungeon lines (`voice`) never came up in play, their box is
  read from code and shown through the string viewer; no save editor (stress cases by RAM writes); scenes run on
  new-game flags.
- **Open bugs:** none.
- **For later:** the proof shots in `work/qa/shots/` aren't in git, so the gate fails on a fresh clone until they are
  made again. The password keyboard and revival passwords are kana (data, not text): decide in phase 6 whether they stay.
- **Waiting on the user:** nothing.
