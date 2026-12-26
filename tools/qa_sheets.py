"""Contact sheets of the QA tour for qa_gate.py: one folder per tour run, only frames that show something new.

    python -X utf8 tools/qa_sheets.py [--tour work/qa/tour] [RUN ...]      (default: every run)
Scene and route runs (f*.png): whole frames that differ from every frame kept so far, not counting the dialogue box in
story scenes (sNNN: the page viewer shows every page). Page viewer runs (ovNN_*, box_*): one crop per PAGE line of the
log. Sheets: RUN/sheet_NN.png; a run's old sheets are replaced.
"""
import argparse
import re
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw

from check_rom import ROOT

PAGE = re.compile(r"^PAGE (\w+) frame \d+ (\S+)", re.M)
NEW = 0.03  # share of pixels that must differ from each kept frame


def small(img, story):
    img = img.convert("RGB")
    if story:
        img.paste(0, (0, 332, 256, 384))
    return img.resize((128, 192), Image.BILINEAR)


def fresh(files, story):
    kept = []
    for f in files:
        img = Image.open(f).convert("RGB")
        s = small(img.copy(), story)
        if max(hi for _, hi in s.getextrema()) < 24:
            continue  # black
        for _, k in reversed(kept):
            d = ImageChops.difference(s, k).convert("L").point(lambda v: 255 if v > 40 else 0)
            if d.histogram()[255] < NEW * 128 * 192:
                break
        else:
            kept.append((f, s))
    return [(f.stem, Image.open(f).convert("RGB")) for f, _ in kept]


def sheets(out, tiles, cols, rows, zoom):
    for old in out.glob("sheet_*.png"):
        old.unlink()
    for n in range(0, len(tiles), cols * rows):
        part = tiles[n:n + cols * rows]
        w, h = (max(t.size[i] for _, t in part) * zoom for i in (0, 1))
        img = Image.new("RGB", (min(cols, len(part)) * (w + 4), -(-len(part) // cols) * (h + 14)), (64, 0, 64))
        d = ImageDraw.Draw(img)
        for i, (name, t) in enumerate(part):
            x, y = i % cols * (w + 4), i // cols * (h + 14)
            img.paste(t.resize((t.width * zoom, t.height * zoom), Image.NEAREST), (x, y + 12))
            d.text((x + 2, y), name, fill=(255, 255, 0))
        img.save(out / f"sheet_{n // (cols * rows) + 1:02}.png")
    return -(-len(tiles) // (cols * rows))


def run(d):
    log = d / "log.txt"
    text = log.read_text(encoding="utf-8", errors="replace") if log.exists() else ""
    pages = PAGE.findall(text)
    if pages:
        got = {k: [] for k in "pctg"}
        for shot, _ in pages:
            if (d / f"{shot}.png").exists():
                got[shot[0]].append((shot, Image.open(d / f"{shot}.png").convert("RGB")))
        if got["g"] and "banner" in pages[0][1]:  # the name plate on the top screen
            return sheets(d, [(n, i.crop((56, 0, 200, 30))) for n, i in got["g"]], 5, 14, 2)
        if got["g"]:
            return sheets(d, got["g"], 5, 2, 1)
        if got["t"]:  # self-fitting boxes: centred on the bottom screen
            return sheets(d, [(n, i.crop((0, 192, 256, 384))) for n, i in got["t"]], 5, 5, 1)
        dialogue = [(n, i.crop((0, 332, 256, 384))) for n, i in got["p"]]
        choice = [(n, i.crop((0, 192, 256, 384))) for n, i in got["c"]]
        n = sheets(d, dialogue, 3, 12, 2)
        if choice:
            (d / "choices").mkdir(exist_ok=True)
            n += sheets(d / "choices", choice, 5, 5, 1)
        return n
    warp = re.search(r"^WARP \w+ frame (\d+)", text, re.M)  # the boot before a warp is the same in every run
    files = sorted(f for f in d.glob("f[0-9]*.png") if not warp or int(f.stem[1:]) > int(warp[1]))
    return sheets(d, fresh(files, re.fullmatch(r"s\d{3}", d.name)), 6, 3, 1)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--tour", default="work/qa/tour")
    ap.add_argument("run", nargs="*")
    a = ap.parse_args()
    dirs = [ROOT / a.tour / r for r in a.run] or sorted(p.parent for p in (ROOT / a.tour).glob("*/log.txt"))
    with ProcessPoolExecutor(6) as ex:
        counts = list(ex.map(run, dirs))
    print(f"{len(dirs)} runs, {sum(counts)} sheets", *[d.name for d, n in zip(dirs, counts) if not n])


if __name__ == "__main__":
    sys.exit(main())
