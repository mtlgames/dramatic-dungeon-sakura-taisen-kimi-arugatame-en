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
| `arm9.bin` 0x18B7C0 | 38 records of 36 bytes, name in 16 bytes at +20 (first 0x18B7D4) | character / object names | field size is a guess from the zero fill |
| `arm9.bin` 0x1A71CC-0x1A72A4 | `[u8 kind][name]` padded to 4 (all 8 bytes) | item command verbs | verified (drawn in the item command window); how code walks it is unknown |
| overlays 35-37, CPK, other NitroFS files | - | no kana runs (CPK entries scanned decompressed) | verified by scan |

## Extraction (`tools/extract.py` -> `script/<source>.json`, codec and locations in `tools/textfmt.py`)
- About 25,000 entries `{id, jp, en}`; id = `citr:<index>` or `<arm9|ovNN>:<offset hex>`. Proven by `tests/test_extract.py`.
- Story overlays are listed in code order. Lines shown by `show_line` carry `page` (same number = same box page) and
  `speaker` (`cNN`: first argument of the last speaker call; which id is which character is not mapped yet).
- `max` on ARM9 table entries = the field's byte limit.
- No string shares another's tail. Five words look like pointers into the middle of an item description or a voice line
  and aren't: code 0x200A308, jump table 0x201E998, number tables 0x21619E4, 0x2179004, 0x21ABB8C (map files 0219 021A).
  Rewriting them hung s066 (wrong map size); `textfmt.pointed_strings` leaves them out.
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
- `LD937742.dat`: 95 records of 2-byte SJIS code + 9 bytes of 6x12 1bpp (bit 0 leftmost) + a spare byte: the game's
  half-width symbols, digits, letters. ASCII text is drawn from it (verified: engine patches and torture line).
- `font_color.bin`: a CLUT block.

## Engine (`tools/engine.py`; verified in game on the marker build, all 160 scenes)
- 7 text layers of 0x54 bytes at 0x21D0BE0: +0x18 spacing, +0x1A line pitch, +0x1C/+0x1E size in tiles, +0x20/+0x22
  start x/y, +0x24/+0x26 current x/y, +0x38 speed.
- `draw_string(layer, str)` 0x201DBE4 -> ITCM renderer 0x1FF8010 -> glyph lookup 0x201E20C (ASCII) / 0x201E838 (SJIS,
  12 px) -> blit 0x201E6A4. `measure(w*, h*, fmt, ...)` 0x201E8B0. 14 call sites draw all text (`tools/debug/drawlog.lua`
  logs each as `DRAW caller layer x,y WxH frame bytes`).
- Patched: ASCII advances by the width in the font's spare byte (draw, measure, window sizing and centring); digits and
  0x20 stay 6 px for number columns; our space is 0x7F, 4 px (`insert.to_game`); a line may end on the window's edge.
- Text wider than its window doesn't stop at the edge: dungeon messages wrap at a space, elsewhere glyphs are dropped, and
  one cut by the edge reappears at the left. The width gate must stay green.
- Windows: `new(w)` 0x20206A4, `pos` 0x2020814, `size` 0x202085C (negative = n x 12 / n x 16 px), `org` 0x20208F8,
  `text(w, fmt, ...)` 0x2020AD8, `item(w, row, fmt, ...)` 0x2020BEC, `draw(w)` 0x2020D00. Boxes that fit themselves to
  the text: 0x203B164, 0x203B170, 0x203B17C, 0x203B250, button 0x203B2F4.
- Story: `show_line(str)` 0x20E5AC4; `set_choice(n, str)` 0x20E639C; `chosen_is(str)` 0x20E64E0 compares the picked
  choice with str **by content, over str's length**: a choice and its copy need the same English, and no choice may start
  with the whole text of another one of its question. The gate checks the first rule.

## Boxes (`docs/boxes.tsv`, `tools/text_groups.tsv`, `tools/boxgate.py`)
- 48 groups; the px are the window less the text's x. Each full-width line was drawn to its last character in game, except
  `item_effect`, `verb`, `save_warning`, `w120`, `effect_icon`, `keyboard`, `key_ok`, `button`, `w196` (window size and
  shot only, or before the edge fix).
- `voice` lines go through the dungeon message function (0x20854B0, 0x209503C, 0x20A4CE8): read from code, not seen in play.
- Item effects: pointers 0x19E8EC-0x19EAB8 = text, 0x19EAB8-0x19EC84 = coloured tag (1-3 kanji, 36 px).
- `debug` strings are leftover debug menus.

## Room for longer text
- Freed Japanese is reused first. Overlays may grow 0x4000 past 0x2284760 (end of the largest); ARM9 text that no longer
  fits goes into an autoload block at 0x2288760 (up to 0x10000) and the arena start moves past it.
- Lowest free heap seen: 0x4C948 bytes. CITR/CAMPDATA and the ROM can grow.

## English on top of the engine (phase 6)
- Units (`tools/units.py`): the pages of one box are one unit in the batches; `script/*.json` holds the box's English as
  `text` on its first entry and the wrapped lines as `en`. A line the compiler shares between boxes, or one drawn beside
  a variable, is a unit of its own with `row` (1/2) and `with` (what stands beside it).
- Story calls: page wait 0x20E5B14, close 0x20E5B20, speaker without a face 0x20E5B2C, speaker with a face 0x20E5B38,
  portrait by number (phone calls) 0x20E5B4C; `%s` slot n is the 64 bytes at `0x20733E0(n)`.
- Menu windows grow to their longest line when first drawn (`tools/asm/fit.s`, called from `draw(w)` 0x2020D00): window
  struct 0x1CC bytes at `*(0x21D0ED4) + 4`: +4 layer, +0xA item count, +0x14 x, +0x16 y, +0x18 w, +0x1A h, +0x30 items
  of 0x2D8 bytes (+0 texts, +8 x/y pairs, +0x20 string pointers).
- Kotodama tags on gear: slots cost = the Japanese length (a rule, table built in `engine.tag_code`), block width = the
  English text (`tools/asm/tags.s`). shortcut: tags past x 220 aren't drawn.
- Word puzzles: `tools/gfx_lips.py` (set record 0xEC bytes at 0x2157C0C: characters +0x18, then 8 floats each of scale x,
  scale y, turn, turn, x, y), start 0x20E6434(set), taps in order 0x2028500, live preview 0x2028438.
- Each line of a multi-line unit is printf'd on its own: its English takes the same `%s` / `%d` as its Japanese.
- A `%s` is checked at the longest value of what fills it (`boxgate.VARS`); menu windows may grow to 232 px.
- Item records (56 bytes, 0x19A900-0x19F140) start `[reading][name]`; 18 point both at one string, insert splits them.
- Never write a bare `%` in English: most strings go through printf (`batches.py check` flags it).
