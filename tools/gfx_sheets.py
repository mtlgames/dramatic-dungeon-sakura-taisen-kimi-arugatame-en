"""Render every 2D/texture graphic of work/unpacked/fs to labelled PNG sheets (graphics-text survey).

usage: gfx_sheets.py [OUT]     -> OUT/<group>_NN.png (default work/gfx/sheets)
Formats: CLUT/CHAR .bin (8bpp, or 4bpp with a 16-colour CLUT; 32 tiles wide, a guess), NCGR+NCLR composed
through NCER cells, NTFT+NTFP textures (format from the palette size, width guessed).
"""
import collections
import re
import struct
import sys
from pathlib import Path

from PIL import Image, ImageDraw

FS = Path(__file__).resolve().parents[1] / "work" / "unpacked" / "fs"
BG = (90, 0, 90)


def bgr555(b):
    return [((v & 31) << 3, (v >> 5 & 31) << 3, (v >> 10 & 31) << 3)
            for (v,) in struct.iter_unpack("<H", b[:len(b) & ~1])]


def tile(data, n, bpp, pal, clear=True):
    size = 8 * bpp
    im = Image.new("RGB", (8, 8), BG)
    px = im.load()
    t = data[n * size:(n + 1) * size]
    for i in range(min(64, len(t) * 8 // bpp)):
        c = t[i] if bpp == 8 else t[i // 2] >> (4 * (i & 1)) & 15
        if (c or not clear) and c < len(pal):
            px[i % 8, i // 8] = pal[c]
    return im


def clut_bin(p):
    return clut_block(p.read_bytes())


def clut_block(b):
    at, end = b.find(b"CHAR"), b.find(b"END ")
    if b[:4] != b"CLUT" or at < 0:
        return None
    pal = bgr555(b[8:at])
    bpp = 4 if len(pal) <= 16 else 8
    data = b[at + 8:end if end > at else len(b)]
    n = len(data) // (8 * bpp)
    cols = 32 if n > 32 else max(n, 1)
    im = Image.new("RGB", (cols * 8, max(1, (n + cols - 1) // cols) * 8), BG)
    for i in range(n):
        im.paste(tile(data, i, bpp, pal, clear=False), (i % cols * 8, i // cols * 8))
    return im


SIZES = [[(8, 8), (16, 16), (32, 32), (64, 64)], [(16, 8), (32, 8), (32, 16), (64, 32)],
         [(8, 16), (8, 32), (16, 32), (32, 64)]]


def ncer_sheet(p):
    return cells_sheet(p.read_bytes(), p.with_suffix(".NCGR").read_bytes(), p.with_suffix(".NCLR").read_bytes())


def cells_sheet(e, g, nclr):
    """All cells of one NCER, side by side."""
    pal = bgr555(nclr[0x28:])
    h = g.find(b"RAHC")
    bpp = 4 if struct.unpack_from("<I", g, h + 12)[0] == 3 else 8
    size, off = struct.unpack_from("<II", g, h + 24)
    data = g[h + 8 + off:h + 8 + off + size]
    k = e.find(b"KBEC")
    ncells, attrs, coff, mapping = struct.unpack_from("<HHII", e, k + 8)
    base = k + 8 + coff
    rec = 16 if attrs & 1 else 8
    oams = base + ncells * rec
    cells = []
    for c in range(ncells):
        n, _, o = struct.unpack_from("<HHI", e, base + c * rec)
        objs = []
        for i in range(n):
            a0, a1, a2 = struct.unpack_from("<HHH", e, oams + o + i * 6)
            y = (a0 & 255) - (256 if a0 & 128 else 0)
            x = (a1 & 511) - (512 if a1 & 256 else 0)
            w, hh = SIZES[a0 >> 14 if a0 >> 14 < 3 else 0][a1 >> 14]
            start = (a2 & 1023) * (32 << (mapping & 3)) // (8 * bpp)
            bank = 0 if bpp == 8 else (a2 >> 12) * 16
            objs.append((x, y, w, hh, start, pal[bank:], a1 >> 12 & 1, a1 >> 13 & 1))
        if not objs:
            continue
        x0, y0 = min(o[0] for o in objs), min(o[1] for o in objs)
        im = Image.new("RGB", (max(o[0] + o[2] for o in objs) - x0, max(o[1] + o[3] for o in objs) - y0), BG)
        for x, y, w, hh, start, pl, fx, fy in reversed(objs):
            spr = Image.new("RGB", (w, hh), BG)
            for t in range(w // 8 * (hh // 8)):
                spr.paste(tile(data, start + t, bpp, pl), (t % (w // 8) * 8, t // (w // 8) * 8))
            if fx:
                spr = spr.transpose(Image.FLIP_LEFT_RIGHT)
            if fy:
                spr = spr.transpose(Image.FLIP_TOP_BOTTOM)
            mask = Image.new("1", spr.size)
            mask.putdata([q != BG for q in spr.getdata()])
            im.paste(spr, (x - x0, y - y0), mask)
        cells.append(im)
    return row(cells)


def row(ims, width=1000):
    x = y = h = 0
    at = []
    for im in ims:
        if x and x + im.width > width:
            x, y, h = 0, y + h + 2, 0
        at.append((im, (x, y)))
        x, h = x + im.width + 2, max(h, im.height)
    out = Image.new("RGB", (max([p[0] + i.width for i, p in at], default=1), y + h or 1), (0, 0, 0))
    for im, pos in at:
        out.paste(im, pos)
    return out


def texture(p):
    pp = p.with_suffix(".ntfp")
    if not pp.exists():
        return None
    data, raw = p.read_bytes(), pp.read_bytes()
    pal = bgr555(raw)
    if len(raw) == 64:       # A3I5
        px = [pal[v & 31] if v >> 5 else BG for v in data]
    elif len(raw) == 16:     # A5I3
        px = [pal[v & 7] if v >> 3 else BG for v in data]
    elif len(raw) == 8:
        px = [pal[v >> s & 3] if v >> s & 3 else BG for v in data for s in (0, 2, 4, 6)]
    elif len(raw) <= 32:
        px = [pal[v >> s & 15] if v >> s & 15 else BG for v in data for s in (0, 4)]
    else:
        px = [pal[v] if v and v < len(pal) else BG for v in data]
    w = 8
    while w * w * 2 <= len(px) and w < 256:
        w *= 2
    im = Image.new("RGB", (w, max(1, len(px) // w)), BG)
    im.putdata(px[:w * im.height])
    return im


def cpk_items():
    """CLUT blocks, plus raw pairs: a 512-byte palette followed by the next id's 8bpp 256-wide bitmap."""
    cpk = FS.parent / "cpk"
    for p in sorted(cpk.glob("*.bin")):
        b = p.read_bytes()
        if b[:4] == b"CLUT":
            yield "cpkclut", (p.stem, clut_bin(p))
        elif b[:2] == b"\0\0":   # container: every embedded block and nitro triplet
            for m in re.finditer(rb"CLUT", b):
                im = clut_block(b[m.start():])
                if im:
                    yield "cpkpack", (f"{p.stem}@{m.start():x}", im)
            at = {tag: [m.start() for m in re.finditer(tag, b)] for tag in (b"RECN", b"RGCN", b"RLCN")}
            for e, g, l in zip(*at.values()):
                try:
                    yield "cpkcell", (f"{p.stem}@{e:x}", cells_sheet(b[e:], b[g:], b[l:]))
                except (struct.error, IndexError, ValueError, ZeroDivisionError) as ex:
                    print("skip", p.stem, hex(e), ex)
        elif p.stat().st_size == 512:
            q = cpk / f"{int(p.stem) + 1:04}.bin"
            if q.exists() and q.stat().st_size in (32768, 65536):
                pal, data = bgr555(p.read_bytes()), q.read_bytes()
                im = Image.new("RGB", (256, len(data) // 256))
                im.putdata([pal[v] for v in data])
                yield "cpkraw", (q.stem, im)


def pages(name, items, out):
    """items: [(label, image)] -> 1024x1024 sheets."""
    W = H = 1024
    page, x, y, h, n = Image.new("RGB", (W, H)), 0, 0, 0, 0
    d = ImageDraw.Draw(page)
    for label, im in items:
        im.thumbnail((W, H - 12))
        w, ih = max(im.width, len(label) * 6), im.height + 11
        if x + w > W:
            x, y, h = 0, y + h + 4, 0
        if y + ih > H:
            page.save(out / f"{name}_{n:02}.png")
            page, x, y, h, n = Image.new("RGB", (W, H)), 0, 0, 0, n + 1
            d = ImageDraw.Draw(page)
        d.text((x, y), label, fill=(255, 255, 0))
        page.paste(im, (x, y + 11))
        x, h = x + w + 4, max(h, ih)
    page.crop((0, 0, W, min(H, y + h or 1))).save(out / f"{name}_{n:02}.png")


def main():
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "work/gfx/sheets")
    out.mkdir(parents=True, exist_ok=True)
    groups, bad = collections.defaultdict(list), []
    for p in sorted(FS.rglob("*")):
        fn = {".bin": clut_bin, ".NCER": ncer_sheet, ".ntft": texture}.get(p.suffix)
        if not fn:
            continue
        rel = p.relative_to(FS).as_posix()
        group = rel.split("/")[0] if "/" in rel else "tex"
        try:
            im = fn(p)
        except Exception as ex:  # reported below, never dropped silently
            bad.append(f"{rel}: {ex!r}")
            continue
        if im:
            groups[group].append((rel.split("/")[-1], im))
    for g, item in cpk_items():
        groups[g].append(item)
    for g, items in groups.items():
        pages(g, items, out)
        print(g, len(items))
    print("failed", len(bad), bad[:10])


if __name__ == "__main__":
    main()
