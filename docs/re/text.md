# Text, pointers, fonts, free space

`tools/unpack.py` writes files, ARM9 and overlays (+ `map.txt`) to `work/unpacked/`.

## Encoding (verified: all CAMPDATA/CITR strings decode, menu matches the screen)
Shift-JIS (cp932), NUL-terminated. CITR also holds ASCII names ("Ichiro Ogami"); where they are drawn is unknown.

## Where the text is
| Source | Format | Content | State |
|---|---|---|---|
| `text/CAMPDATA.DAT` | u32 offset table (703), then strings, zero padding | tutorial / help pages | verified (rebuild test) |
| `text/CITR.DAT` | u32 offset table (7565), then strings, zero padding | names, profiles, item / monster / skill text | verified (rebuild test) |
| overlays 1-34 (all load at 0x227C3C0, uncompressed) | Thumb code with u32 absolute pointers (literal pools, tables) to strings in the same overlay | story / event scripts, one string per box line | verified (extraction + coverage test) |
| `arm9.bin` 0x150000-0x1B0000 | u32 absolute pointers | menus, dungeon messages, items | verified (coverage test) |
| `arm9.bin` 0x18B7F8 | 37 records of 36 bytes, name in 16 bytes at +0 | character / object names | field size is a guess from the zero fill |
| `arm9.bin` 0x1A71EC-0x1A72A4 | `[u8 kind][name]` padded to 4 | command verbs | guess: how code walks it is unknown |
| overlays 35-37, CPK, other NitroFS files | - | no kana runs (CPK entries scanned decompressed) | verified by scan |

## Extraction (`tools/extract.py` -> `script/<source>.json`, codec and locations in `tools/textfmt.py`)
- About 25,000 entries `{id, jp, en}`; id = `citr:<index>` or `<arm9|ovNN>:<offset hex>`. Proven by `tests/test_extract.py`.
- Story overlays are listed in code order. Lines shown by `show_line` carry `page` (same number = same box page) and
  `speaker` (`cNN`: first argument of the last speaker call; which id is which character is not mapped yet).
- `max` on ARM9 table entries = the field's byte limit.
- A few pointers go into the tail of another string (shared suffix): both are entries; insert writes each.
- No overlay word points at an ARM9 string.

## Not script
Unpointed Japanese listed in `NOT_SCRIPT` in the test. Eight of them are 8-character labels of 236-byte records
(0x157C24...), padded with a "12345678" template: guess, internal labels never drawn; recheck in the phase-8 tour.

## Control codes
- `%s`, `%d` (ARM9), `\n` (0x0A): verified by presence.
- `01 xx` pairs (xx 01-0F): guess: colour / style switches. In `script/`: `[c:XX]`.
- `13 " r,g;"` (overlays 9/10, ARM9) and `0D` (ARM9) occur; meaning unknown. In `script/`: `[13] 0,4;`, `[r]`; newline `[n]`.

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
