"""Button guide strips (docs/re/graphics.md G3): the sprite set cinema/top_change_txt.* and subStatus/top_change_txt.bin.

The sub screen file is a 16-colour CLUT and two 128x16 sprites of 4bpp tiles in 1D order, no map.
The drawn buttons at the left and the underline (rows 14, 15) stay; only the words are redrawn.
"""
from PIL import Image

import gfx

CELLS = [f"cinema/top_change_txt.{e}" for e in ("NCER", "NCGR", "NCLR")]
SUB = "subStatus/top_change_txt.bin"
FILL, SHADE, EDGE, LINE, LINE2 = 15, 13, 1, 15, 12  # palette numbers, the same in both files


def words(im, pal, x0, x, text, end=None):
    """Clear `im` right of x0 above the underline and write `text` from x, left of `end`."""
    end = end or im.width
    new = im.copy()
    new.paste((0, 0, 0, 0), (x0, 0, im.width, 14))
    for y, colour in ((14, LINE), (15, LINE2)):
        new.paste((*pal[colour], 255), (x0, y, im.width, y + 1))
    lines = text.split("|")
    for n, line in enumerate(lines):
        font, tall, y = (gfx.SMALL, 1, 1 + 7 * n) if len(lines) > 1 else (gfx.BIG, 1, 2)
        if len(lines) == 1 and x + gfx.mask(line, font).width >= end:
            font, tall = gfx.SMALL, 2  # Tiny5 at double height: as tall as Jersey 10, narrower
        ink = gfx.mask(line, font)
        ink = ink.resize((ink.width, ink.height * tall), Image.NEAREST)
        assert x + ink.width < end, f"too wide: {line}"
        top = gfx.mask("H", font).getbbox()[1] * tall  # y is where the capitals start
        gfx.letter(new, (x, y - top), ink, pal[FILL], pal[SHADE], pal[EDGE])
    return new


def sprite(data, pal, n):
    """RGBA of the 128x16 sprite n."""
    im = Image.new("RGBA", (128, 16))
    for t in range(32):
        raw = data[(n * 32 + t) * 32:(n * 32 + t + 1) * 32]
        tile = Image.new("RGBA", (8, 8))
        tile.putdata([(*pal[v], 255) if v else (0, 0, 0, 0) for q in raw for v in (q & 15, q >> 4)])
        im.paste(tile, (t % 16 * 8, t // 16 * 8))
    return im


def tiles(im, pal):
    """The 4bpp bytes of a 128x16 sprite."""
    px, out = im.load(), bytearray()
    for t in range(32):
        v = []
        for i in range(64):
            r, g, b, a = px[t % 16 * 8 + i % 8, t // 16 * 8 + i // 8]
            v.append(min(range(1, 16), key=lambda k: sum((m - n) ** 2 for m, n in zip(pal[k], (r, g, b)))) if a > 127 else 0)
        out += bytes(v[i] | v[i + 1] << 4 for i in range(0, 64, 2))
    return bytes(out)


def show(b):
    """Both kinds of file as pictures on grey (their colour 0 is transparent)."""
    if b[:4] == b"RGCN":
        s = gfx.Cells(gfx.unpacked(CELLS[0]), b, gfx.unpacked(CELLS[2]))
        ims = [s.image(c) for c in range(len(s.cells))]
    else:
        c = gfx.chunks(b)
        ims = [sprite(c[b"CHAR"][1], gfx.rgb(c[b"CLUT"][1]), n) for n in range(2)]
    out = Image.new("RGB", (128, 18 * len(ims)), (96, 96, 96))
    for i, im in enumerate(ims):
        out.paste(im, (0, i * 18), im)
    return out


def edits(read):
    en = {key: text for key, _, text in gfx.rows("strips.tsv")}
    files = [read(f) for f in CELLS]
    s = gfx.Cells(*files)
    for c in range(len(s.cells)):
        # right of the drawn buttons; cell 0's last two sprites (from x 96) share their tiles, so no letters there
        x0, x, end = (18, 20, 96) if c == 0 else (46, 48, None)
        new = words(s.image(c), s.pal[:16], x0, x, en[f"cell {c}"], end)
        s.put(c, new)
        back = s.image(c)
        assert back.getchannel("A").tobytes() == new.getchannel("A").point(lambda a: 255 if a > 127 else 0).tobytes(), \
            f"cell {c}: shared tiles changed the lettering"
    b = read(SUB)
    chunks = gfx.chunks(b)
    at, data = chunks[b"CHAR"]
    pal = gfx.rgb(chunks[b"CLUT"][1])
    new = b"".join(tiles(words(sprite(data, pal, n), pal, 46, 47, en[f"sub {n}"]), pal) for n in range(2))
    return {CELLS[1]: s.result(), SUB: b[:at + 8] + new + b[at + 8 + len(new):]}
