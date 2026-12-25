"""Small graphics (docs/re/graphics.md G9, G12, G13): the stylus prompt, Yuri's effect, the money mark, the miss icon.

The captain's-order kanji (G11, icon/taicho and EF_STD_075) stay: they are emblems, the order names are text, and
neither the 32 px icons nor the 64 px effects have room for a word.
"""
from PIL import Image, ImageChops, ImageFilter

import gfx

NAVY, WHITE = (16, 16, 106), (255, 255, 255)
RED = [(139, 0, 0), (57, 0, 0), (213, 57, 57), (255, 115, 65)]  # the effect's palette: shade, outline, low, face
MONEY = (26, 40, 54, 68)  # the four colours of the mark in mainStatus
MISS = 33  # cell of icon/itemicon
# 7-row letters: the fonts have no size that fits these 16 px cells at the digits' height
GLYPHS = {"G": (".###.", "#...#", "#....", "#.###", "#...#", "#...#", ".###."),
          "M": ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
          "I": ("#", "#", "#", "#", "#", "#", "#"),
          "S": ("###", "#..", "#..", "###", "..#", "..#", "###")}


def bitmap(text):
    w = sum(len(GLYPHS[c][0]) + 1 for c in text) - 1
    im, x = Image.new("L", (w, 7)), 0
    for c in text:
        for y, row in enumerate(GLYPHS[c]):
            for i, v in enumerate(row):
                if v == "#":
                    im.putpixel((x + i, y), 255)
        x += len(GLYPHS[c][0]) + 1
    return im


def placed(size, ink, xy):
    big = Image.new("L", size)
    big.paste(ink, xy)
    return big


def stylus(b, text):
    """Cells 1 and 2 of CPK 1179: everything from y=3 down is the caption under the pen."""
    cells = gfx.Cells(b, at=gfx.sets(b)[0])
    ink = gfx.mask(text, gfx.BIG)
    for c in (1, 2):
        x0, y0, x1, y1 = cells.box(c)
        im = cells.image(c)
        im.paste((0, 0, 0, 0), (0, 3 - y0, im.width, im.height))
        assert ink.width + 6 <= im.width, text
        big = placed(im.size, ink, (-x0 - ink.width // 2, 10 - y0))
        for size, colour in ((7, WHITE), (5, NAVY), (1, WHITE)):
            im.paste((*colour, 255), mask=big.filter(ImageFilter.MaxFilter(size)) if size > 1 else big)
        cells.put(c, im)
    return cells.result()


def chunky(line):
    """BIG twice as tall and emboldened by 1 px: twice as wide wouldn't fit the 64 px texture."""
    glyphs = [gfx.mask(c, gfx.BIG) for c in line]
    out, x = Image.new("L", (sum(g.width + 1 for g in glyphs), glyphs[0].height)), 0
    for g in glyphs:
        for dx in (0, 1):
            out.paste(255, (x + dx, 0), g)
        x += g.width + 1
    out = out.crop((0, 0, out.width, out.getbbox()[3]))
    return out.resize((out.width, out.height * 2), Image.NEAREST)


def effect(ntft, pal, text):
    im = Image.new("RGBA", (64, 64))
    for line, y in zip(text.split("|"), (2, 25)):
        ink = chunky(line)
        assert ink.width <= 60 and y + 2 + ink.height <= 63, line
        face = placed(im.size, ink, ((64 - ink.width) // 2, y + 2))
        shade = ImageChops.lighter(face, ImageChops.offset(face, 1, -2))
        im.paste((*RED[1], 255), mask=shade.filter(ImageFilter.MaxFilter(3)))
        im.paste((*RED[0], 255), mask=shade)
        im.paste((*RED[3], 255), mask=face)
        low = ImageChops.subtract(face, ImageChops.offset(face, 0, -2))
        im.paste((*RED[2], 255), mask=low)
    out = gfx.put_texture(pal, im)
    assert len(out) == len(ntft)
    return out


def money(read, text):
    cells = gfx.Cells(read("mainStatus/Cell0.ncer"), read("mainStatus/Character0.ncgr"), read("mainStatus/Color0.nclr"))
    ink = bitmap(text)
    for c in MONEY:
        old = cells.image(c)
        edge, *_, fill = sorted((p for _, p in old.getcolors() if p[3]), key=lambda p: sum(p[:3]))
        im = Image.new("RGBA", old.size)
        big = placed(im.size, ink, (2, 8))  # the digits' baseline, centred where the kanji was
        im.paste(edge, mask=big.filter(ImageFilter.MaxFilter(3)))
        im.paste(fill, mask=big)
        cells.put(c, im)
    return cells.result()


def miss(read, text):
    cells = gfx.Cells(read("icon/itemicon.NCER"), read("icon/itemicon.NCGR"), read("icon/itemicon.NCLR"))
    old = cells.image(MISS)
    box, fill = [p for _, p in sorted(old.getcolors(), reverse=True) if p[3]][:2]
    x0, y0, x1, y1 = old.getbbox()
    ink = bitmap(text)
    assert ink.width <= old.width, text
    y = (y0 + y1 - ink.height) // 2
    im = Image.new("RGBA", old.size)
    im.paste(box, (0, y - 2, old.width, y + ink.height + 2))
    im.paste(fill, mask=placed(im.size, ink, ((old.width - ink.width) // 2, y)))
    cells.put(MISS, im)
    return cells.result()


def edits(read):
    en = {source: text for source, _, text in gfx.rows("misc.tsv")}
    yuri = "EF_CHR_028_yuri.ntft"
    out = {
        1179: stylus(read(1179), en["1179"]),
        yuri: effect(read(yuri), read(yuri[:-4] + "ntfp"), en[yuri]),
        "mainStatus/Character0.ncgr": money(read, en["mainStatus/Character0.ncgr"]),
        "icon/itemicon.NCGR": miss(read, en["icon/itemicon.NCGR"]),
    }
    assert all(len(v) == len(read(f)) for f, v in out.items())
    return out


def show(b):
    """The redrawn part of one of the four files, on magenta."""
    read = gfx.unpacked
    if len(b) == len(read(1179)) and b[:4] == read(1179)[:4]:
        cells = gfx.Cells(b, at=gfx.sets(b)[0])
        ims = [cells.image(1), cells.image(2)]
    elif len(b) == len(read("EF_CHR_028_yuri.ntft")):
        ims = [gfx.texture(b, read("EF_CHR_028_yuri.ntfp"), 64)]
    else:
        for e, g, l, ks in (("mainStatus/Cell0.ncer", "mainStatus/Character0.ncgr", "mainStatus/Color0.nclr", MONEY),
                            ("icon/itemicon.NCER", "icon/itemicon.NCGR", "icon/itemicon.NCLR", (MISS,))):
            if len(b) == len(read(g)):
                cells = gfx.Cells(read(e), b, read(l))
                ims = [cells.image(k) for k in ks]
    sheet = Image.new("RGBA", (sum(i.width + 4 for i in ims), max(i.height for i in ims)), (90, 0, 90, 255))
    x = 0
    for i in ims:
        sheet.alpha_composite(i, (x, 0))
        x += i.width + 4
    return sheet.convert("RGB")
