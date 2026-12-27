"""Show every text of a build in the game's own boxes (pages.lua): story pages of all branches, everything else in a
self-fitting box, and the pictures with lettering. One shot per page.

    python -X utf8 tools/debug/pages.py ROM OUTDIR [--jobs 6] [--block 300] [ov14 ... | box | pics]     default: all
OUTDIR/<block>/: p*.png (dialogue), c*.png (choices), t*.png (boxes), g*.png (pictures), log.txt (PAGE <shot> <ids>, DRAW).
Story text is read from ROM's overlays, the rest from script/ (tests/test_rom.py proves the ROM has it). A block whose
text and engine are unchanged since its last good run is skipped. Exit 1 when a block didn't get to its last page.
"""
import argparse
import hashlib
import re
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import boxgate  # noqa: E402
import cover  # noqa: E402
import textfmt  # noqa: E402
from skill import SCRIPTS  # noqa: E402

sys.path.append(SCRIPTS)
from pool import run_cmd, run_pool  # noqa: E402

BASE, SHOW, SET_CHOICE, CHOICE_END = textfmt.OVL_BASE, textfmt.SHOW_LINE, 0x20E639C, 0x20E6428
WHO = *textfmt.SPEAKERS, textfmt.PORTRAIT
CHOICE = 0x20E6390, SET_CHOICE, 0x20E641C, CHOICE_END
PAGE_END, CLOSE = (textfmt.PAGE_WAIT, 0, 1), (textfmt.CLOSE, 0, 1)
BOX, WAIT = 0x203B17C, 0x20E6360  # box(window, text) fitted to its text; wait(frames)
FREE_WINDOW = 0x2073338, 0, 0
BANNER, PICTURE = 0x20E6034, 0x20E68F0  # place banner by number; full-screen picture by number
CARDS = 0xBB, 0xBC, 0xBD, 0xBE, 0xDF    # chapter cards, end card
PUZZLE = 0x20E6434  # word puzzle by tile set; returns when its time is up


def story(d, jp, ov):
    """The text calls of an overlay in code order: (function, r0, r1, id, text). A box holds two lines: a third in a
    row is the other branch of an if, so it gets a page of its own."""
    refs, out, lines, choosing = textfmt.pointers(jp, BASE), [], 0, False

    def text(j):  # where the build put that string
        return f"{ov}:{j - BASE:06x}", textfmt.cstr(d, struct.unpack_from("<I", d, refs[j - BASE][0])[0] - BASE).hex()

    for _, to, r0, r1 in textfmt.thumb_calls(jp, BASE):
        if to == SHOW:
            if not r0 or r0 - BASE not in refs:
                continue  # a line from RAM: nothing of ours
            if lines == 2:
                out.append(PAGE_END)
                lines = 0
            out.append((to, 0, 0, *text(r0)))
            lines += 1
        elif to in (*WHO, textfmt.PAGE_WAIT, textfmt.CLOSE):
            if to in WHO and r0 is None:
                continue
            if lines and to == textfmt.CLOSE:
                out.append(PAGE_END)
            out.append((to, r0 or 0, 1 if r1 is None else r1))
            lines = 0
        elif to == CHOICE[0]:
            out += [PAGE_END] * bool(lines) + [(to, 0, 0)]
            lines, choosing = 0, True
        elif to in CHOICE and choosing:
            if to != SET_CHOICE:
                out.append((to, r0 or 0, r1 or 0))
            elif r1 and r1 - BASE in refs:
                out.append((to, r0 or 0, 0, *text(r1)))
            choosing = to != CHOICE_END
    return out + [PAGE_END]


def split(calls, size):
    """Cut at speaker calls, about `size` pages each."""
    out, n = [[]], 0
    for c in calls:
        if n >= size and c[0] in textfmt.SPEAKERS:
            out[-1].append(PAGE_END)
            out.append([])
            n = 0
        out[-1].append(c)
        n += c[0] in (*WHO, textfmt.PAGE_WAIT, textfmt.CLOSE)
    return out


CODE = re.compile(rb"%%|" + cover.PRINTF.pattern + rb"|%")


def filled(m):
    """A printf code as the game would draw it; the box call prints its text, so a plain % is doubled."""
    if m[0] in (b"%", b"%%"):
        return b"%%"
    return m[0] % {b"s": b"Coquelicot", b"c": b"9"}.get(m[0][-1:], 99)


def boxed(seen):
    """group -> [box call] for the strings not in `seen`, up to 8 lines each, printf codes filled in."""
    rows = {}
    for i, ls in cover.strings().items():
        if i in seen:
            continue
        fill = [CODE.sub(filled, ln) for ln in ls]
        group = rows.setdefault(boxgate.group(i), [])
        if not group or len(group[-1][1]) + len(fill) > 8:
            group.append(([], []))
        group[-1][0].append(i)
        group[-1][1].extend(fill)
    # the blank last line is for the stylus icon in the box's corner
    return {g: [(BOX, 0, 0, ",".join(ids), b"\n".join([*ls, b"\x7f"]).hex()) for ids, ls in r] for g, r in rows.items()}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("rom")
    ap.add_argument("out")
    ap.add_argument("--jobs", type=int, default=6)
    ap.add_argument("--block", type=int, default=300)
    ap.add_argument("what", nargs="*")
    a = ap.parse_intermixed_args()
    rom, jp = textfmt.load_rom(Path(a.rom)), textfmt.load_rom()
    calls = {ov: story(rom[ov], jp[ov], ov) for ov in sorted(jp) if ov[:2] == "ov"}
    todo = {f"{ov}_{n:02}": b for ov, c in calls.items() for n, b in enumerate(split(c, a.block))
            if any(len(x) > 3 for x in b)}
    boxes = sum(boxed({x[3] for c in calls.values() for x in c if len(x) > 3}).values(), [])
    todo |= {f"box_{n // a.block:02}": [CLOSE, FREE_WINDOW, *(x for b in boxes[n:n + a.block] for x in (b, (WAIT, 40, 0)))]
             for n in range(0, len(boxes), a.block)}
    todo["pics_banners"] = [CLOSE, *(x for n in range(140) for x in ((BANNER, n, 1, f"@20:banner{n}"), (WAIT, 40, 0)))]
    todo["pics_cards"] = [CLOSE, *(x for n in CARDS for x in ((PICTURE, n, 1, f"@60:picture{n}"), (WAIT, 90, 0)))]
    todo["pics_puzzles"] = [CLOSE, *((PUZZLE, n, 0, f"@120:puzzle{n}") for n in range(8))]
    if a.what:
        todo = {k: v for k, v in todo.items() if k.split("_")[0] in a.what or k in a.what}
    engine = b"".join(f.read_bytes() for f in [ROOT / "tools/engine.py", *sorted((ROOT / "tools/asm").glob("*.*"))])

    def run(name):
        out = ROOT / a.out / name
        out.mkdir(parents=True, exist_ok=True)
        for old in out.glob("*.png"):
            old.unlink()
        lst = out / "ops.txt"
        lst.write_text("".join(f"{f:x} {x:x} {y:x} {' '.join(i)}\n" for f, x, y, *i in todo[name]), encoding="utf-8")
        idx = 65 if name == "pics_banners" else 50  # scene 50 keeps the top screen, where banners are, black
        code = run_cmd([sys.executable, "-X", "utf8", f"{SCRIPTS}/emu.py", a.rom, "--out", str(out), "--debugger", "--script",
                        "tools/debug/warp.lua", "--script", "tools/debug/drawlog.lua", "--script", "tools/debug/pages.lua",
                        "--var", f"SCENE='s{idx:03}'", "--var", f"IDX={idx}","--var", f"PAGES='{lst.relative_to(ROOT).as_posix()}'",
                        "--mash", "30", "--frames", "60000"], str(out) + ".log", timeout=2400)
        log = out / "log.txt"
        return 0 if log.exists() and "PAGES done" in log.read_text(encoding="utf-8", errors="replace") else code or 1

    def key(name):
        pics = (ROOT / a.rom).stat().st_mtime if name[:4] == "pics" else ""
        return hashlib.sha1(engine + repr((todo[name], pics)).encode()).hexdigest()

    done = run_pool(list(todo), run, workers=a.jobs, key=key, marker=lambda n: ROOT / a.out / n / "done",
                    cost=lambda n: len(todo[n]))
    bad = [n for n, r in done.items() if r.startswith("FAIL")]
    print(f"{len(done)} blocks, {len(bad)} unfinished", *bad)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
