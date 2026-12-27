"""Phase 7: the English build writes nothing outside redrawn files, text, pointer slots and engine patch sites."""
import io
import json
import re
import struct
import sys
from pathlib import Path

import ndspy.code
import ndspy.rom
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import boxgate  # noqa: E402
import build  # noqa: E402
import engine  # noqa: E402
import gfx  # noqa: E402
import gfx_lips  # noqa: E402
import insert  # noqa: E402
import units  # noqa: E402
from skill import SCRIPTS  # noqa: E402
from textfmt import (ARM9_BASE, ARM9_TEXT, MIC_LISTS, OVL_BASE, ROM, arm9_slots, cstr, entries,  # noqa: E402
                     load_rom, mic_words, offset_table, pointers, thumb_calls)

sys.path.append(str(SCRIPTS))
import jp_left  # noqa: E402

pytestmark = pytest.mark.skipif(not ROM.exists(), reason="no dump")


@pytest.fixture(scope="module")
def roms():
    orig = ndspy.rom.NintendoDSRom(ROM.read_bytes())
    art = gfx.edits(lambda f: build.cpk_file(orig, f) if isinstance(f, int) else bytes(orig.getFileByName(f)))
    raw = build.build(build.script_text())
    new = ndspy.rom.NintendoDSRom(raw)
    new.raw = raw
    return orig, new, art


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


def test_cart_size(roms):
    rom = roms[1].raw
    assert len(rom) == 0x20000 << rom[0x14] >= struct.unpack_from("<I", rom, 0x80)[0]


def code_images(rom):
    """(name, bytes, address -> offset) of a ROM's offset tables and code images, laid out as load_rom does."""
    for f in ("CAMPDATA", "CITR"):
        yield f.lower(), bytes(rom.getFileByName(f"text/{f}.DAT")), None
    sections = ndspy.code.MainCodeFile(rom.arm9, ARM9_BASE).sections
    starts = [sum(len(t.data) for t in sections[:i]) for i in range(len(sections))]

    def arm9_at(a):
        return next((o + a - s.ramAddress for o, s in zip(starts, sections)
                     if s.ramAddress <= a < s.ramAddress + len(s.data)), -1)

    yield "arm9", b"".join(bytes(s.data) for s in sections), arm9_at
    for i, ov in sorted(rom.loadArm9Overlays(range(1, 35)).items()):
        yield f"ov{i:02}", bytes(ov.data), lambda a: a - OVL_BASE


def test_pointers(roms):
    """Every slot that pointed at a translated string points at its English."""
    new = {name: (d, at) for name, d, at in code_images(roms[1])}
    en, mic, bad = build.script_text(), mic_words(), []
    for name, d in load_rom().items():
        if name in ("campdata", "citr"):
            continue  # offset tables: test_japanese_left reads every string
        out, offset = new[name]
        base = ARM9_BASE if name == "arm9" else OVL_BASE
        refs = pointers(d, base)
        for e in entries(name, d):
            want = en.get(e["id"])
            if want is None or "max" in e:
                continue
            slots = refs.get(e["off"], [])
            reading = en.get(e["id"] + ":reading")
            for r in slots:
                if name == "arm9" and e["off"] in mic and MIC_LISTS[0] <= r < MIC_LISTS[1]:
                    continue
                text = reading if reading is not None and r + 4 in slots else want
                if cstr(out, offset(struct.unpack_from("<I", out, r)[0])) != insert.to_game(text):
                    bad.append(f"{e['id']} slot {r:#x}")
    assert not bad, f"{len(bad)}: {bad[:10]}"


def test_choices_are_whole():
    """A choice is often the first line of the answer spoken next (one string): it must read as a phrase of its own."""
    cut, n = [], 0
    for ov, d in load_rom().items():
        if ov[:2] != "ov":
            continue
        refs = pointers(d, OVL_BASE)
        picks = {f"{ov}:{r1 - OVL_BASE:06x}" for _, to, _, r1 in thumb_calls(d, OVL_BASE)
                 if to == boxgate.SET_CHOICE and r1 and r1 - OVL_BASE in refs}
        for u in units.load(ov, json.loads((ROOT / f"script/{ov}.json").read_text(encoding="utf-8"))) if picks else ():
            for i, p in enumerate(u["parts"]):
                n += p["id"] in picks
                # the line before the choice, and the choice itself when a line follows
                ends = [q["en"] for q in u["parts"][max(i - 1, 0):i + 1] if q is not u["parts"][-1]]
                if p["id"] in picks and not all(re.search(r"[.!?]\W*$", e) for e in ends):
                    cut.append((p["id"], p["en"]))
    assert n > 200 and not cut, cut


def test_item_prefixes():
    """"薬:" + nickname (8 bytes) goes in 16-byte buffers; "指輪:" and "封紙:" are copied as 6 bytes, "発明品:" as 8."""
    en = build.script_text()
    for i, room in (("177398", 5), ("1773a4", 5), ("1773ac", 7), ("1773a0", 7), ("1773b4", 7)):
        assert len(insert.to_game(en[f"arm9:{i}"])) <= room, i


def test_japanese_left(roms):
    """jp_left.py over what the game can reach in the built ROM. tests/jp_known.tsv: what stays, with the reason."""
    known = {}
    for ln in (ROOT / "tests/jp_known.tsv").read_text(encoding="utf-8").splitlines():
        if ln and not ln.startswith("#"):
            name, off, _ = ln.split("\t")
            known.setdefault(name, set()).add(int(off, 16))
    left = []
    old = load_rom()
    # not translated: the words the microphone listens for and the leftover debug menus
    kept = set(mic_words()) | {int(i[5:], 16) for i in boxgate.entries()
                               if i.startswith("arm9:") and boxgate.group(i) == "debug"}
    known.setdefault("arm9", set()).update(o + i for o in kept for i in range(len(cstr(old["arm9"], o))))
    for name, d, offset in code_images(roms[1]):
        if offset is None:
            targets = [(4 * i, o) for i, o in enumerate(offset_table(d))]
        else:
            # pointer slots of the dump (a word that only looks like a pointer in the build's new data isn't one),
            # plus the strings inline in tables
            lo, hi = ARM9_TEXT if name == "arm9" else (0, len(old[name]))
            base = ARM9_BASE if name == "arm9" else OVL_BASE
            targets = [(r, offset(struct.unpack_from("<I", d, r)[0]))
                       for o, refs in pointers(old[name], base).items() if lo <= o < hi for r in refs]
            if name == "arm9":
                targets += [(o, o) for o, _ in arm9_slots(old[name])]
            # below the text is code: a slot that came to point there holds a chance word, not a string
            targets = [(r, t) for r, t in targets if t >= lo]
        reach = jp_left.slot_reach([(t, r) for r, t in targets], d)
        for s, e in jp_left.scan_dbcs(d, jp_left.sjis_char, reach, 0, len(d), 2):
            if not any(s - 2 <= k < e for k in known.get(name, ())):
                left.append(f"{name}\t{s:06x}\t{d[s:e].decode('cp932', 'replace')}")
    assert not left, f"{len(left)} Japanese runs:\n" + "\n".join(left[:80])


def test_files(roms):
    orig, new, art = roms
    assert len(orig.files) == len(new.files)
    overlays = {ov.fileID: i for i, ov in orig.loadArm9Overlays().items() if 1 <= i <= 34 or i in engine.OVL_PATCHES}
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
        for at in engine.OVL_CELL_CALLS.get(i, []):
            o = at - ov.ramAddress
            assert b[o:o + 4] == engine.bl(at, engine.CELLS), hex(at)
            bad -= set(range(o, o + 4))
        for at, _, code in engine.OVL_PATCHES.get(i, []):
            o, code = at - ov.ramAddress, bytes.fromhex(code)
            assert b[o:o + len(code)] == code, hex(at)
            bad -= set(range(o, o + len(code)))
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
