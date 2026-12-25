# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 4. Extract, not started.
- **Done:** phase 0 (setup), phase 1 (recon: `docs/re/`; `tools/unpack.py`, `unpack_cpk.py`, `crilayla.py`,
  `gfx_sheets.py`), phase 2 (debug tool: `tools/debug/`, 160 scenes, string viewer; `docs/re/scripts.md`),
  phase 3 (identity build: `tools/build.py`, `ndsrom.py`, `cpk.py`; `tests/test_identity.py`; smoke boots the build).
- **Next:** phase 4: text to `script/` from `text/CAMPDATA.DAT`, `text/CITR.DAT` (u32 offset tables), story overlays
  1-34 and `arm9.bin` (u32 pointers), with a roundtrip test (`docs/re/text.md`).
- **Debug tool gaps:** ending/credits and battle messages not reached; no save editor (stress cases by RAM writes);
  scenes run on new-game flags.
- **Open bugs:** none.
- **For later:** the game is not yet seen reading a CPK entry that was stored plain (`tools/cpk.py` stores edited
  entries so); prove it in phase 5 or write a CRILAYLA compressor. English needs half-width / VWF drawing
  (12x12 1bpp font, no ASCII glyphs).
- **Waiting on the user:** nothing.
