# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 2. Debug tool, not started. No build yet.
- **Done:** phase 0 (setup), phase 1 (recon: `docs/re/`; `tools/unpack.py`, `unpack_cpk.py`, `crilayla.py`,
  `gfx_sheets.py`; `tests/test_recon.py`).
- **Next:** phase 2. Story scripts are Thumb code in ARM9 overlays 1-34 (load 0x227C3C0): find the overlay loader
  and the scene/flag variables to warp. Title menu: 最初から始める is the first entry.
- **Open bugs:** `ndsrom.py` identity rebuild differs in two 4 KiB blocks (0x0, 0x2db000); for phase 3.
- **For later:** the build needs a CRILAYLA compressor (or proof the game reads stored entries); English needs
  half-width / VWF drawing (12x12 1bpp font, no ASCII glyphs).
- **Waiting on the user:** nothing.
