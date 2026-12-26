"""Translation units: what a translator sees as one text, and how its English goes back into the lines of script/*.json.

The game stores one string per box line. A unit joins the lines of one dialogue page, one paragraph of a book record
or one help page; its English is kept as `text` on the unit's first entry and wrapped into the `en` of each line.
Units with the same Japanese, speaker and box are one unit: `twins` get the same English.
"""
import re

import boxgate

SPEAKERS = dict(zip(range(8, 37), "Sakura Sumire Maria Kanna Iris Kohran Orihime Reni Erica Glycine Coquelicot Lobelia Hanabi "
                    "Gemini Sagitta Rikaritta Diana Subaru Ratchet Kayama Jeanne Kaede Kasumi Yuri Tsubaki Mell Ci Plum "
                    "Anri".split()))
# read off the lines they speak; an id not listed is shown as cNN
SPEAKERS |= {1: "Ogami", 2: "Shinjiro", 99: "Dunois", 100: "LaHire", 101: "Gilles", 121: "Yoneda", 122: "GrandMere",
             123: "Sakomizu", 124: "Jean", 125: "Sunnyside", 126: "Wong", 127: "Boy", 128: "Mother", 129: "Girl",
             130: "OldMan", 131: "RichMan", 88: "BMSeller", 133: "Noko", 134: "Inspector", 135: "ShopClerk",
             137: "MadameTarebou", 138: "Laura", 139: "Colette", 140: "FatherLeno", 141: "Evian", 145: "Kotone",
             146: "Kikunojo", 147: "Onohiko"}
BLANK = " 　"
PRINTF = re.compile(r"%[-+ 0#]*\d*(?:\.\d+)?[cdsuxX]")
PERSON, MONSTER = (120, 20, 831), (831, 26, 7565)  # CITR records: first index, lines per record, end
# line offsets inside a record: (first line, lines that flow together)
PERSON_PARTS = [(i, 1) for i in range(5)] + [(5, 5), (10, 1), (11, 4), (15, 1), (16, 1), (17, 3)]
MONSTER_PARTS = [(i, 1) for i in range(6)] + [(6, 5), (11, 1), (12, 4), (16, 1), (17, 1), (18, 3), (21, 1), (22, 4)]
NAME_PX = 60  # room kept for a %s in a wrapped line: the longest usual name


def spans(name, es):
    """(first, count) of each unit in a script file, in file order; a unit's lines are always neighbours."""
    if name == "citr":
        yield from ((i, 1) for i in range(PERSON[0]))
        for (start, size, end), parts in ((PERSON, PERSON_PARTS), (MONSTER, MONSTER_PARTS)):
            for rec in range(start, end - size + 1, size):
                yield from ((rec + a, n) for a, n in parts)
            yield from ((i, 1) for i in range(rec + size, end))
    elif name == "campdata":
        i = 0
        while i < len(es):
            title = i >= 10 and "■" in es[min(i + 1, len(es) - 1)]["jp"][:8]
            yield i, 1
            i += 1
            if title:
                n = i
                while n < len(es) and n - i < 8 and not (n > i and "■" in es[min(n + 1, len(es) - 1)]["jp"][:8]):
                    n += 1
                yield i, n - i
                i = n
    else:
        i = 0
        while i < len(es):
            n = i + 1
            while "page" in es[i] and n < len(es) and es[n].get("page") == es[i]["page"]:
                n += 1
            if n - i > 2:  # several boxes run together (docs/re/text.md): keep its lines apart
                yield from ((k, 1) for k in range(i, n))
            else:
                yield i, n - i
            i = n


def load(name, es):
    """The units of one script file. Blank lines at a unit's end count as room."""
    out = []
    for i, n in spans(name, es):
        parts = es[i:i + n]
        jp = [p["jp"].strip(BLANK) if n > 1 else p["jp"] for p in parts]
        while len(jp) > 1 and not jp[-1]:
            jp.pop()
        first = parts[0]
        joined = " / ".join(jp)
        if not joined.strip(BLANK) or first["id"] not in boxgate.entries():
            continue
        g = boxgate.group(first["id"])
        who = first.get("speaker", "")
        out.append({"id": first["id"], "jp": joined, "en": first.get("text") or first.get("en", ""), "box": g,
                    "speaker": SPEAKERS.get(int(who[1:]), who) if who else "", "parts": parts, "max": first.get("max"),
                    "cap": room(g, parts, name)})
    return out


def room(g, parts, name):
    """Lines the unit may take."""
    if len(parts) > 1:
        return len(parts)
    jp = len(re.sub(r"(\[n\])+$", "", parts[0]["jp"]).split("[n]"))
    if g == "choice":  # also shown as a line of dialogue sometimes: the smaller box wins
        return 1
    if name[:2] == "ov" and "page" in parts[0]:
        return 1 if "row" in parts[0] else 2
    return max(jp, {"item_desc": 4, "msg": 2, "voice": 2, "top_desc": 3}.get(g, 1))


def px(line, widths):
    return boxgate.width(line, widths) + NAME_PX * line.count("%s")


def wrap(text, limit, widths):
    """Greedy wrap at spaces; [n] is a forced break. Colour codes take no width."""
    out = []
    for para in text.split("[n]"):
        row, *words = para.split(" ")  # leading spaces stay: they centre a line
        for word in words:
            if row.strip() and px(f"{row} {word}", widths) > limit:
                out.append(row)
                row = word
            else:
                row = f"{row} {word}"
        out.append(row)
    return out


def lay_out(unit, text, widths):
    """(English per line of the unit, problem or None)."""
    box = boxgate.boxes()[unit["box"]]["px"]
    tail = re.search(r"(\[n\])*$", unit["parts"][0]["jp"])[0] if len(unit["parts"]) == 1 else ""
    rows = wrap(re.sub(r"(\[n\])+$", "", text) if tail else text, box, widths)
    if unit["cap"] == 1 and "%s" in text:  # one line: the name's width is checked by the gate, not here
        rows = text.split("[n]")
    ids = [p["id"] for p in unit["parts"]] if len(unit["parts"]) > 1 else []
    px_ = [boxgate.width(r, widths) + boxgate.var_px((ids[n:] or [unit["id"]])[0], unit["box"], r)
           for n, r in enumerate(rows)]
    wide = [(n, r) for n, r in zip(px_, rows) if n > boxgate.limit(unit["box"], r, box)]
    bad = None
    if wide:
        bad = f"{wide[0][0]} px, a line takes {box}: {wide[0][1]!r}"
    elif len(rows) > unit["cap"]:
        bad = f"{len(rows)} lines of {box} px, room for {unit['cap']}"
    if len(unit["parts"]) == 1:
        out = ["[n]".join(rows) + tail]
    else:
        out = (rows + [""] * len(unit["parts"]))[:len(unit["parts"])]
        # "" would leave the Japanese in place (build.script_text drops it)
        out = [row or (" " if part["jp"] else "") for row, part in zip(out, unit["parts"])]
    for part, row in zip(unit["parts"], out):  # each line is printf'd on its own
        if not bad and PRINTF.findall(part["jp"]) != PRINTF.findall(row):
            bad = f"line {part['id']} must take {PRINTF.findall(part['jp'])}: {row!r}"
    return out, bad


def store(unit, text, widths):
    """Write the English into the unit's entries (dicts of script/*.json)."""
    rows, bad = lay_out(unit, text, widths)
    if bad:
        raise ValueError(f"{unit['id']}: {bad}")
    first = unit["parts"][0]
    first.pop("text", None)
    if rows != [text]:
        first["text"] = text
    for part, row in zip(unit["parts"], rows):
        part["en"] = row
