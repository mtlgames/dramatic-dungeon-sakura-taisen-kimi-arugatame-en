"""Read DRAW logs (tools/debug/drawlog.lua) of a marker build: which window each string id was drawn in.

    python -X utf8 tools/boxlog.py LOGDIR...            one line per window: caller, size, x, ids seen, an example shot
    python -X utf8 tools/boxlog.py LOGDIR... --ids      one line per id: id, narrowest room in px, window, scene:frame
    python -X utf8 tools/boxlog.py LOGDIR... --check    ids drawn in less room than docs/boxes.tsv gives; exit 1 if any
"""
import argparse
import re
import sys
from collections import defaultdict
from pathlib import Path

DRAW = re.compile(r"DRAW (\w+) (\d) (-?\d+),(-?\d+) (\d+)x(\d+) frame (\d+) ?(\w*)")
OVL = re.compile(r"(?<![\w.])(\d\d)\.([0-9a-f]{1,4})(?![0-9a-f])")
ARM9 = re.compile(r"a(1[0-9a-f]{5})")
FITTED = ("box", "button", "choice", "top_stat")  # window sized to the text, centred or right-aligned: x says nothing
TABLE = re.compile(r"(?<!\w)([ht])(\d*)(?!\w)")


def ids(text):
    """Script ids named by the markers in a drawn string."""
    out = [f"arm9:{m[1].zfill(6)}" for m in ARM9.finditer(text)]
    out += [f"ov{m[1]}:{m[2].zfill(6)}" for m in OVL.finditer(text)]
    out += [("campdata:" if m[1] == "h" else "citr:") + m[2].zfill(5) for m in TABLE.finditer(ARM9.sub(" ", text))]
    return out


def draws(dirs):
    for d in dirs:
        for f in sorted(Path(d).glob("**/log.txt")):
            for m in DRAW.finditer(f.read_text(encoding="utf-8", errors="replace")):
                text = bytes.fromhex(m[8]).replace(b"\x7f", b" ").decode("cp932", "replace")
                yield dict(caller=m[1], x=int(m[3]), y=int(m[4]), w=int(m[5]), h=int(m[6]), text=text,
                           at=f"{f.parent.name}:{m[7]}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dirs", nargs="+")
    ap.add_argument("--ids", action="store_true")
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    room, wins = {}, defaultdict(dict)
    for d in draws(a.dirs):
        for i in ids(d["text"]):
            r = d["w"] - d["x"]
            if i not in room or r < room[i][0]:
                room[i] = (r, d)
            wins[d["caller"], d["w"], d["h"], d["x"]].setdefault(i, d["at"])
    if a.ids:
        for i, (r, d) in sorted(room.items()):
            print(i, r, f"{d['caller']} {d['w']}x{d['h']} x{d['x']}", d["at"], sep="\t")
    elif a.check:
        import boxgate
        boxes, bad = boxgate.boxes(), 0
        for i, (r, d) in sorted(room.items()):
            g = i in boxgate.entries() and boxgate.group(i)  # not an entry: a marker cut off by its string's size
            if g in FITTED:
                continue
            if g and g in boxes and boxes[g]["px"] > r:
                bad += 1
                print(f"{i}: group {g} allows {boxes[g]['px']} px, drawn with {r} px in {d['caller']} {d['w']}x{d['h']} at {d['at']}")
        print(f"{len(room)} ids seen, {bad} with less room than their group")
        return 1 if bad else 0
    else:
        for k, v in sorted(wins.items(), key=lambda t: (t[0][0], t[0][1:])):
            ex = list(v.items())
            print(k[0], f"{k[1]}x{k[2]} x{k[3]}", len(v), " ".join(f"{i}@{at}" for i, at in ex[:3]))


if __name__ == "__main__":
    sys.exit(main())
