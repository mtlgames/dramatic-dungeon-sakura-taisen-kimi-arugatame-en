"""Chapter cards (CPK 1379-1382, copies inside containers 1540/1542/1544) and the end card (CPK 1418), 256x192."""
import colorsys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy import ndimage

import gfx

COLS = 32
S = 4  # supersampling of the lettering
ITALIC, UPRIGHT = "DMSerifDisplay-Italic.ttf", "DMSerifDisplay-Regular.ttf"
# boxes of the two Japanese lines (label, title)
CARD = [(70, 38, 186, 80), (0, 84, 256, 144)]
END = [(38, 56, 220, 134)]

# id: (which pixels are Japanese ink (h, s, v arrays in 0..1), mask growth, top, bottom, glow, glow px, edge)
STYLE = {
    1379: (lambda h, s, v: (h > 0.05) & (h < 0.18) & (s > 0.35), 6, (255, 232, 110), (165, 105, 5), (255, 255, 240), 3, None),
    1380: (lambda h, s, v: (h > 0.57) & (h < 0.72) & (s > 0.6), 6,(8, 30, 120), (40, 110, 220), (255, 255, 255), 3, None),
    1381: (lambda h, s, v: (h > 0.07) & (h < 0.2) & (s > 0.12) & (v > 0.5), 6,(255, 250, 185), (240, 195, 40),
           (170, 160, 130), 2, (90, 80, 60)),
    1382: (lambda h, s, v: (h > 0.55) & (h < 0.75) & (s > 0.5), 6, (240, 253, 255), (135, 195, 245), (45, 55, 170), 3, None),
    1418: (lambda h, s, v: ((v > 0.86) & (h < 0.17)) | ((v < 0.45) & (s > 0.6)), 5, (255, 252, 232), (236, 196, 105),
           (255, 250, 235), 3, (72, 26, 10)),
}


COPIES = {}  # container size -> offset of its card, filled by edits() for show()


def show(b):
    if b[:4] == b"CLUT":
        return gfx.picture(b, COLS)
    at = COPIES[len(b)]
    if b[at:at + 4] == b"CLUT":
        return gfx.picture(b[at:], COLS)
    return gfx.Cells(b, at=next(s for s in gfx.sets(b) if s[0] == at)).image(0).convert("RGB")


def erase(im, boxes, ink, grow):
    """The card without its lettering: ink pixels in the boxes, holes filled, grown over the glow, then inpainted."""
    a = np.array(im)
    hsv = np.array(im.convert("HSV")) / 255
    found = ink(hsv[..., 0], hsv[..., 1], hsv[..., 2])
    mask = np.zeros(found.shape, bool)
    for x0, y0, x1, y1 in boxes:
        part = ndimage.binary_closing(np.pad(found[y0:y1, x0:x1], 4), iterations=2)
        mask[y0:y1, x0:x1] = ndimage.binary_fill_holes(part)[4:-4, 4:-4]
    for x0, y0, x1, y1 in boxes:  # fill each column of a line, so pale strokes between detected ones go too
        part = mask[y0:y1, x0:x1]
        part |= np.maximum.accumulate(part, 0) & np.maximum.accumulate(part[::-1], 0)[::-1]
    if boxes is CARD:  # the thin numeral (二, 三) is mostly highlight and slips past the colour test
        mask[46:68, 106:140] = True
    mask = ndimage.binary_dilation(mask, iterations=grow)
    return Image.fromarray(cv2.inpaint(a, mask.astype(np.uint8) * 255, 5, cv2.INPAINT_TELEA))


def line(im, text, cy, size, path, top, bottom, glow, width, edge):
    """One centred line, `size` px, never wider than the screen."""
    while True:
        f = ImageFont.truetype(str(gfx.ROOT / "fonts" / path), size * S)
        x0, y0, x1, y1 = f.getbbox(text)
        if x1 - x0 <= 240 * S:
            break
        size -= 1
    assert size >= 18, f"too long: {text}"
    ink = Image.new("L", (im.width * S, im.height * S))
    cap = f.getbbox("H")
    at = ((ink.width - (x1 - x0)) // 2 - x0, cy * S - (cap[1] + cap[3]) // 2)
    ImageDraw.Draw(ink).text(at, text, font=f, fill=255)

    def grown(px):
        return Image.fromarray(cv2.dilate(np.array(ink), np.ones((2 * px * S + 1,) * 2, np.uint8)))

    halo = grown(width + (1 if edge else 0)).resize(im.size, Image.LANCZOS).filter(ImageFilter.GaussianBlur(1.3))
    im.paste(glow, mask=halo.point(lambda v: min(255, v * 3 // 2)))
    if edge:
        im.paste(edge, mask=grown(1).resize(im.size, Image.LANCZOS))
    ys = np.clip((np.arange(im.height) - (cy - size * 0.36)) / (size * 0.72), 0, 1)[:, None]
    blend = np.array(top) + (np.array(bottom) - np.array(top)) * ys
    blend = Image.fromarray(np.repeat(blend[:, None, :], im.width, 1).astype(np.uint8))
    im.paste(blend, mask=ink.resize(im.size, Image.LANCZOS))


def draw(n, old, text, read):
    ink, grow, top, bottom, glow, width, edge = STYLE[n]
    im = erase(old, END if n == 1418 else CARD, ink, grow)
    if n == 1418:
        im = theatre(im, old, read)
    look = (top, bottom, glow, width, edge)
    lines = text.split("|")
    if n == 1418:
        line(im, text, 95, 58, UPRIGHT, *look)
        return im
    label, title = lines[0], lines[1:]
    two = len(title) == 2
    line(im, label, 48 if two else 58, 27, ITALIC, *look)
    for t, cy in zip(title, (92, 126) if two else (117,)):
        line(im, t, cy, 32, ITALIC, *look)
    return im


def fit(im, old):
    """The end card has room for fewer tiles than the screen has: repeat the nearest tile until it fits."""
    room = len(gfx.chunks(old)[b"CHAR"][1]) // 64
    t = np.array(im).reshape(24, 8, 32, 8, 3).swapaxes(1, 2).reshape(768, 192).astype(int)
    spare = 768 - room - (768 - len(np.unique(t, axis=0)))
    if spare <= 0:
        return im
    for _ in range(spare):
        u, first = np.unique(t, axis=0, return_index=True)
        d = ((u[:, None] - u[None]) ** 2).sum(2)
        np.fill_diagonal(d, d.max() + 1)
        a, b = np.unravel_index(d.argmin(), d.shape)
        t[(t == u[b]).all(1)] = u[a]
    return Image.fromarray(t.reshape(24, 32, 8, 8, 3).swapaxes(1, 2).reshape(192, 256, 3).astype(np.uint8))


def theatre(im, old, read):
    """The end card's lower half is a sepia crop of the theatre background (CPK 1232): put its real pixels back."""
    a, o = np.array(im), np.array(old)
    bg = np.array(gfx.picture(read(1232), COLS))
    zoom = 1.01  # measured: the crop is 1% smaller than the background
    part = cv2.resize(cv2.cvtColor(o[140:186, 8:248], cv2.COLOR_RGB2GRAY), None, fx=zoom, fy=zoom)
    _, score, _, (x, y) = cv2.minMaxLoc(cv2.matchTemplate(cv2.cvtColor(bg, cv2.COLOR_RGB2GRAY), part, cv2.TM_CCOEFF_NORMED))
    warp = np.float32([[zoom, 0, x - 8 * zoom], [0, zoom, y - 140 * zoom]])
    moved = cv2.warpAffine(bg, warp, (256, 192), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP)
    ys, xs = np.mgrid[0:192, 0:256]
    there = (ys * zoom + warp[1, 2] >= 0) & (xs * zoom + warp[0, 2] >= 0)
    lost = (a.astype(int) != o).any(2)  # what erase() painted over
    known = there & ~lost & (ys > 110) & (ys < 186) & (xs > 8) & (xs < 248)
    terms = lambda p: np.c_[p / 255, (p / 255) ** 2, np.ones(len(p))]
    tone = np.linalg.lstsq(terms(moved[known]), o[known], rcond=None)[0]
    sepia = np.clip(terms(moved.reshape(-1, 3)) @ tone, 0, 255).reshape(a.shape)
    error = np.abs(sepia - o)[known].mean()
    assert score > 0.9 and error < 20, (score, error)  # wrong background or misaligned
    a[lost & there & (ys >= 108)] = sepia[lost & there & (ys >= 108)]
    return Image.fromarray(a)


def edits(read):
    out = {}
    for where, _, en in gfx.rows("chapters.tsv"):
        first, *copies = where.split("+")
        n = int(first)
        old = read(n)
        new = fit(draw(n, gfx.picture(old, COLS), en, read), old)  # put_picture asserts the tile room
        out[n] = gfx.put_picture(old, new)
        for c in copies:
            file, at = c.split("@")
            file, at = int(file), int(at, 16)
            box = bytearray(read(file))
            COPIES[len(box)] = at
            if box[at:at + 4] == b"CLUT":  # byte-identical copy of the picture
                assert box[at:at + len(old)] == old, c
                box[at:at + len(old)] = out[n]
            else:  # the same card as a one-cell sprite set
                which = [s for s in gfx.sets(bytes(box)) if s[0] == at]
                cells = gfx.Cells(bytes(box), at=which[0])
                assert cells.box(0) == (-128, -96, 128, 96), c
                cells.put(0, new.convert("RGBA"))
                box = bytearray(cells.result())
            assert len(box) == len(read(file))
            out[file] = bytes(box)
    return out
