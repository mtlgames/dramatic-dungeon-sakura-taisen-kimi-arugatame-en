"""Marker build text: every string becomes "<id> The quick brown fox..." as wide as the Japanese, printf codes kept."""
import json
import re

from textfmt import ROM, load_rom, encode
import engine
from check_rom import ROOT

# ARM9 strings that are data, not text: the on-screen keyboard's characters, ASCII <-> full-width tables, kana order
DATA = [(0x1523C0, 0x1523C1), (0x155818, 0x155DA8), (0x157BEC, 0x157BED), (0x177258, 0x177398)]
FORMAT = re.compile(r"%[-0-9.]*[a-zA-Z]")
CODE = re.compile(r"\[c:[0-9A-F]{2}\]|\[13\][ 0-9,%d]*;")
FOX = "The quick brown fox jumps over the lazy dog. " * 4


def is_data(id_):
    src, _, num = id_.partition(":")
    return src == "arm9" and any(a <= int(num, 16) < b for a, b in DATA)


def px(text, widths):
    """Drawn width of one line of script text: codes 0, full-width 12, ASCII from the font."""
    text = CODE.sub("", text).replace("[5B]", "[")
    return sum(widths[engine.SPACE if c == " " else c] if " " <= c <= "~" else 12 for c in text)


def short(id_):
    src, num = id_.split(":")
    return {"campdata": "h", "citr": "t", "arm9": "a"}.get(src, src[2:] + ".") + num.lstrip("0")


def fill(head, want, widths):
    out = head
    for c in " " + FOX:
        if px(out + c, widths) > want:
            break
        out += c
    return out


def marker(e, widths):
    lines = []
    for n, line in enumerate(e["jp"].split("[n]")):
        head = (short(e["id"]) if n == 0 else str(n + 1)) + "".join(FORMAT.findall(line))
        lines.append(fill(head, px(line, widths), widths) if line else "")
    out = "[n]".join(lines)
    return out if "max" not in e else out[:e["max"]]


def texts():
    src = load_rom(ROM)
    from ndspy.rom import NintendoDSRom
    _, widths = engine.font(bytes(NintendoDSRom.fromFile(str(ROM)).getFileByName(engine.FONT)), src["arm9"])
    out = {}
    for f in sorted((ROOT / "script").glob("*.json")):
        for e in json.loads(f.read_text(encoding="utf-8")):
            if e["jp"] and not is_data(e["id"]):
                out[e["id"]] = marker(e, widths)
                encode(out[e["id"]])
    return out
