"""Word puzzles (LIPS): letter tiles lips/lips01_<set>_00 and the routine that builds the word (docs/re/graphics.md G10).

The game adds one 2-byte character per tapped tile and compares the word with strings in the script. word_code() replaces
that loop: each tile adds a whole English chunk from gfx/lips.tsv.
"""
import functools
import struct

from PIL import Image, ImageFilter

import engine
import gfx
import insert

SETS = 8
RECORDS = 0x2157C0C  # one of 0xEC bytes per set
INK_EDGE = [(1, 13), (8, 15), (17, 21), (31, 23)]  # palette indices: black and grey tile, then the same in the red palette
SLOT = 0x20733E0  # string slot n of the "%s" in dialogue, 64 bytes
SITE = 0x20E648A, bytes.fromhex("3006000e42f757f80022002c0cdd06a901ab0d686d1e07d06d00455f521c091d1d809b1ca242f4db"
                                "0023c45e500001a90c52501c40000b52181c8cf774ff")
# word(set, order): out = slot 0; for each tapped tile until 0 or 1 (= the end tile): copy its text, without the space
# (7F) in first place; then the end tile's character. The literal after it is the table: 8 text pointers per set.
WORD = "f0b50c1c40010f4d2d18002000f018f8061c071c08cc013b0edd9b00e958be4203d10a787f2a00d101310a78002af1d0327001310136f8e7" \
       "29680a78327000227270f0bd"
# The line that shows the taps while the player builds the word: tools/asm/preview.s
PREVIEW = ("15490e601549084770b588b0041c0d1c00a800212022043a8150fcd100f0f0ff0d48006800a901f0ebff002002f0e8ff00ae02ce012908d0"
           "0029fad1021c117801320029fbd1023a1170021c201c291c03f0d6ff08b070bd")
ORDER, FRAME, TEXT = 0x2028500, 0x202828C, 0x2020AD8  # order of the taps, one frame of the puzzle, text(window, format, ...)
LOOP, LINE = 0x20E645C, 0x2028438  # the calls of FRAME and of TEXT
MOVED = {(3, 3): (30.0, 40.0), (4, 3): (64.0, 8.0)}  # (set, tile): x, y; tiles that would lie on another one


@functools.lru_cache(maxsize=1)
def table():
    """({(set, tile): (jp, text, picture)}, {jp answer: English})"""
    rows = gfx.rows("lips.tsv")
    return ({(int(r[0]), int(r[1])): tuple(r[2:]) for r in rows if r[0] != "="}, {r[1]: r[2] for r in rows if r[0] == "="})


def build(texts):
    """The word the routine makes of these tile texts."""
    return "".join(texts).lstrip(" ")


def word_code(base, arm9):
    """(code and data to load at base, [(address, old, new)]); arm9 = the original image."""
    tiles, _ = table()
    code = bytearray.fromhex(WORD)
    code[12:16] = engine.bl(base + 12, SLOT)
    ptrs, text = bytearray(), bytearray()
    at = base + len(code) + 4
    for s in range(SETS):
        have = [tiles.get((s, n), ("", "", ""))[1] for n in range(8)]
        assert len(build(have[1:])) < 62, s
        for t in have:
            ptrs += struct.pack("<I", at + SETS * 32 + len(text))
            text += insert.to_game(t) + b"\0"
    call = bytes.fromhex("301c06a9") + engine.bl(SITE[0] + 4, base)
    n = len(SITE[1]) - len(call) - 2
    call += struct.pack("<H", 0xE000 | n - 2 >> 1 & 0x7FF) + bytes(n)
    blob = bytes(code) + struct.pack("<I", at) + bytes(ptrs) + bytes(text)
    blob = blob.ljust(len(blob) + 3 & ~3, b"\0")
    here = base + len(blob)
    line = bytearray.fromhex(PREVIEW)
    for o, target in ((0x1C, ORDER), (0x26, base), (0x2C, SLOT), (0x50, TEXT)):
        line[o:o + 4] = engine.bl(here + o, target)
    note = here + len(line) + (-len(line) % 4) + 8
    line = line.ljust(note - 8 - here, b"\0") + struct.pack("<3I", note, FRAME + 1, 0)
    patches = [(SITE[0], SITE[1], call), (LOOP, engine.bl(LOOP, FRAME), engine.bl(LOOP, here)),
               (LINE, engine.bl(LINE, TEXT), engine.bl(LINE, here + 8))]
    return blob + bytes(line), patches + poses(arm9)


def poses(arm9):
    """Patches: tiles the game draws below full size (one is on its side too) can't be read with several letters on them."""
    out = []
    for s in range(SETS):
        at = RECORDS + s * 0xEC + 0x2C  # floats [8 tiles] each: scale x, scale y, turn, turn, x, y
        rec = struct.unpack_from("<48f", arm9, at - 0x2000000)
        for n in range(1, 8):
            for k in (n, 8 + n):
                if 0 < rec[k] < 1:
                    out.append((at + 4 * k, struct.pack("<f", rec[k]), struct.pack("<f", 1)))
            for k in (16 + n, 24 + n):
                if -100 < rec[k] < -1:
                    out.append((at + 4 * k, struct.pack("<f", rec[k]), struct.pack("<f", -0.2)))
            if (s, n) in MOVED:
                out += [(at + 4 * k, struct.pack("<f", rec[k]), struct.pack("<f", v))
                        for k, v in zip((32 + n, 40 + n), MOVED[s, n])]
    return out


def files(s):
    return [f"lips/lips01_{s:02}_00.{e}" for e in ("NCER", "NCGR", "NCLR")]


def tile(text):
    """Ink of one tile, 14x14 at most: one line tall, two lines small."""
    lines = text.split("|")
    big = gfx.mask(lines[0], gfx.BIG)
    if len(lines) == 1 and big.width <= 14:
        return big
    inks = [gfx.mask(t, gfx.SMALL) for t in lines]
    inks = [i.crop(i.getbbox()) for i in inks]  # capitals only: 5 rows
    if len(lines) == 1:  # small letters at double height
        inks = [inks[0].resize((inks[0].width, 10), Image.NEAREST)]
    out = Image.new("L", (max(i.width for i in inks), sum(i.height for i in inks) + 2 * (len(inks) - 1)))
    y = 0
    for i in inks:
        out.paste(i, ((out.width - i.width) // 2, y))
        y += i.height + 2
    assert out.width <= 16, (text, out.width)
    return out


def edits(read):
    tiles, _ = table()
    out = {}
    for s in range(SETS):
        cells = gfx.Cells(*(read(f) for f in files(s)))
        for c, objs in enumerate(cells.cells):
            t = tiles.get((s, c % 16 // 2))
            if not objs or not t or c % 16 < 2:  # the end tile, ! or ?, stays
                continue
            ink, edge = (cells.pal[i] for i in INK_EDGE[c // 16 * 2 + c % 2])
            letters = tile(t[2])
            mask = Image.new("L", (16, 16))
            mask.paste(letters, ((16 - letters.width + 1) // 2, (16 - letters.height) // 2))
            new = Image.new("RGBA", (16, 16))
            new.paste(edge, mask=mask.filter(ImageFilter.MaxFilter(3)))
            new.paste(ink, mask=mask)
            cells.put(c, new)
        out[files(s)[1]] = cells.result()
    return out


def show(b):
    """All tiles of a set (the pictures are the same size in every file, so any set's cells and palette will do)."""
    s = next(s for s in range(SETS) if len(gfx.unpacked(files(s)[1])) == len(b))
    ncer, _, nclr = (gfx.unpacked(f) for f in files(s))
    cells = gfx.Cells(ncer, b, nclr)
    im = Image.new("RGB", (8 * 36, 36), (90, 0, 90))
    for c, objs in enumerate(cells.cells):
        if objs:
            t = cells.image(c)
            im.paste(t, (c % 16 * 18, c // 16 * 18), t)
    return im
