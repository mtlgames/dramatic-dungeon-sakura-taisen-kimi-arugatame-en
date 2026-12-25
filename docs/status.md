# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 5. Engine spike and marker build, not started.
- **Done:** phase 0 (setup), phase 1 (recon: `docs/re/`; `tools/unpack.py`, `unpack_cpk.py`, `crilayla.py`,
  `gfx_sheets.py`), phase 2 (debug tool: `tools/debug/`, 160 scenes, string viewer; `docs/re/scripts.md`),
  phase 3 (identity build: `tools/build.py`, `ndsrom.py`, `cpk.py`; `tests/test_identity.py`; smoke boots the build),
  phase 4 (extract: `tools/textfmt.py`, `extract.py` -> `script/*.json`, ~25,000 entries; `tests/test_extract.py`).
- **Next:** phase 5: find the text draw routine (12x12 1bpp font, no ASCII glyphs), half-width / VWF drawing for
  English, marker build, box widths per text group, `boxes.py` gate (`docs/re/text.md`, skill `pipeline.md` §Marker).
  The dialogue box seen on `s050` has a portrait and no name plate.
- **Debug tool gaps:** ending/credits and battle messages not reached; no save editor (stress cases by RAM writes);
  scenes run on new-game flags.
- **Open bugs:** none.
- **For later:** the game is not yet seen reading a CPK entry that was stored plain (`tools/cpk.py` stores edited
  entries so); prove it in phase 5 or write a CRILAYLA compressor. Speaker ids `cNN` in `script/ov*.json` need a
  name map before phase 6.
- **Waiting on the user:** nothing.
