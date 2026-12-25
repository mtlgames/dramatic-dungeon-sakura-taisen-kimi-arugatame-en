"""Graphics text: the game's CLUT/CMAP/CHAR picture files <-> images, lettering, and the list of redrawn files.

    python -X utf8 tools/gfx.py [GROUP ..]     draw the groups (default: all) to work/gfx/en/<group>.png, original | English

Each group is tools/gfx_<group>.py with edits(read) -> {file: bytes}. A file is a ROM path ("cinema/x.bin") or a CPK id
(int); read(file) gives the original bytes. Everything is drawn at build time from the dump: no game art in the repo.
"""
import functools
import importlib
import struct
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
GROUPS = ["banners"]
KEY = 0x03E0  # colour 0 of every palette: transparent
# fonts/<file>, size at which one font pixel is one screen pixel
BIG, SMALL = ("Jersey10-Regular.ttf", 1400 / 75), ("Tiny5.ttf", 8)


# ---- picture files: CLUT (palette), optional CMAP (tile numbers), CHAR (tiles), END ----

def chunks(b):
    """{tag: (offset of the chunk, data)}; a chunk is [tag][u32 info][data]."""
    out, at = {}, 0
    while (tag := b[at:at + 4]) in (b"CLUT", b"CMAP", b"CHAR"):
        info = struct.unpack_from("<I", b, at + 4)[0]
        size = {b"CLUT": 512 if info >> 4 == 8 else 32, b"CMAP": None, b"CHAR": (info >> 4) * (32 if len(out[b"CLUT"][1]) == 32 else 64)
                if b"CLUT" in out else 0}[tag]
        if size is None:
            size = b.index(b"CHAR", at + 8) - at - 8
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


# ---- lettering ----

@functools.lru_cache(None)
def font(name_size):
    return ImageFont.truetype(str(ROOT / "fonts" / name_size[0]), name_size[1])


def mask(text, name_size):
    """1-bit ink of one line, cropped to its advance width; the rows are the same for every text of a font."""
    f = font(name_size)
    d = ImageDraw.Draw(Image.new("1", (1, 1)))
    d.fontmode = "1"
    top, bottom = d.textbbox((0, 0), "Hg", font=f)[1::2]
    im = Image.new("L", (max(1, round(d.textlength(text, font=f))), bottom - top))
    d = ImageDraw.Draw(im)
    d.fontmode = "1"
    d.text((0, -top), text, font=f, fill=255)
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
