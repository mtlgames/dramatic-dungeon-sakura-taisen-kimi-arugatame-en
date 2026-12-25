# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 3. Identity build, not started. No build yet.
- **Done:** phase 0 (setup), phase 1 (recon: `docs/re/`; `tools/unpack.py`, `unpack_cpk.py`, `crilayla.py`,
  `gfx_sheets.py`; `tests/test_recon.py`), phase 2 (debug tool: `tools/debug/`, 160 scenes, string viewer;
  `docs/re/scripts.md`).
- **Next:** phase 3 (`scripts/ndsrom.py` into `tools/`).
- **Debug tool gaps:** ending/credits and battle messages not reached; no save editor (stress cases by RAM writes);
  scenes run on new-game flags.
- **Open bugs:** `ndsrom.py` identity rebuild differs in two 4 KiB blocks (0x0, 0x2db000); for phase 3.
- **For later:** the build needs a CRILAYLA compressor (or proof the game reads stored entries); English needs
  half-width / VWF drawing (12x12 1bpp font, no ASCII glyphs).
- **Waiting on the user:** nothing.
