"""Build build/sakura-kimi-arugatame_en.nds from the dump: engine patches (engine.py) + the English in script/.

    python -X utf8 tools/build.py                       the English build
    python -X utf8 tools/build.py --marker              build/marker.nds: every string replaced by its id (markers.py)
    python -X utf8 tools/build.py --out F.nds --text T  T = "id<TAB>text" lines laid over script/ (box measuring)
"""
import argparse
import functools
import io
import json
import struct
import sys
from pathlib import Path

import ndspy._common
import ndspy.code
import ndspy.rom

import cpk
import engine
import gfx
import gfx_lips
import insert
import ndsrom
from check_rom import ROOT, check
from crilayla import decompress
from textfmt import ARM9_BASE, item_readings, load_rom

ROM = ROOT / "rom" / "Dramatic Dungeon Sakura Taisen - Kimi Arugatame.nds"
OUT = ROOT / "build" / "sakura-kimi-arugatame_en.nds"
CPK = "cpk/faCpkData.cpk"
FULL_WIDTH = {0x20: 0x3000, **{c: c + 0xFEE0 for c in range(0x21, 0x7F)}}


def script_text():
    """{id: English} for every translated line of script/, and the item readings in the keyboard's full-width letters."""
    en = {e["id"]: e["en"] for f in sorted((ROOT / "script").glob("*.json"))
          for e in json.loads(f.read_text(encoding="utf-8")) if e["en"]}
    for reading, name in item_readings().items():
        if name := en.get(f"arm9:{name:06x}"):
            # reading == name: one string, two pointer slots (insert.image gives each its own)
            en[f"arm9:{reading:06x}" + (":reading" if f"arm9:{reading:06x}" in en else "")] = name.translate(FULL_WIDTH)
    return en


def build(text=None):
    """ROM bytes. text = {id: English}; None = no edits at all (the identity build)."""
    check()
    orig = ROM.read_bytes()
    rom = ndspy.rom.NintendoDSRom(orig)
    art = {} if text is None else gfx.edits(lambda f: cpk_file(rom, f) if isinstance(f, int) else bytes(rom.getFileByName(f)))
    rom.setFileByName(CPK, cpk.rebuild(rom.getFileByName(CPK), {str(f): b for f, b in art.items() if isinstance(f, int)}))
    for f, b in art.items():
        if not isinstance(f, int):
            rom.setFileByName(f, b)
    if text is not None:
        put_text(rom, {i: insert.to_game(t) for i, t in text.items()})
        rom.iconBanner = banner(rom.iconBanner)
    return ndsrom.save(rom, orig)


def banner(data):
    """The console menu's title in English (the Japanese slot stays), with the banner's CRC-16."""
    data = bytearray(data)
    title = "Sakura Taisen\n~Kimi Arugatame~\nSEGA".encode("utf-16le").ljust(0x100, b"\0")
    for lang in range(1, 6):
        data[0x240 + lang * 0x100:0x340 + lang * 0x100] = title
    struct.pack_into("<H", data, 2, ndspy._common.crc16(data[0x20:0x840]))
    return bytes(data)


@functools.lru_cache(maxsize=1)
def cpk_entries(data):
    return {e.id: e for e in cpk.parse(data[:0x800], io.BytesIO(data))[2]}


def cpk_file(rom, id_):
    """One file of the CPK, unpacked."""
    data = bytes(rom.getFileByName(CPK))
    e = cpk_entries(data)[id_]
    d = data[e.off:e.off + e.csize]
    return decompress(d) if e.size != e.csize else d


def put_text(rom, en):
    src = load_rom(ROM)
    for name in ("campdata", "citr"):
        rom.setFileByName(f"text/{name.upper()}.DAT", insert.table(src[name], en, name))
    ovs = rom.loadArm9Overlays()
    for i in range(1, 35):
        ov = ovs[i]
        ov.data, ov.bssSize = insert.overlay(ov.data, ov.bssSize, f"ov{i:02}", en, engine.RES_BASE)
        ov.ramSize = len(ov.data)
        if calls := engine.OVL_CELL_CALLS.get(i):
            ov.data = bytearray(ov.data)
            for a in calls:
                o = a - ov.ramAddress
                assert ov.data[o:o + 4] == engine.bl(a, engine.STRLEN), hex(a)
                ov.data[o:o + 4] = engine.bl(a, engine.CELLS)
        rom.files[ov.fileID] = ov.data
    for i, patches in engine.OVL_PATCHES.items():
        d = bytearray(ovs[i].data)
        for a, old, new in patches:
            o = a - ovs[i].ramAddress
            assert d[o:o + len(old) // 2] == bytes.fromhex(old), hex(a)
            d[o:o + len(new) // 2] = bytes.fromhex(new)
        rom.files[ovs[i].fileID] = ovs[i].data = d
    rom.arm9OverlayTable = ndspy.code.saveOverlayTable(ovs)
    code = ndspy.code.MainCodeFile(rom.arm9, ARM9_BASE)
    data, block = insert.arm9(src["arm9"], en, engine.RES_BASE)
    patches = []
    for make in (gfx_lips.word_code, engine.tag_code, engine.fit_code):
        block = block.ljust(len(block) + 3 & ~3, b"\0")
        new, more = make(engine.RES_BASE + len(block), src["arm9"])
        block += new
        patches += more
    fontfile, _ = engine.font(bytes(rom.getFileByName(engine.FONT)), src["arm9"])
    rom.setFileByName(engine.FONT, fontfile)
    parts, at = {}, 0
    for s in code.sections:
        parts[s.ramAddress] = data[at:at + len(s.data)]
        at += len(s.data)
    engine.apply(parts, len(block), patches)
    for s in code.sections:
        s.data = bytes(parts[s.ramAddress])
    block = block.ljust(len(block) + 31 & ~31, b"\0")
    code.sections.append(ndspy.code.MainCodeFile.Section(block, engine.RES_BASE, 0))
    rom.arm9 = code.save()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--marker", action="store_true")
    ap.add_argument("--text")
    ap.add_argument("--out")
    a = ap.parse_args()
    out = Path(a.out) if a.out else OUT.with_name("marker.nds") if a.marker else OUT
    if a.marker:
        import markers
        text = markers.texts()
    else:
        text = script_text()
    if a.text:
        rows = [ln.split("\t", 1) for ln in Path(a.text).read_text(encoding="utf-8").splitlines() if "\t" in ln]
        text.update({i: t for i, t in rows})
    out.parent.mkdir(exist_ok=True)
    out.write_bytes(build(text))
    print(out)


if __name__ == "__main__":
    sys.exit(main())
