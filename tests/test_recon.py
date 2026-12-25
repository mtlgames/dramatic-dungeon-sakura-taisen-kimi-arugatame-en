"""Phase 1: the format facts in docs/re/ still hold for the dump."""
import struct
import sys
from pathlib import Path

import ndspy.rom
import pytest

ROOT = Path(__file__).resolve().parents[1]
ROM = ROOT / "rom" / "Dramatic Dungeon Sakura Taisen - Kimi Arugatame.nds"
sys.path.insert(0, str(ROOT / "tools"))
from crilayla import decompress  # noqa: E402

pytestmark = pytest.mark.skipif(not ROM.exists(), reason="no dump")


@pytest.fixture(scope="module")
def rom():
    return ndspy.rom.NintendoDSRom.fromFile(str(ROM))


@pytest.mark.parametrize("name,count", [("text/CAMPDATA.DAT", 703), ("text/CITR.DAT", 7565)])
def test_offset_table(rom, name, count):
    d = rom.getFileByName(name)
    first = struct.unpack_from("<I", d)[0]
    off = struct.unpack_from(f"<{first // 4}I", d)
    assert len(off) == count and list(off) == sorted(off) and off[-1] < len(d)
    for o in off:
        d[o:d.index(b"\0", o)].decode("cp932")


def test_overlay_strings_are_pointed_at(rom):
    ov = rom.loadArm9Overlays([1])[1]
    assert ov.ramAddress == 0x227C3C0 and not ov.compressed
    text = "隊長、調子は？".encode("cp932")
    at = ov.data.index(text)
    assert struct.pack("<I", ov.ramAddress + at) in ov.data


def test_font(rom):
    f = rom.getFileByName("font/LD937714.dat")
    assert len(f) == 1885 * 20
    for i in range(1885):
        f[i * 20:i * 20 + 2].decode("cp932")


def test_cpk_crilayla(rom):
    d = rom.getFileByName("cpk/faCpkData.cpk")
    at = d.index(struct.pack("<II", 34528, 9088)) - 8   # id 1043: magic zeroed, sizes intact
    assert d[at:at + 8] == bytes(8)
    out = decompress(d[at:at + 9360])
    assert len(out) == 34784 and out[32:36] == b"RECN"
