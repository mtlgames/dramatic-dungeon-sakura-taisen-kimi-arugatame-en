"""Phase 7: the English build writes nothing outside redrawn files, text, pointer slots and engine patch sites."""
import io
import sys
from pathlib import Path

import ndspy.code
import ndspy.rom
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import build  # noqa: E402
import engine  # noqa: E402
import gfx  # noqa: E402
import gfx_lips  # noqa: E402
from textfmt import ARM9_BASE, OVL_BASE, ROM, cstr, entries, load_rom, pointers  # noqa: E402

pytestmark = pytest.mark.skipif(not ROM.exists(), reason="no dump")


@pytest.fixture(scope="module")
def roms():
    orig = ndspy.rom.NintendoDSRom(ROM.read_bytes())
    art = gfx.edits(lambda f: build.cpk_file(orig, f) if isinstance(f, int) else bytes(orig.getFileByName(f)))
    return orig, ndspy.rom.NintendoDSRom(build.build(build.script_text())), art


def changed(a, b):
    return {i for i in range(len(a)) if a[i] != b[i]}


def text_bytes(d, base, name):
    """Offsets insert may write: each string with its padding, and every pointer to it."""
    refs, ok = pointers(d, base), set()
    for e in entries(name, d):
        o = e["off"]
        ok.update(range(o, o + (e["max"] + 1 if "max" in e else len(cstr(d, o)) + 4 & ~3)))
        ok.update(i for r in refs.get(o, []) for i in range(r, r + 4))
    return ok


def test_files(roms):
    orig, new, art = roms
    assert len(orig.files) == len(new.files)
    overlays = {ov.fileID: i for i, ov in orig.loadArm9Overlays().items() if 1 <= i <= 34}
    may = {orig.filenames.idOf(f) for f in [build.CPK, "text/CAMPDATA.DAT", "text/CITR.DAT", engine.FONT]
           + [f for f in art if isinstance(f, str)]} | set(overlays)
    assert [orig.filenames.filenameOf(i) for i, (a, b) in enumerate(zip(orig.files, new.files))
            if a != b and i not in may] == []
    for f, data in art.items():  # the redraws are in the ROM
        assert (build.cpk_file(new, f) if isinstance(f, int) else bytes(new.getFileByName(f))) == data, f
    old_cpk, new_cpk = (bytes(r.getFileByName(build.CPK)) for r in (orig, new))
    a, b = ({e.id: d[e.off:e.off + e.csize] for e in build.cpk.parse(d[:0x800], io.BytesIO(d))[2]}
            for d in (old_cpk, new_cpk))
    assert a.keys() == b.keys()
    assert [i for i in a if i not in art and a[i] != b[i]] == []


def test_overlays(roms):
    orig, new, _ = roms
    old, ovs = orig.loadArm9Overlays(), new.loadArm9Overlays()
    assert old.keys() == ovs.keys()
    for i, ov in old.items():
        a, b = bytes(ov.data), bytes(ovs[i].data)
        assert ov.ramAddress == ovs[i].ramAddress and len(b) >= len(a), i
        bad = changed(a, b) - (text_bytes(a, OVL_BASE, f"ov{i:02}") if 1 <= i <= 34 else set())
        assert not bad, f"ov{i:02}: {[hex(x) for x in sorted(bad)[:10]]}"


def test_arm9(roms):
    orig, new, _ = roms
    old, sec = (ndspy.code.MainCodeFile(r.arm9, ARM9_BASE).sections for r in (orig, new))
    assert [s.ramAddress for s in sec] == [s.ramAddress for s in old] + [engine.RES_BASE]
    src = load_rom()["arm9"]
    # engine patch sites: apply the patches to the untouched sections and see which bytes move
    patches = [p for make in (gfx_lips.word_code, engine.tag_code, engine.fit_code) for p in make(engine.RES_BASE, src)[1]]
    parts = {s.ramAddress: bytearray(s.data) for s in old}
    engine.apply(parts, 0x100, patches)
    text, at = text_bytes(src, ARM9_BASE, "arm9"), 0
    for s, t in zip(old, sec):
        a, b = bytes(s.data), bytes(t.data)
        assert len(a) == len(b), hex(s.ramAddress)
        bad = changed(a, b) - changed(a, parts[s.ramAddress]) - {i - at for i in text}
        if s.ramAddress == ARM9_BASE:  # arena literal (depends on the block's size), module params' autoload list bounds
            lit = engine.ARENA_LIT - ARM9_BASE
            bad -= set(range(lit, lit + 4)) | set(range(0xBA0, 0xBA8))
        assert not bad, f"{s.ramAddress:#x}: {[hex(x) for x in sorted(bad)[:10]]}"
        at += len(a)
