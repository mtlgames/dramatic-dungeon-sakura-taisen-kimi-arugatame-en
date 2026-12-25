# Skill gotchas

- platform-nds.md: this dump is not byte-identical under `ndsrom.py` (differs in the 4 KiB blocks at 0x0 and 0x2db000); cause not looked at yet, phase 3 has to solve it.
- emulator-qa.md: a first boot without a save stops at a "save formatted" box that only takes A, so `emu.py --selfcheck` fails with its default Start; use `--mash-key a`.
- emulator-qa.md: DeSmuME's Lua runs from another folder: a warp script must prefix repo paths with `ROOT` (a relative `L.load_route` exits 2).
