"""Width gate: every text id belongs to a group (box), every group has a measured box with a shot, every line fits.

    python -X utf8 tools/boxgate.py             exit 0 = no id without a group, skill boxes.py passes, no line too wide,
                                                a choice and the copy it is compared with read the same
    python -X utf8 tools/boxgate.py --groups    ids per group, widest Japanese line against the box

Groups: tools/text_groups.tsv (ARM9) and group() below. Boxes: docs/boxes.tsv (line_max in pixels, "N lines" in note).
"""
import argparse
import functools
import json
import re
import struct
import subprocess
import sys

import engine
import markers
import textfmt
from check_rom import ROOT
from skill import SCRIPTS

VOICE = re.compile(r"[！？!?…。～]|\[n\]")
NUMBER = re.compile(r"%-?0?(\d*)(?:\.\d+)?[duxX]")
FLAGS, SYMBOLS, SYMBOLS_END = 0x19E8EC, 0x19EAB8, 0x19EC84  # item effects: pointers to the text, to its one-kanji icon

SET_CHOICE, CHOSEN_IS = 0x20E639C, 0x20E64E0


@functools.lru_cache(maxsize=1)
def entries():
    return {e["id"]: e for f in sorted((ROOT / "script").glob("*.json"))
            for e in json.loads(f.read_text(encoding="utf-8")) if e["jp"]}


@functools.lru_cache(maxsize=1)
def table():
    rows = []
    for ln in (ROOT / "tools/text_groups.tsv").read_text(encoding="utf-8").splitlines():
        if ln and not ln.startswith("#"):
            span, g = ln.split("\t")
            a, b = (int(x, 16) for x in span.split("-"))
            rows.append((a, b, g))
    return rows


@functools.lru_cache(maxsize=1)
def pointed():
    """ARM9 offsets named by the two item-effect tables."""
    d = textfmt.load_rom(markers.ROM)["arm9"]
    words = lambda a, b: {struct.unpack_from("<I", d, i)[0] - textfmt.ARM9_BASE for i in range(a, b, 4)}  # noqa: E731
    return words(FLAGS, SYMBOLS), words(SYMBOLS, SYMBOLS_END)


@functools.lru_cache(maxsize=1)
def choices():
    """Ids passed to set_choice(n, str), or to chosen_is(str), which compares the picked choice by content."""
    found = set()
    for src, d in textfmt.load_rom(markers.ROM).items():
        if src[:2] in ("ov", "ar"):
            base = textfmt.ARM9_BASE if src == "arm9" else textfmt.OVL_BASE
            found |= {f"{src}:{r - base:06x}" for _, to, *regs in textfmt.thumb_calls(d, base)
                      if to in (SET_CHOICE, CHOSEN_IS) for r in regs if r and r >= base}
    return found & set(entries())


def questions():
    """[ids of the choices of one question]: runs of set_choice(n, str) with n counting up."""
    out = []
    for src, d in textfmt.load_rom(markers.ROM).items():
        if src[:2] in ("ov", "ar"):
            base, last = textfmt.ARM9_BASE if src == "arm9" else textfmt.OVL_BASE, None
            for _, to, n, text, *_ in textfmt.thumb_calls(d, base):
                if to == SET_CHOICE and text and text >= base:
                    if last is None or n is None or n <= last:
                        out.append([])
                    last = n
                    out[-1].append(f"{src}:{text - base:06x}")
    return out


def group(id_):
    src, num = id_.split(":")
    jp = entries()[id_]["jp"]
    if id_ in choices():
        return "choice"
    if src == "citr":
        n = int(num)
        return "profile" if n < 120 or n >= 831 and (n - 831) % 26 == 0 else "book"
    if src == "campdata":
        n = int(num)
        after = entries().get(f"campdata:{n + 1:05d}", {"jp": ""})["jp"]
        return "help_chapter" if n < 10 else "help_title" if "■" in after[:8] else "help_page"
    if src != "arm9":
        if "page" in entries()[id_]:
            return "dialogue"
        if jp.startswith("レベルが"):
            return "button"
        # the rest: choices picked through a register, and a few dialogue lines the page scan missed (4 px wider)
        return "w152" if "%" in jp and "服" not in jp or re.search("どちらですか|どれにする", jp) else "choice"
    a = int(num, 16)
    if a in pointed()[1]:
        return "effect_icon"
    if a in pointed()[0]:
        return "item_effect"
    if 0x1A71CC <= a <= 0x1A729D:
        return "verb"
    got = [g for lo, hi, g in table() if lo <= a <= hi and (lo == hi or not 0x188220 <= a <= 0x19778B)]
    if 0x188220 <= a <= 0x19778B and not got:
        return "voice" if VOICE.search(jp) else "msg_name"
    return got[-1] if got else None


def boxes():
    out = {}
    for ln in (ROOT / "docs/boxes.tsv").read_text(encoding="utf-8").splitlines():
        if ln and not ln.startswith("#"):
            g, _, px, shot, note = ln.split("\t")
            m = re.match(r"(\d+) line", note)
            out[g] = {"px": int(px), "lines": int(m[1]) if m else 0, "shot": shot}
    return out


def width(line, widths):
    """Pixels of one line; numbers at their field width, a variable %s as nothing (var_px adds those)."""
    return markers.px(NUMBER.sub(lambda m: "0" * int(m[1] or 1), line).replace("%s", ""), widths)


# The longest English a %s can take, by what fills it (px)
NAME, KOTODAMA, PLACE, ITEM, MONSTER = 56, 109, 120, 122, 124
SCREEN = 232  # a window's text may take this much of the 256 px screen
# boxes where a %s is not checked: messages wrap by themselves; books and composed names are built from the pieces
# shortcut: two-part names ("%s %s") and item prefixes ("Blank: %s") are not measured; do it if the tour shows a cut one
UNCHECKED = {"msg", "book", "msg_name", "item_name"}
# what each %s of a string is, when it is not a person's name (dialogue, choice) or the widest thing there is
VARS = {
    "arm9:178044": NAME, "arm9:1782f8": NAME, "arm9:17878c": NAME, "arm9:1787b0": NAME, "arm9:178d5c": NAME,
    "arm9:1789c8": NAME, "arm9:178a80": 20,  # ON / OFF
    "arm9:178ad0": 83,  # a party order's name
    "arm9:17d698": 0, "arm9:17d724": 0, "arm9:17d72c": 0,  # two-part names (see UNCHECKED)
    "arm9:17db10": ITEM, "arm9:1aa2c0": 72, "arm9:1aa3a8": 72,  # 72: a nickname of six full-width letters
    "arm9:1783e8": PLACE,"arm9:17a028": PLACE, "arm9:17a034": PLACE, "arm9:17a0b8": PLACE, "arm9:17a124": PLACE,
    "arm9:17a15c": PLACE, "arm9:17a154": PLACE, "arm9:17a1ac": PLACE, "arm9:17a310": PLACE, "arm9:17a5cc": PLACE,
    "arm9:1ad774": PLACE, "arm9:17c1d0": PLACE,
    "arm9:1ad8cc": ITEM, "arm9:1ad8fc": ITEM, "arm9:1ad91c": ITEM, "arm9:1ad94c": ITEM, "arm9:1ad968": ITEM,
    "arm9:1ae0ec": ITEM, "arm9:1ae11c": ITEM, "arm9:1ae148": KOTODAMA,
    "arm9:1ae834": 70, "arm9:1ae850": 70,  # %s%s = centring spaces (6 px, up to 18 px) + item: 140 for the pair
    "ov09:002b9c": ITEM, "ov09:002bcc": ITEM, "ov09:002bf8": ITEM, "ov09:002c00": KOTODAMA,
    "ov10:0031d0": ITEM, "ov10:003200": ITEM, "ov10:00322c": ITEM, "ov10:003234": KOTODAMA,
}


def var_px(id_, group_, line):
    """Room to leave for the %s of a line: the longest value of each."""
    if group_ in UNCHECKED and id_ not in VARS:
        return 0
    return line.count("%s") * VARS.get(id_, NAME if group_ in ("dialogue", "choice") else MONSTER)


def limit(group_, line, box):
    """Pixels a line may take: a menu window (wN) grows to a long line when drawn (asm/fit.s), up to the screen."""
    return max(box, SCREEN) if group_[0] == "w" and "%s" in line else box


def widths():
    from ndspy.rom import NintendoDSRom
    rom = NintendoDSRom.fromFile(str(markers.ROM))
    return engine.font(bytes(rom.getFileByName(engine.FONT)), textfmt.load_rom(markers.ROM)["arm9"])[1]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--groups", action="store_true")
    a = ap.parse_args()
    es = {i: e for i, e in entries().items() if not markers.is_data(i)}
    of = {i: group(i) for i in es}
    box, wide, errors = boxes(), widths(), []
    if a.groups:
        for g in sorted(set(of.values()), key=str):
            ids = [i for i in es if of[i] == g]
            by = max(ids, key=lambda i: max(width(ln, wide) for ln in es[i]["jp"].split("[n]")))
            px = max(width(ln, wide) for ln in es[by]["jp"].split("[n]"))
            lines = max(len(es[i]["jp"].rstrip("[n]").split("[n]")) for i in ids)
            print(g, len(ids), f"jp {px}px {lines} lines", f"box {box[g]['px']}px" if g in box else "NO BOX",
                  "OVER" if g in box and px > box[g]["px"] else "", by, es[by]["jp"][:40], sep="\t")
        return 0
    errors += [f"{i}: no group" for i, g in of.items() if not g]
    for i, e in es.items():
        if e["en"] and of[i] in box:
            rows = re.sub(r"(\[n\])+$", "", e["en"]).split("[n]")
            if box[of[i]]["lines"] and len(rows) > box[of[i]]["lines"]:
                errors.append(f"{i}: {len(rows)} lines, {of[i]} takes {box[of[i]]['lines']}")
            for n, ln in enumerate(rows):
                px = width(ln, wide) + var_px(i, of[i], ln)
                if px > limit(of[i], ln, box[of[i]]["px"]):
                    errors.append(f"{i} line {n + 1}: {px} px, {of[i]} takes {box[of[i]]['px']}: {ln!r}")
    same = {}
    for i in choices() & set(es):  # the game finds the picked choice by comparing texts
        same.setdefault((i.split(":")[0], es[i]["jp"]), {})[i] = es[i]["en"]
    errors += [f"{' '.join(sorted(d))}: same choice, different English" for d in same.values() if len(set(d.values())) > 1]
    for q in questions():  # ... over the length of the text it asks for
        texts = {i: es[i]["en"] for i in q if i in es and es[i]["en"]}
        errors += [f"{b}: begins with all of the choice {a}: {tb!r}" for a, ta in texts.items() for b, tb in texts.items()
                   if ta != tb and tb.startswith(ta)]
    out = ROOT / "work/boxes"
    out.mkdir(parents=True, exist_ok=True)
    (out / "text.tsv").write_text("".join(f"{i}\t{of[i]}\t{e['jp']}\t{e['en']}\n".replace("[n]", "\\n")
                                          for i, e in es.items()), encoding="utf-8", newline="\n")
    print("\n".join(errors[:40]))
    r = subprocess.run([sys.executable, "-X", "utf8", f"{SCRIPTS}/boxes.py", str(out / "text.tsv"),
                        str(ROOT / "docs/boxes.tsv"), "--root", str(ROOT)])
    print(f"{len(es)} strings, {len(set(of.values()))} groups, {len(errors)} errors")
    return 1 if errors or r.returncode else 0


if __name__ == "__main__":
    sys.exit(main())
