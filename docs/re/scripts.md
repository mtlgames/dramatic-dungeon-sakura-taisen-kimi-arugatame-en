# Story scripts, scenario table, debug hooks

ARM9 addresses are the decompressed main section (`work/unpacked/arm9.bin`, base 0x2000000); Thumb code.

| What | Where | State |
|---|---|---|
| Scenario table | 0x21AC62C, 8 bytes per index: u32 entry function, s16 overlay (0 = built into ARM9), u16 0; 138 entries, 11-137 are story scripts in ov01-ov34 | verified (warps) |
| `run_scenario(r0 = index)` | 0x20E8874 and 0x20E8890: loads the overlay (0x20E861C) and starts the entry function | verified |
| Current scenario index | u16 at 0x220D186 | verified (scene flag of every warp) |
| New Game | runs index 4 (ARM9), then 50 (ov14, episode 1 prologue) | verified |
| `FS_LoadOverlay(target, id)` | 0x2122728 (`FS_LoadOverlayInfo` 0x2122490) | verified |
| `show_line(r0 = SJIS string)` | 0x20E5AC4: one dialogue box line; 14,598 call sites in the overlays | verified (string viewer) |
| Speaker / face | 0x20E5B38(r0 = character id, r1) | guess |
| Page wait | 0x20E5B14 | guess |
| Scratch RAM for tools | 0x23C0000, 4 KiB | verified for the viewer only |

## Debug tool
`tools/debug/warp.lua` swaps the index of New Game's script (50) at `run_scenario`; `--var "VIEW='...'"` is the string
viewer (ids in the file's header). Scenes: `tools/debug/scenes.tsv`; `python -X utf8 tools/debug/regen.py` proves all
of them (states and proof shots in `work/states/`).

- `s<index>` rows: story scripts and built-in modes (dungeons, shops, party screens).
- Index 10 is a leftover boss-select menu (verified); `boss0`-`boss9` enter its first ten entries.
- `m_*`: dungeon menu pages; `shop*`; `t_*`: title-menu pages (`MENUS` in warp.lua).
- Not listed: 1, 2, 4 do nothing and fall back to the title; 6 and 13 stay black (need dungeon state; guess).
- Scripts start with new-game flags and party: a scene that depends on story state may differ from a playthrough, and
  lists (items, encyclopedia) are empty. Fill them by RAM writes for the phase-8 stress cases (no save editor yet).
- Not reached yet: the ending/credits (not identified among the scenes) and in-dungeon battle messages.
