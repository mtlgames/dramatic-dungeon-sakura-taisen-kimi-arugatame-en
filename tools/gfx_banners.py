"""Location banners on the top screen: cinema/top_place_<code>.bin, 112x24 (docs/re/graphics.md G1)."""
import collections
import colorsys

from PIL import Image

import gfx

W = 14  # tiles
TEXT = 110  # px: the Japanese runs from edge to edge too


def show(b):
    return gfx.picture(b, W)


def plate(ims):
    """The empty wooden plate: the colour most banners share at each pixel; where they don't agree, the row's wood."""
    out = Image.new("RGB", ims[0].size)
    px, q = [i.load() for i in ims], out.load()
    for y in range(out.height):
        got = [collections.Counter(p[x, y] for p in px).most_common(1)[0] for x in range(out.width)]
        sure = [x for x in range(out.width) if got[x][1] >= len(ims) * 0.2]
        for x in range(out.width):
            q[x, y] = got[min(sure, key=lambda s: abs(s - x))][0] if sure else got[x][0]
    return out


def hue(im, wood):
    """The banner's lettering colour: the most common strong colour that isn't the plate's."""
    a, b = im.load(), wood.load()
    seen = collections.Counter()
    for y in range(8, 16):
        for x in range(im.width):
            h, s, v = colorsys.rgb_to_hsv(*(c / 255 for c in a[x, y]))
            if a[x, y] != b[x, y] and v > 0.45 and sum(abs(m - n) for m, n in zip(a[x, y], b[x, y])) > 90:
                seen[a[x, y]] += 1
    return seen.most_common(1)[0][0]


def draw(im, wood, text):
    new, colour = wood.copy(), hue(im, wood)
    light = tuple(round(255 - (255 - c) * 0.15) for c in colour)
    edge = tuple(round(c * 0.22) for c in colour)
    lines = text.split("|")
    if len(lines) == 1:
        ink = gfx.mask(lines[0], gfx.BIG)
        if ink.width > TEXT:  # too long for the big letters: two small lines
            lines = lines[0].rsplit(" ", 1)
        else:
            gfx.letter(new, ((new.width - ink.width) // 2, 3), ink, light, colour, edge)
            return new
    for n, line in enumerate(lines):
        ink = gfx.mask(line, gfx.SMALL)
        assert ink.width <= TEXT, line
        gfx.letter(new, ((new.width - ink.width) // 2, 2 + 8 * n), ink, light, light if n == 0 else colour, edge)
    return new


def edits(read):
    names = [(f"cinema/top_place_{code}.bin", en) for code, _, en in gfx.rows("banners.tsv")]
    ims = {f: show(read(f)) for f, _ in names}
    wood = plate(list(ims.values()))
    return {f: gfx.put_picture(read(f), draw(ims[f], wood, en)) for f, en in names}
