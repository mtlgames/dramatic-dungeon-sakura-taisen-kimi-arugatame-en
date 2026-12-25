"""Staff roll and cast (docs/re/graphics.md G8): CPK containers 1551 1554 (fixed overlays) and 1553 1556 1563 (rolls).

A roll is the container's pictures stacked into one 256 px wide column; lines cross the joins, so it is drawn whole and
cut up again. Palettes and tile counts stay; tiles are re-deduplicated with flips, as the originals are.
"""
import itertools
import re
import struct

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import gfx

ROLLS = {1553: 6, 1556: 4, 1563: 3}  # text pictures per container (1563 also has the SEGA card)
OVERLAYS = {1551: range(3, 9), 1554: range(11)}
KEY = (0, 255, 0)
WHITE, PINK = (255, 255, 255), (246, 205, 205)


def block(b, k):
    """Picture k of a container: palette, tile map, tiles. gfx.chunks can't read the 4bpp ones with an odd tile count."""
    at = [m.start() for m in re.finditer(b"CLUT", b)][k]
    cmap = b.index(b"CMAP", at)
    char = b.index(b"CHAR", cmap)
    pal = gfx.rgb(b[at + 8:cmap])
    bpp = 8 if len(pal) > 16 else 4
    n = (char - cmap - 8) // 2
    info = struct.unpack_from("<I", b, char + 4)[0]
    size = (info >> 4) * 64 if bpp == 8 else (info >> 3) * 32
    assert b[char + 8 + size:char + 12 + size] == b"END ", (k, hex(at))
    return pal, bpp, cmap + 8, list(struct.unpack_from(f"<{n}H", b, cmap + 8)), char + 8, size


def flips(t):
    rows = [t[i:i + 8] for i in range(0, 64, 8)]
    x = [r[::-1] for r in rows]
    return [b"".join(v) for v in (rows, x, rows[::-1], x[::-1])]


def read_picture(b, k, cols):
    pal, bpp, _, cells, at, _ = block(b, k)
    im = Image.new("RGB", (cols * 8, len(cells) // cols * 8))
    for i, v in enumerate(cells):
        t = b[at + (v & 1023) * bpp * 8:at + ((v & 1023) + 1) * bpp * 8]
        if bpp == 4:
            t = bytes(x for q in t for x in (q & 15, q >> 4))
        tile = Image.new("RGB", (8, 8))
        tile.putdata([pal[x] for x in flips(t)[v >> 10 & 3]])
        im.paste(tile, (i % cols * 8, i // cols * 8))
    return im


def write_picture(out, b, k, im):
    pal, bpp, cmap, cells, char, size = block(b, k)
    near, tiles, seen, new = {}, [], {}, []
    cols = im.width // 8
    px = im.load()
    for i in range(len(cells)):
        t = bytearray()
        for p in range(64):
            c = px[i % cols * 8 + p % 8, i // cols * 8 + p // 8]
            if c not in near:
                near[c] = min(range(len(pal)), key=lambda j: sum((m - n) ** 2 for m, n in zip(pal[j], c)))
            t.append(near[c])
        t = bytes(t)
        if t not in seen:
            for f, v in enumerate(flips(t)):
                seen.setdefault(v, len(tiles) | f << 10)
            tiles.append(t)
        new.append(seen[t])
    assert len(tiles) <= size // (bpp * 8), f"picture {k}: {len(tiles)} tiles, room for {size // (bpp * 8)}"
    if bpp == 4:
        tiles = [bytes(t[j] | t[j + 1] << 4 for j in range(0, 64, 2)) for t in tiles]
    struct.pack_into(f"<{len(new)}H", out, cmap, *new)
    out[char:char + size] = b"".join(tiles).ljust(size, b"\0")


def bands(im):
    """(top, bottom) of each line of text."""
    px = im.load()
    out, top = [], None
    for y in range(im.height + 1):
        on = y < im.height and any(px[x, y] != KEY and max(px[x, y]) > 100 for x in range(im.width))
        if on and top is None:
            top = y
        elif not on and top is not None:
            out.append((top, y))
            top = None
    return out


def small_mask(text):
    """gfx.mask(text, gfx.SMALL) with the row above the capitals kept: it crops the dot off Tiny5's i."""
    f = gfx.font(gfx.SMALL)
    top, bottom = f.getbbox("ig", mode="1")[1::2]
    im = Image.new("L", (max(1, round(f.getlength(text, mode="1"))), bottom - top))
    d = ImageDraw.Draw(im)
    d.fontmode = "1"
    d.text((0, -top), text, font=f, fill=255)
    return im


def place(im, top, en, layout):
    """[(x, y, ink, colour)] of one line's texts where its layout wants them."""
    out, end = [], 0
    for text, how in zip(en.split("|"), layout.split(), strict=True):
        how, _, at = how.partition("@")
        colour, small = PINK if "p" in how else WHITE, "s" in how
        how = how.rstrip("ps")
        ink = small_mask(text) if small else gfx.mask(text, gfx.BIG)
        n =int(how[1:]) if how[1:] else im.width // 2
        x = n if how[0] == "l" else n - ink.width if how[0] == "r" else n - ink.width // 2
        x = max(1, min(x, im.width - ink.width - 1))
        assert end <= x and ink.width <= im.width - 2, f"{text}: overlaps or too wide"
        end = x + ink.width + 2
        out.append((x, int(at) if at else top + 1 if small else max(0, top - 1), ink, colour))
    return out


def cleared(im, lines, bg):
    """(`im` without the lines that have English, [(top row, line)] of those)."""
    found = bands(im)
    assert len(found) == len(lines), (len(found), len(lines), lines[0])
    out, todo = im.copy(), []
    for (top, bottom), line in zip(found, lines):
        if line[0] != "=":  # the originals' own outline reaches a pixel or two past the bright rows
            out.paste(bg, (0, max(0, top - 2), im.width, min(im.height, bottom + 2)))
            todo.append((top, line))
    return out, todo


def draw_roll(im, lines, tight):
    """Each line of `im` in English; "=" keeps the original. `tight` moves lines onto the tile grid: fewer tiles."""
    out, todo = cleared(im, lines, (0, 0, 0))
    for top, (en, layout) in todo:
        for (x, y, ink, colour), how in zip(place(im, top, en, layout), layout.split()):
            if tight and "@" not in how:
                y = (top + 3) // 8 * 8 + (1 if "s" in how else 2)
            out.paste(colour, (x, y), ink)
    return out


def touched(texts, size):
    """How many tiles the outlined texts cover."""
    big = Image.new("L", size)
    for x, y, ink, _ in texts:
        big.paste(ink, (x, y))
    a = np.asarray(big.filter(ImageFilter.MaxFilter(3)))
    return int(a.reshape(size[1] // 8, 8, size[0] // 8, 8).any(axis=(1, 3)).sum())


def draw_overlay(im, lines, weight):
    """Each line in English with a 1 px outline, near its original place; the higher `weight`, the further it moves to
    save tiles. Outlines stay in the picture and 3 rows or more lie between two lines' ink; None if that can't be had."""
    out, todo = cleared(im, lines, KEY)
    low = 1
    for top, (en, layout) in todo:
        texts = place(im, top, en, layout)
        first = min(y + ink.getbbox()[1] for _, y, ink, _ in texts)
        last = max(y + ink.getbbox()[3] for _, y, ink, _ in texts)
        moves = [(dx, dy) for dx in range(-3, 4) for dy in range(-4, 5)
                 if first + dy >= low and last + dy <= im.height - 1
                 and all(1 <= x + dx <= im.width - ink.width - 1 for x, _, ink, _ in texts)]
        if not moves:
            return None
        moved = {m: [(x + m[0], y + m[1], ink, colour) for x, y, ink, colour in texts] for m in moves}
        best = min(moves, key=lambda m: weight * touched(moved[m], im.size) + 3 * abs(m[0]) + abs(m[1]))  # off centre shows
        for x, y, ink, colour in moved[best]:
            gfx.letter(out, (x, y), ink, colour, colour, (0, 0, 0))
        low = last + best[1] + 3
    return out


def table():
    rows = {}
    for source, _, en, layout in gfx.rows("credits.tsv"):
        rows.setdefault(source, []).append((en, layout))
    return rows


def roll(b, count):
    parts = [read_picture(b, k, 32) for k in range(count)]
    whole = Image.new("RGB", (256, sum(p.height for p in parts)))
    y = 0
    for p in parts:
        whole.paste(p, (0, y))
        y += p.height
    return whole, [p.height for p in parts]


def show(b):
    """The whole container's text, for the check sheet."""
    for file, count in ROLLS.items():
        if len(b) == len(gfx.unpacked(file)) and b[:32] == gfx.unpacked(file)[:32]:
            return roll(b, count)[0]
    ks = next(ks for f, ks in OVERLAYS.items() if b[:32] == gfx.unpacked(f)[:32])
    sheet = Image.new("RGB", (176, 66 * len(ks)), (90, 0, 90))
    for i, k in enumerate(ks):
        sheet.paste(read_picture(b, k, 22), (0, 66 * i))
    return sheet


def edits(read):
    rows, out = table(), {}
    for file, ks in OVERLAYS.items():
        b = read(file)
        new = bytearray(b)
        for k in ks:
            im, lines = read_picture(b, k, 22), rows[f"{file}:{k}"]
            small = [(en, " ".join(w.rstrip("s") + "s" for w in lay.split())) for en, lay in lines]
            # out of tiles: move the lines further; then the whole picture in the small font
            for rows_, weight in itertools.product((lines, small), (0, .1, .2, .5, 1, 2, 99)):
                drawn = draw_overlay(im, rows_, weight)
                try:
                    if drawn:
                        write_picture(new, b, k, drawn)
                        break
                except AssertionError:
                    pass
            else:
                raise AssertionError(f"{file}:{k}: no layout fits its tiles")
        out[file] = bytes(new)
    for file, count in ROLLS.items():
        b = read(file)
        whole, heights = roll(b, count)
        for tight in (False, True):
            drawn, new, y = draw_roll(whole, rows[str(file)], tight), bytearray(b), 0
            try:
                for k, h in enumerate(heights):
                    part = drawn.crop((0, y, 256, y + h))
                    if part.tobytes() != whole.crop((0, y, 256, y + h)).tobytes():  # leave untouched cards as they are
                        write_picture(new, b, k, part)
                    y += h
                break
            except AssertionError:
                if tight:
                    raise
        out[file] = bytes(new)
    assert all(len(v) == len(read(f)) for f, v in out.items())
    return out
