"""Picture, sprite and texture files: what is read is written back to the same pixels. Needs work/unpacked (tools/unpack*.py)."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import boxgate
import gfx
import gfx_credits
import gfx_lips

pytestmark = pytest.mark.skipif(not (gfx.ROOT / "work/unpacked/cpk").exists(), reason="dump not unpacked")


def test_picture():
    b = gfx.unpacked("cinema/top_place_01.bin")
    im = gfx.picture(b, 14)
    new = gfx.put_picture(b, im)
    assert len(new) == len(b) and gfx.picture(new, 14).tobytes() == im.tobytes()


def test_cells():
    b = gfx.unpacked(1559)
    s = gfx.Cells(b, at=gfx.sets(b)[0])
    before = [s.image(c).tobytes() for c in range(len(s.cells))]
    for c in range(len(s.cells)):
        s.put(c, s.image(c))
    assert [s.image(c).tobytes() for c in range(len(s.cells))] == before and len(s.result()) == len(b)


def test_texture():
    f = next(iter(sorted((gfx.ROOT / "work/unpacked/fs").rglob("EF_CHR_028_yuri.ntft"))))
    pal = f.with_suffix(".ntfp").read_bytes()
    im = gfx.texture(f.read_bytes(), pal, 64)
    assert gfx.texture(gfx.put_texture(pal, im), pal, 64).tobytes() == im.tobytes()


def test_credit_overlays():
    """Outlines lie inside the picture and don't touch the next line's."""
    new = gfx_credits.edits(gfx.unpacked)
    for file, ks in gfx_credits.OVERLAYS.items():
        for k in ks:
            rows = gfx_credits.bands(gfx_credits.read_picture(new[file], k, 22))
            assert rows[0][0] >= 1 and rows[-1][1] <= 63, (file, k)
            assert all(b[0] - a[1] >= 3 for a, b in zip(rows, rows[1:])), (file, k)


def test_word_puzzles():
    """Every answer can be tapped together from one set's tiles, and the script compares with exactly that English."""
    tiles, answers = gfx_lips.table()
    sets = {}
    for (s, _), (_, text, _) in tiles.items():
        sets.setdefault(s, []).append(text)

    def reach(word, texts, first=True):
        pieces = {t.lstrip(" ") if first else t for t in texts}
        return word == "" or any(reach(word[len(t):], texts, False) for t in pieces if word.startswith(t))
    assert [en for en in answers.values() if not any(reach(en, t) for t in sets.values())] == []
    es = boxgate.entries()
    assert {i: es[i]["en"] for i in boxgate.choices() if es[i]["jp"] in answers and es[i]["en"] != answers[es[i]["jp"]]} == {}
