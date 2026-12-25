"""Phase 3: unpack and repack with no edits gives the dump back; a resized CPK entry reads back."""
import sys
from pathlib import Path

import ndspy.rom

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import build  # noqa: E402
import cpk  # noqa: E402


def test_identity():
    assert build.build() == build.ROM.read_bytes()


def test_cpk_replaced_entry(tmp_path):
    old = bytes(ndspy.rom.NintendoDSRom.fromFile(str(build.ROM)).getFileByName(build.CPK))
    (tmp_path / "old.cpk").write_bytes(old)
    (tmp_path / "new.cpk").write_bytes(cpk.rebuild(old, {"1043": b"x" * 70000}))   # over 0xFFFF: moves to DataH
    ents = {e.name: e for e in cpk.open_cpk(str(tmp_path / "old.cpk"))[1]}
    new = (tmp_path / "new.cpk").read_bytes()
    after = cpk.open_cpk(str(tmp_path / "new.cpk"))[1]
    assert len(after) == len(ents)
    for e in after:
        o = ents[e.name]
        want = b"x" * 70000 if e.name == "1043" else old[o.off:o.off + o.csize]
        assert new[e.off:e.off + e.csize] == want and e.size == (70000 if e.name == "1043" else o.size)
