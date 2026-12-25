"""Top-screen panel titles: cinema/top_screen_title_<code>.bin, 96x16 (docs/re/graphics.md G2)."""
import statistics

from PIL import Image, ImageFilter

import gfx

W = 12  # tiles
ROWS = range(1, 14)  # the plate under the lettering; rows 0, 14 and 15 are its border
CLEAN = "03"  # "履　　歴": nothing between x 28 and 67, so its middle is bare plate


def name(code):
    return f"cinema/top_screen_title_{code}.bin"


def show(b):
    return gfx.picture(b, W)


def shape(clean):
    """(edge, middle) of CLEAN's bare plate per row and channel."""
    px = clean.load()
    return {(y, c): (px[0, y][c], px[48, y][c]) for y in ROWS for c in range(3)}


def plate(im, blank, clean):
    """`im` without its lettering: its own edge colour, rising to CLEAN's glow along the blank plate's curve."""
    px, b, k = im.load(), blank.load(), shape(clean)
    lo, hi = sum(b[0, 8]), sum(b[48, 8])
    curve = [(sum(b[x, 8]) - lo) / (hi - lo) for x in range(W * 8)]
    out = im.copy()
    for c in range(3):
        # how strong this plate's glow is next to CLEAN's: read on rows 1 and 13, which the letters barely reach
        ratio = statistics.median((px[x, y][c] - px[0, y][c]) / (k[y, c][1] - k[y, c][0])
                                  for y in (1, 13) for x in range(36, 60) if k[y, c][1] - k[y, c][0] > 20)
        for y in ROWS:
            edge = px[0, y][c]
            top = min(255, edge + max(0.0, ratio) * (k[y, c][1] - k[y, c][0]))
            for x in range(W * 8):
                p = list(out.getpixel((x, y)))
                p[c] = round(edge + (top - edge) * min(1.0, max(0.0, curve[x]) ** 0.8))
                out.putpixel((x, y), tuple(p))
    return out


def lettering(text):
    """Jersey 10 where it fits the plate, otherwise Tiny5 at double height (same height, narrower)."""
    ink = gfx.mask(text, gfx.BIG)
    if ink.width > W * 8 - 2:
        ink = gfx.mask(text, gfx.SMALL)
        ink = ink.resize((ink.width, ink.height * 2), Image.NEAREST)
    assert ink.width <= W * 8 - 2, f"too wide: {text}"
    return ink


def draw(old, bare, text):
    colours = [old.getpixel((x, y)) for y in range(4, 12) for x in range(30, 66)]  # where the plate is bright: dark = ink
    dark = sorted(colours, key=sum)[:20]
    ink_colour = tuple(round(statistics.median(p[c] for p in dark)) for c in range(3))
    ink = lettering(text)
    box = ink.getbbox()
    xy = ((W * 8 - ink.width) // 2, 8 - (box[1] + box[3]) // 2)
    new = bare.copy()
    big = Image.new("L", new.size)
    big.paste(ink, xy)
    halo = tuple(round(v + (255 - v) * 0.8) for v in bare.getpixel((24, 8)))
    glow = big.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(0.8))
    glow.paste(0, (0, 0, W * 8, 1))
    glow.paste(0, (0, 14, W * 8, 16))
    new.paste(halo, mask=glow.point(lambda v: v * 6 // 10))
    gfx.letter(new, xy, ink, ink_colour, ink_colour, halo)
    return new


def edits(read):
    blank, clean = show(read(name("00"))), show(read(name(CLEAN)))
    out = {}
    for code, _, en in gfx.rows("titles.tsv"):
        b = read(name(code))
        old = show(b)
        out[name(code)] = gfx.put_picture(b, draw(old, plate(old, blank, clean), en))
    return out
