# Skill gotchas

- scripts/ndsrom.py: ndspy keys `sortedFileIds` by start offset, so an empty file sharing one (here id 2502) moves to the ROM end and breaks identity; `save()` should sort ids by (start, end) from the dump's FAT (fixed in the repo copy only).
- scripts/cpk.py: `rebuild_itoc` assumes the ITOC sits before the content and dies (`assert b''`) on a CPK with it after (fixed in the repo copy `tools/cpk.py` only).
- emulator-qa.md: a first boot without a save stops at a "save formatted" box that only takes A, so `emu.py --selfcheck` fails with its default Start; use `--mash-key a`.
- emulator-qa.md: DeSmuME's Lua runs from another folder: a warp script must prefix repo paths with `ROOT` (a relative `L.load_route` exits 2).
- SKILL.md ground rules: private-use characters (U+E000..) typed into a Write/Edit body are silently dropped, leaving e.g. a regex range as a bare `-`; write them as `\ue000` escapes and check with `ascii()`.
