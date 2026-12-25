# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 1. Research and recon, not started. No build yet.
- **Done:** phase 0: repo wired (hooks, check, smoke, ROM hash), DeSmuME `qa-6` and xdelta3 fetched, emulator self-check ok (boot, input, Lua; `--mash-key a`), guard hook blocks the `sed -i` canary.
- **Next:** phase 1. Leads, only listed so far: cart code YS9J, 2,789 files, 38 ARM9 overlays. `text/` (`CAMPDATA.DAT`, `CITR.DAT`), `scr/*.bin` (18), `font/` (3), `cpk/faCpkData.cpk`, 966 `face/` files, and NCER/NCGR sets in `cutin/`, `cinema/`, `itemwin/` (likely graphics text). The title menu and title logo are Japanese; the menu may be drawn text or font text.
- **Open bugs:** `ndsrom.py` identity rebuild differs in two 4 KiB blocks (0x0, 0x2db000); for phase 3.
- **Waiting on the user:** nothing.
