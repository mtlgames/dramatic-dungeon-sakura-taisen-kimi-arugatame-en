"""The characters' last lines: CPK 1559-1562, one 16 px high sprite cell per caption (one set each)."""
from PIL import Image

import gfx


def show(b):
    """All captions of one container, stacked."""
    cells = [gfx.Cells(b, at=at).image(0) for at in gfx.sets(b)]
    out = Image.new("RGB", (256, 18 * len(cells)), (90, 0, 90))
    for i, im in enumerate(cells):
        out.paste(im, (0, 18 * i), im)
    return out


def draw(old, text, room):
    """`text` in the caption's own box, centred where the Japanese sat (left of `room`): white letters, dark edge."""
    ink = gfx.mask(text, gfx.BIG)
    assert ink.width + 2 <= room, f"{text}: {ink.width + 2} px, room {room}"
    im = Image.new("RGB", old.size)
    xy = (min((old.width - ink.width) // 2, room - ink.width - 1), 2)
    gfx.letter(im, xy, ink, (255, 255, 255), (213, 205, 205), (41, 0, 8))
    alpha = Image.new("L", old.size)
    gfx.letter(alpha, xy, ink, (255,) * 3, (255,) * 3, 255)
    im.putalpha(alpha)
    return im


def edits(read):
    out = {}
    for where, _, en in gfx.rows("endings.tsv"):
        file, n = map(int, where.split(":"))
        b = out.get(file) or read(file)
        cells = gfx.Cells(b, at=gfx.sets(b)[n])
        # some sets end in a short sprite: the usable width is what the sprites cover on the top text rows
        room = 1 + max(x for x, y, *_ in cells._pixels(0) if y == 1)
        cells.put(0, draw(cells.image(0), en, room))  # put() asserts nothing falls outside the sprites
        out[file] = cells.result()
    for file, b in out.items():
        assert sum(r[0].startswith(f"{file}:") for r in gfx.rows("endings.tsv")) == len(gfx.sets(b)), file
    return out
