"""Graphics text: the game's CLUT/CMAP/CHAR picture files <-> images, lettering, and the list of redrawn files.

    python -X utf8 tools/gfx.py [GROUP ..]     draw the groups (default: all) to work/gfx/en/<group>.png, original | English

Each group is tools/gfx_<group>.py with edits(read) -> {file: bytes}. A file is a ROM path ("cinema/x.bin") or a CPK id
(int); read(file) gives the original bytes. Everything is drawn at build time from the dump: no game art in the repo.
"""
import functools
import importlib
import re
import struct
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
GROUPS = ["banners", "titles", "eyecatch", "strips", "lips", "chapters", "endings", "credits", "misc"]
KEY = 0x03E0  # colour 0 of every palette: transparent
# fonts/<file>, size at which one font pixel is one screen pixel
BIG, SMALL = ("Jersey10-Regular.ttf", 1400 / 75), ("Tiny5.ttf", 8)


# ---- picture files: CLUT (palette), optional CMAP (tile numbers), CHAR (tiles), END ----

def chunks(b):
    """{tag: (offset of the chunk, data)}; a chunk is [tag][u32 info][data]."""
    out, at = {}, 0
    while (tag := b[at:at + 4]) in (b"CLUT", b"CMAP", b"CHAR"):
        info = struct.unpack_from("<I", b, at + 4)[0]
        size = 512 if tag == b"CLUT" and info >> 4 == 8 else 32
        if tag == b"CMAP":
            size = b.index(b"CHAR", at + 8) - at - 8
        elif tag == b"CHAR":
            size = (info >> 3) * 32
        out[tag] = at, b[at + 8:at + 8 + size]
        at += 8 + size
    assert b[at:at + 4] == b"END ", (hex(at), b[at:at + 8])
    return out


def rgb(raw):
    return [tuple((v >> s & 31) * 255 // 31 for s in (0, 5, 10)) for (v,) in struct.iter_unpack("<H", raw)]


def picture(b, cols):
    """The picture as the screen shows it, `cols` tiles wide."""
    c = chunks(b)
    pal, data = rgb(c[b"CLUT"][1]), c[b"CHAR"][1]
    size = 64 if len(pal) > 16 else 32
    cells = [v for (v,) in struct.iter_unpack("<H", c[b"CMAP"][1])] if b"CMAP" in c else range(len(data) // size)
    im = Image.new("RGB", (cols * 8, -(-len(cells) // cols) * 8))
    for i, v in enumerate(cells):
        t = data[(v & 1023) * size:(v & 1023) * size + size]
        t = t if size == 64 else bytes(x for q in t for x in (q & 15, q >> 4))
        tile = Image.new("RGB", (8, 8))
        tile.putdata([pal[x] for x in t])
        if v >> 10 & 1:
            tile = tile.transpose(Image.FLIP_LEFT_RIGHT)
        if v >> 11 & 1:
            tile = tile.transpose(Image.FLIP_TOP_BOTTOM)
        im.paste(tile, (i % cols * 8, i // cols * 8))
    return im


def put_picture(b, im):
    """The file with the opaque picture `im` in it: same tile count, new palette (colour 0 stays the key)."""
    c = chunks(b)
    assert len(c[b"CLUT"][1]) == 512
    q = im.quantize(255, dither=Image.NONE)
    pal = q.getpalette()[:255 * 3]
    pal += [0] * (255 * 3 - len(pal))
    clut = struct.pack("<256H", KEY, *((pal[i] >> 3) | (pal[i + 1] >> 3) << 5 | (pal[i + 2] >> 3) << 10
                                       for i in range(0, 255 * 3, 3)))
    px, cols = q.load(), im.width // 8
    tiles = [bytes(px[x * 8 + i % 8, y * 8 + i // 8] + 1 for i in range(64)) for y in range(im.height // 8) for x in range(cols)]
    room = len(c[b"CHAR"][1]) // 64
    unique = tiles if len(tiles) <= room else list(dict.fromkeys(tiles))
    assert len(unique) <= room, f"{len(unique)} tiles, room for {room}"
    out = bytearray(b)
    at = c[b"CLUT"][0] + 8
    out[at:at + 512] = clut
    if b"CMAP" in c:
        num = {t: i for i, t in enumerate(unique)} if unique is not tiles else None
        at = c[b"CMAP"][0] + 8
        struct.pack_into(f"<{len(tiles)}H", out, at, *(num[t] if num else i for i, t in enumerate(tiles)))
    at = c[b"CHAR"][0] + 8
    out[at:at + room * 64] = b"".join(unique).ljust(room * 64, b"\0")
    return bytes(out)


# ---- sprite sets: NCER (cells) + NCGR (tiles) + NCLR (palette), as three files or inside one CPK container ----

SIZES = [[(8, 8), (16, 16), (32, 32), (64, 64)], [(16, 8), (32, 8), (32, 16), (64, 32)], [(8, 16), (8, 32), (16, 32), (32, 64)]]


class Cells:
    """Cells of a sprite set. image(c) is RGBA; put(c, im) writes an image of the same size back into the tiles.
    `bank` picks another 16-colour palette row than the one in the cell. result() is the new tile file (or container)."""

    def __init__(self, ncer, ncgr=None, nclr=None, at=(0, 0, 0)):
        e, g, l = ncer, ncer if ncgr is None else ncgr, ncer if nclr is None else nclr
        self.g = bytearray(g)
        self.pal = rgb(l[at[2] + 0x28:at[2] + struct.unpack_from("<I", l, at[2] + 8)[0]][:512])
        h = g.index(b"RAHC", at[1])
        self.bpp = 4 if struct.unpack_from("<I", g, h + 12)[0] == 3 else 8
        size, off = struct.unpack_from("<II", g, h + 24)
        self.data, self.size = h + 8 + off, size
        k = e.index(b"KBEC", at[0])
        n, attrs, coff, mapping = struct.unpack_from("<HHII", e, k + 8)
        base, rec = k + 8 + coff, 16 if attrs & 1 else 8
        self.cells = []
        for c in range(n):
            count, _, o = struct.unpack_from("<HHI", e, base + c * rec)
            objs = []
            for i in range(count):
                a0, a1, a2 = struct.unpack_from("<HHH", e, base + n * rec + o + i * 6)
                w, hh = SIZES[a0 >> 14 if a0 >> 14 < 3 else 0][a1 >> 14]
                objs.append(((a1 & 511) - (512 if a1 & 256 else 0), (a0 & 255) - (256 if a0 & 128 else 0), w, hh,
                             (a2 & 1023) * (32 << (mapping & 3)), a2 >> 12, a1 >> 12 & 1, a1 >> 13 & 1))
            self.cells.append(objs)

    def box(self, c):
        """(x0, y0, x1, y1) of the cell around its anchor."""
        o = self.cells[c] or [(0, 0, 0, 0)]  # some sets have empty cells
        return (min(q[0] for q in o), min(q[1] for q in o), max(q[0] + q[2] for q in o), max(q[1] + q[3] for q in o))

    def _pixels(self, c):
        """(x, y in the image, byte offset, nibble shift, bank), top sprite first."""
        x0, y0 = self.box(c)[:2]
        for x, y, w, h, start, bank, fx, fy in self.cells[c]:
            for py in range(h):
                for px in range(w):
                    i = (py // 8 * (w // 8) + px // 8) * 64 + py % 8 * 8 + px % 8
                    at = self.data + start + (i if self.bpp == 8 else i // 2)
                    yield (x - x0 + (w - 1 - px if fx else px), y - y0 + (h - 1 - py if fy else py), at,
                           0 if self.bpp == 8 else i % 2 * 4, bank)

    def _colours(self, bank):
        return self.pal if self.bpp == 8 else self.pal[bank * 16:bank * 16 + 16]

    def image(self, c, bank=None):
        x0, y0, x1, y1 = self.box(c)
        im = Image.new("RGBA", (x1 - x0, y1 - y0))
        q, done = im.load(), set()
        for x, y, at, shift, b in self._pixels(c):
            v = self.g[at] if self.bpp == 8 else self.g[at] >> shift & 15
            if v and (x, y) not in done:
                done.add((x, y))
                q[x, y] = (*self._colours(b if bank is None else bank)[v], 255)
        return im

    def put(self, c, im, bank=None):
        x0, y0, x1, y1 = self.box(c)
        assert im.size == (x1 - x0, y1 - y0), (im.size, x1 - x0, y1 - y0)
        q, done, near = im.convert("RGBA").load(), set(), {}
        for x, y, at, shift, b in self._pixels(c):
            colour, v = q[x, y], 0
            if colour[3] > 127 and (x, y) not in done:
                done.add((x, y))
                pal = self._colours(b if bank is None else bank)
                key = colour[:3], b
                if key not in near:
                    near[key] = min(range(1, len(pal)), key=lambda i: sum((m - n) ** 2 for m, n in zip(pal[i], colour)))
                v = near[key]
            self.g[at] = v if self.bpp == 8 else self.g[at] & 0xF0 >> shift | v << shift
        lost = sum(1 for x in range(im.width) for y in range(im.height) if q[x, y][3] > 127 and (x, y) not in done)
        assert not lost, f"cell {c}: {lost} px outside the sprites"

    def result(self):
        return bytes(self.g)


def sets(b):
    """The sprite sets of a CPK container as `at` triples for Cells(b, at=...)."""
    find = lambda tag: [m.start() for m in re.finditer(tag, b)]
    return list(zip(find(b"RECN"), find(b"RGCN"), find(b"RLCN")))


# ---- 3D textures: .ntft (pixels) + .ntfp (palette), format by palette size ----

def depth(pal):
    """Bits per pixel of a texture without alpha."""
    return 2 if len(pal) == 4 else 4 if len(pal) <= 16 else 8


def texture(ntft, ntfp, width):
    """RGBA image."""
    pal = rgb(ntfp)
    if len(pal) in (8, 32):  # A5I3, A3I5
        bits, top = (3, 31) if len(pal) == 8 else (5, 7)
        px = [(*pal[v & (1 << bits) - 1], (v >> bits) * 255 // top) for v in ntft]
    else:
        n = depth(pal)
        px = [(*pal[i], 255) if 0 < i < len(pal) else (0, 0, 0, 0)
              for v in ntft for i in (v >> s & (1 << n) - 1 for s in range(0, 8, n))]
    im = Image.new("RGBA", (width, len(px) // width))
    im.putdata(px)
    return im


def put_texture(ntfp, im):
    """The .ntft bytes of an RGBA image in the texture's own palette."""
    pal, near = rgb(ntfp), {}
    alpha = len(pal) in (8, 32)
    out = []
    for r, g, b, a in im.convert("RGBA").getdata():
        if (r, g, b) not in near:
            near[r, g, b] = min(range(0 if alpha else 1, len(pal)), key=lambda i: sum((m - n) ** 2 for m, n in zip(pal[i], (r, g, b))))
        i = near[r, g, b]
        if alpha:
            bits, top = (3, 31) if len(pal) == 8 else (5, 7)
            out.append(i | round(a * top / 255) << bits)
        else:
            out.append(i if a > 127 else 0)
    n = 8 if alpha else depth(pal)
    per = 8 // n
    return bytes(sum(v << n * k for k, v in enumerate(out[i:i + per])) for i in range(0, len(out), per))


# ---- lettering ----

@functools.lru_cache(None)
def font(name_size):
    return ImageFont.truetype(str(ROOT / "fonts" / name_size[0]), name_size[1])


def mask(text, name_size):
    """1-bit ink of one line, cropped to its advance width; the rows are the same for every text of a font."""
    f = font(name_size)
    d = ImageDraw.Draw(Image.new("1", (1, 1)))
    d.fontmode = "1"
    top, bottom = d.textbbox((0, 0), "Hgi", font=f)[1::2]  # Tiny5's dots stand one row above its capitals
    im = Image.new("L", (max(1, round(d.textlength(text, font=f))), bottom - top))
    d = ImageDraw.Draw(im)
    d.fontmode = "1"
    d.text((0, -top), text, font=f, fill=255)
    return im


def tall_mask(text):
    """Tiny5 as high as Jersey 10 and narrower: the capitals' 5 rows doubled; the dot and tail rows stay single, so that
    all 12 rows and an outline fit a 14-row plate."""
    ink = mask(text, SMALL)
    w = ink.width
    im = Image.new("L", (w, 12))
    im.paste(ink.crop((0, 0, w, 1)), (0, 0))
    im.paste(ink.crop((0, 1, w, 6)).resize((w, 10), Image.NEAREST), (0, 1))
    im.paste(ink.crop((0, 6, w, 7)), (0, 11))
    return im


def letter(im, xy, ink, top, bottom, edge):
    """Paste the ink mask at xy: vertical blend from colour top to bottom, 1 px outline in edge."""
    big = Image.new("L", im.size)
    big.paste(ink, xy)
    im.paste(edge, mask=big.filter(ImageFilter.MaxFilter(3)))
    h = max(1, ink.height - 1)
    blend = Image.new("RGB", im.size)
    d = ImageDraw.Draw(blend)
    for y in range(ink.height):
        d.line([(0, xy[1] + y), (im.width, xy[1] + y)],
               fill=tuple(round(a + (b - a) * y / h) for a, b in zip(top, bottom)))
    im.paste(blend, mask=big)


def rows(tsv):
    """Rows of gfx/<tsv> without comments."""
    return [ln.split("\t") for ln in (ROOT / "gfx" / tsv).read_text(encoding="utf-8").splitlines() if ln and ln[0] != "#"]


# ---- all groups ----

def edits(read, groups=GROUPS):
    out = {}
    for g in groups:
        new = importlib.import_module(f"gfx_{g}").edits(read)
        assert not out.keys() & new.keys(), g
        out.update(new)
    return out


def unpacked(file):
    base = ROOT / "work/unpacked"
    return (base / f"cpk/{file:04}.bin" if isinstance(file, int) else base / "fs" / file).read_bytes()


def main():
    for g in sys.argv[1:] or GROUPS:
        mod = importlib.import_module(f"gfx_{g}")
        shots = [(mod.show(unpacked(f)), mod.show(b)) for f, b in mod.edits(unpacked).items()]
        w, h = max(a.width for a, _ in shots), max(a.height for a, _ in shots)
        per = max(1, 900 // (2 * w + 8))
        sheet = Image.new("RGB", (per * (2 * w + 8), -(-len(shots) // per) * (h + 2)), (90, 0, 90))
        for i, pair in enumerate(shots):
            for k, im in enumerate(pair):
                sheet.paste(im, (i % per * (2 * w + 8) + k * (w + 2), i // per * (h + 2)))
        out = ROOT / f"work/gfx/en/{g}.png"
        out.parent.mkdir(parents=True, exist_ok=True)
        sheet.save(out)
        print(g, len(shots), "files", out, sheet.size, ImageChops.difference(*shots[0]).getbbox())


if __name__ == "__main__":
    main()
