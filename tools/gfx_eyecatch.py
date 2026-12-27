"""Eyecatch place names: icat/eyecatch<code>.bin, 256x192 tile-mapped, one full palette per file (docs/re/graphics.md G4).

Only the pixels around the name change: the palette stays, new colours go to its nearest entries.
"""
import struct

import cv2
import numpy as np
from PIL import Image
from scipy import ndimage

import gfx

BOX = (0, 13, 122, 34)  # x0, y0, x1, y1: the light strip where the Japanese sits
ROOM = 149  # px: from x 2 to the save menu's frame at x 152


def name(code):
    return f"icat/eyecatch{code}.bin"


def show(b):
    return gfx.picture(b, 32)


def lettering(a):
    """Mask of the Japanese with its outline and shadow: dark or strongly coloured blobs on the light strip."""
    x0, y0, x1, y1 = BOX
    part = a[y0:y1, x0:x1]
    hsv = cv2.cvtColor(part, cv2.COLOR_RGB2HSV)
    luma = cv2.cvtColor(part, cv2.COLOR_RGB2GRAY).astype(int)
    around = cv2.medianBlur(part, 31)
    around = cv2.cvtColor(around, cv2.COLOR_RGB2GRAY).astype(int)
    ink = (np.abs(luma - around) > 35) | ((hsv[..., 1] > 110) & (luma < 190))
    labels, _ = ndimage.label(ink, np.ones((3, 3)))
    sizes = np.bincount(labels.ravel())
    ink &= sizes[labels] >= 12
    core = ink.copy()
    ink = ndimage.binary_fill_holes(ndimage.binary_closing(ink, np.ones((3, 3)), 2) | ink)
    ink = ndimage.binary_dilation(ink, np.ones((3, 3)), 2)
    mask = np.zeros(a.shape[:2], np.uint8)
    mask[y0:y1, x0:x1] = ink * 255
    return mask, part[core]


def colours(px):
    """(top, bottom, edge) of the original lettering."""
    px = px[np.argsort(px.sum(1))]
    n = len(px)
    edge = np.median(px[n // 20:n // 4], 0)
    fill = px[n * 2 // 5:n * 9 // 10]
    chroma = fill.max(1).astype(int) - fill.min(1)
    body = np.median(fill[chroma >= np.percentile(chroma, 65)], 0)
    top = body + (255 - body) * 0.6
    return tuple(tuple(int(v) for v in c) for c in (top, body, edge))


def draw(old, text):
    a = np.array(old)
    mask, px = lettering(a)
    filled = a.copy()
    y0, y1 = 12, BOX[3]  # the strip only: the darker art above and below it must not bleed in
    filled[y0:y1] = cv2.inpaint(a[y0:y1].copy(), mask[y0:y1].copy(), 4, cv2.INPAINT_TELEA)
    new = Image.fromarray(filled)
    ink = gfx.mask(text, gfx.BIG)
    while ink.width > ROOM:  # take a column out of the widest gap
        runs, n = ndimage.label(~np.array(ink).any(0))
        size = np.bincount(runs)[1:]
        a = np.array(ink)
        if n and size.max() > 3:  # a word space never drops under 3 columns
            cut = np.flatnonzero(runs == 1 + size.argmax())[0]
        else:  # then from the longest run of equal columns (a hyphen, the arm of an E): the letters keep their shape
            same, n = ndimage.label((a[:, 1:] == a[:, :-1]).all(0) & a[:, 1:].any(0))
            assert n, f"too wide: {text}"
            cut = np.flatnonzero(same == 1 + np.bincount(same)[1:].argmax())[0]
        ink = Image.fromarray(np.delete(a, cut, 1))
    box = ink.getbbox()
    xy = (min(max(6, 61 - ink.width // 2), 2 + ROOM - ink.width), 23 - (box[1] + box[3]) // 2)
    top, bottom, edge = colours(px)
    shade = Image.new("L", new.size)
    shade.paste(ink, (xy[0] + 2, xy[1] + 2))
    new.paste(tuple(v // 2 for v in edge), mask=shade.point(lambda v: v * 5 // 10))
    gfx.letter(new, xy, ink, top, bottom, edge)
    return new


def put(b, im):
    """The file with `im` in it: same palette, unchanged pixels keep their index, tiles shared where equal or mirrored."""
    c = gfx.chunks(b)
    pal = np.array(gfx.rgb(c[b"CLUT"][1]))
    data = np.frombuffer(c[b"CHAR"][1], np.uint8).reshape(-1, 8, 8)
    cells = struct.unpack("<768H", c[b"CMAP"][1][:1536])
    idx = np.zeros((192, 256), np.uint8)
    for i, v in enumerate(cells):
        t = data[v & 1023]
        t = t[:, ::-1] if v >> 10 & 1 else t
        t = t[::-1] if v >> 11 & 1 else t
        idx[i // 32 * 8:i // 32 * 8 + 8, i % 32 * 8:i % 32 * 8 + 8] = t
    new = np.array(im)
    for y, x in zip(*np.nonzero((new != np.array(show(b))).any(2))):
        idx[y, x] = 1 + ((pal[1:] - new[y, x].astype(int)) ** 2).sum(1).argmin()
    tiles, seen, cmap = [], {}, []
    for i in range(768):
        t = idx[i // 32 * 8:i // 32 * 8 + 8, i % 32 * 8:i % 32 * 8 + 8]
        v = seen.get(t.tobytes())
        if v is None:
            v = len(tiles)
            tiles.append(t.tobytes())
            for flip, u in enumerate((t, t[:, ::-1], t[::-1], t[::-1, ::-1])):
                seen.setdefault(u.tobytes(), v | flip << 10)
        cmap.append(v)
    room = len(data)
    if (over := len(tiles) - room) > 0:
        # a few tiles too many: give the closest look-alikes one tile (flat sky, nearly identical)
        assert over <= 24, f"{len(tiles)} tiles, room for {room}"
        rgb = pal[np.frombuffer(b"".join(tiles), np.uint8)].reshape(len(tiles), -1).astype(np.float32)
        sq = (rgb ** 2).sum(1)
        far = sq[:, None] + sq[None, :] - 2 * rgb @ rgb.T
        far[np.tril_indices(len(tiles))] = np.inf
        same = {}
        for _ in range(over):
            keep, drop = np.unravel_index(far.argmin(), far.shape)
            same[drop] = keep
            assert far[keep, drop] < 64 * 3 * 24 ** 2, "no look-alike tiles to share"
            far[drop, :] = far[:, drop] = np.inf
        left = [t for t in range(len(tiles)) if t not in same]
        number = {t: n for n, t in enumerate(left)}
        cmap = [number[same.get(v & 1023, v & 1023)] | v & 0xC00 for v in cmap]
        tiles = [tiles[t] for t in left]
    out = bytearray(b)
    struct.pack_into("<768H", out, c[b"CMAP"][0] + 8, *cmap)
    at = c[b"CHAR"][0] + 8
    out[at:at + room * 64] = b"".join(tiles).ljust(room * 64, b"\0")
    return bytes(out)


def edits(read):
    out = {}
    for code, _, en in gfx.rows("eyecatch.tsv"):
        b = read(name(code))
        out[name(code)] = put(b, draw(show(b), en))
    return out
