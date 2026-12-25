"""Phase 5: every pointer of the marker build leads to its own marker; untouched strings and code stay as they were."""
import json
import struct
import sys
from pathlib import Path

import ndspy.code
import ndspy.rom
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import build  # noqa: E402
import engine  # noqa: E402
import insert  # noqa: E402
import markers  # noqa: E402
from textfmt import (ARM9_BASE, MIC_LISTS, OVL_BASE, ROM, cstr, entries, load_rom, mic_words, offset_table,  # noqa: E402
                     pointers)

pytestmark = pytest.mark.skipif(not ROM.exists(), reason="no dump")


@pytest.fixture(scope="module")
def built(tmp_path_factory):
    text = {i: t for i, t in markers.texts().items()}
    path = tmp_path_factory.mktemp("rom") / "marker.nds"
    path.write_bytes(build.build(text))
    return path, {i: insert.to_game(t) for i, t in text.items()}


def test_every_pointer(built):
    path, en = built
    rom = ndspy.rom.NintendoDSRom.fromFile(str(path))
    old = load_rom()
    sections = ndspy.code.MainCodeFile(rom.arm9, ARM9_BASE).sections
    blocks = [s for s in sections if s.ramAddress == engine.RES_BASE]
    block = bytes(blocks[0].data) if blocks else b""
    new = {"arm9": b"".join(bytes(s.data) for s in sections if s.ramAddress != engine.RES_BASE)}
    new.update({f"ov{i:02}": bytes(ov.data) for i, ov in rom.loadArm9Overlays(range(1, 35)).items()})
    for name, d in new.items():
        base = ARM9_BASE if name == "arm9" else OVL_BASE
        refs = pointers(old[name], base)
        for e in entries(name, old[name]):
            want = en.get(e["id"], cstr(old[name], e["off"]))
            if "max" in e:
                assert cstr(d, e["off"]) == want
                continue
            for r in refs[e["off"]]:
                addr = struct.unpack_from("<I", d, r)[0]
                got = cstr(block, addr - engine.RES_BASE) if name == "arm9" and addr >= engine.RES_BASE else cstr(d, addr - base)
                heard = name == "arm9" and e["off"] in mic_words() and MIC_LISTS[0] <= r < MIC_LISTS[1]
                assert got == (cstr(old[name], e["off"]) if heard else want), f"{e['id']} from {r:#x}"
    for name in ("campdata", "citr"):
        d = bytes(rom.getFileByName(f"text/{name.upper()}.DAT"))
        assert [cstr(d, o) for o in offset_table(d)] == [en.get(e["id"], cstr(old[name], e["off"]))
                                                         for e in entries(name, old[name])]


def test_changes_stay_in_text():
    """The only bytes insert changes are old string bytes and the pointers to them."""
    src = load_rom()
    en = {i: insert.to_game(t) for i, t in markers.texts().items()}
    for name in ("arm9", "ov14"):
        d, base = src[name], ARM9_BASE if name == "arm9" else OVL_BASE
        out = insert.image(d, base, name, en, (0x3000000, bytearray()))
        ok, refs = bytearray(len(d)), pointers(d, base)
        for e in entries(name, d):
            n = e["max"] + 1 if "max" in e else len(cstr(d, e["off"])) + 4 & ~3
            ok[e["off"]:e["off"] + n] = b"\1" * n
            for r in refs.get(e["off"], []):
                ok[r:r + 4] = b"\1" * 4
        bad = [i for i in range(len(d)) if d[i] != out[i] and not ok[i]]
        assert not bad, f"{name}: {[hex(i) for i in bad[:10]]}"


def test_overflow_goes_to_the_new_block():
    e = next(e for e in json.loads((ROOT / "script/arm9.json").read_text(encoding="utf-8")) if e["jp"] == "ゲーム再開")
    long = insert.to_game("x" * 300)
    d, block = insert.arm9(load_rom()["arm9"], {e["id"]: long}, engine.RES_BASE)
    assert block.startswith(long + b"\0") and struct.pack("<I", engine.RES_BASE) in d


def test_font():
    rom = ndspy.rom.NintendoDSRom.fromFile(str(ROM))
    data, widths = engine.font(bytes(rom.getFileByName(engine.FONT)), load_rom()["arm9"])
    assert len(data) == 96 * 12 and set(widths) == {chr(c) for c in range(0x20, 0x80)}
    assert all(widths[c] == 6 for c in "0123456789 ") and widths["i"] < widths["a"] <= 6
