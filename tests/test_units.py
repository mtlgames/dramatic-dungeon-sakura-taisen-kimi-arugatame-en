"""Units: every line of the script is in exactly one unit, and English comes back out as it went in."""
import copy
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import boxgate  # noqa: E402
import units  # noqa: E402


def script(name):
    return json.loads((ROOT / f"script/{name}.json").read_text(encoding="utf-8"))


def test_every_line_in_one_unit():
    for f in sorted((ROOT / "script").glob("*.json")):
        es = script(f.stem)
        got = [k for i, n in units.spans(f.stem, es) for k in range(i, i + n)]
        assert got == list(range(len(es))), f.stem


def test_page_wraps_and_reads_back():
    w = boxgate.widths()
    es = copy.deepcopy(script("ov14"))
    page = next(u for u in units.load("ov14", es) if u["id"] == "ov14:003dc0")  # two lines
    text = "Why am I... Why am I still alive? I should have died."
    units.store(page, text, w)
    a, b = (p["en"] for p in page["parts"])
    assert f"{a} {b}" == text and max(boxgate.width(x, w) for x in (a, b)) <= 196
    assert next(u for u in units.load("ov14", es) if u["id"] == page["id"])["en"] == text
    units.store(page, "Why...", w)
    assert [p["en"] for p in page["parts"]] == ["Why...", " "]  # the second line is drawn blank, not in Japanese
    assert units.lay_out(page, "word " * 40, w)[1]
