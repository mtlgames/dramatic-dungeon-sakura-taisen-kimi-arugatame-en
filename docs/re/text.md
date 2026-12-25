# Text, pointers, fonts, free space

`tools/unpack.py` writes files, ARM9 and overlays (+ `map.txt`) to `work/unpacked/`.

## Encoding (verified: all CAMPDATA/CITR strings decode, menu matches the screen)
Shift-JIS (cp932), NUL-terminated. CITR also holds ASCII names ("Ichiro Ogami"); where they are drawn is unknown.

## Where the text is
| Source | Format | Content | State |
|---|---|---|---|
| `text/CAMPDATA.DAT` | u32 offset table (703), then strings | tutorial / help pages | verified (`tests/test_recon.py`) |
| `text/CITR.DAT` | u32 offset table (7565), then strings | names, profiles, item / monster / skill text | format verified; content sampled |
| overlays 1-34 (all load at 0x227C3C0, uncompressed) | Thumb code with u32 absolute pointers (literal pools, tables) to strings in the same overlay | story / event scripts, one string per box line | pointer form verified (ov01); lines go to `show_line` (`scripts.md`) |
| `arm9.bin` (0x2000000) | u32 absolute pointers | menus, dungeon messages, items (about 5,400 pointed-at strings, some noise) | counted by pointer scan, not read one by one |
| overlays 35-37 | code | only scan noise and network debug strings seen | guess: no game text |

Rough total: under 17,000 pointed-at strings / 190k characters, duplicates and noise included.
Extraction must be by pointer (and offset table), then a coverage pass for Shift-JIS runs nothing points at.
No Shift-JIS text in the CPK (a scan for hiragana runs in every raw non-audio entry hit nothing; compressed
entries were not scanned).

## Control codes
- `%s`, `%d` (ARM9), `\n` (0x0A): verified by presence.
- `01 xx` pairs in CAMPDATA (01 01/02/03/05/06/07/0D/0E): guess: colour / style switches.

## Fonts (`font/`)
- `LD937714.dat`: 1885 records of 2-byte SJIS code + 18 bytes = 12x12 1bpp (verified count and codes). No ASCII codes.
- `LD937742.dat`: 95 records of 2-byte code + 10 bytes = 8x10 1bpp, bit 0 leftmost (guess, from rendering 3 glyphs):
  full-width symbols, digits, letters.
- `font_color.bin`: a CLUT block.
- English needs half-width / VWF drawing; the draw routine is not found yet (phase 5).

## Free space (guess, nothing trap-tested)
- ARM9 has no zero run of 2000 bytes or more.
- The ROM and NitroFS files can grow.
- Longer strings: repoint u32 pointers. Story overlays can grow only if nothing sits above the largest one
  (ov33, ends 0x2284740 + bss); check where the heap starts. Fallback: an autoload block at the arena start
  (platform-nds notes).
