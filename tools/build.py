"""Build build/sakura-kimi-arugatame_en.nds from the dump: engine patches (engine.py) + the English in script/.

    python -X utf8 tools/build.py                       the English build
    python -X utf8 tools/build.py --marker              build/marker.nds: every string replaced by its id (markers.py)
    python -X utf8 tools/build.py --out F.nds --text T  T = "id<TAB>text" lines laid over script/ (box measuring)
"""
import argparse
import json
import sys
from pathlib import Path

import ndspy.code
import ndspy.rom

import cpk
import engine
import insert
import ndsrom
from check_rom import ROOT, check
from textfmt import ARM9_BASE, load_rom

ROM = ROOT / "rom" / "Dramatic Dungeon Sakura Taisen - Kimi Arugatame.nds"
OUT = ROOT / "build" / "sakura-kimi-arugatame_en.nds"
CPK = "cpk/faCpkData.cpk"


def script_text():
    """{id: English} for every translated line of script/."""
    return {e["id"]: e["en"] for f in sorted((ROOT / "script").glob("*.json"))
            for e in json.loads(f.read_text(encoding="utf-8")) if e["en"]}


def build(text=None):
    """ROM bytes. text = {id: English}; None = no edits at all (the identity build)."""
    check()
    orig = ROM.read_bytes()
    rom = ndspy.rom.NintendoDSRom(orig)
    rom.setFileByName(CPK, cpk.rebuild(rom.getFileByName(CPK), {}))
    if text is not None:
        put_text(rom, {i: insert.to_game(t) for i, t in text.items()})
    return ndsrom.save(rom, orig)


def put_text(rom, en):
    src = load_rom(ROM)
    for name in ("campdata", "citr"):
        rom.setFileByName(f"text/{name.upper()}.DAT", insert.table(src[name], en, name))
    ovs = rom.loadArm9Overlays()
    for i in range(1, 35):
        ov = ovs[i]
        ov.data, ov.bssSize = insert.overlay(ov.data, ov.bssSize, f"ov{i:02}", en, engine.RES_BASE)
        ov.ramSize = len(ov.data)
        rom.files[ov.fileID] = ov.data
    rom.arm9OverlayTable = ndspy.code.saveOverlayTable(ovs)
    code = ndspy.code.MainCodeFile(rom.arm9, ARM9_BASE)
    data, block = insert.arm9(src["arm9"], en, engine.RES_BASE)
    fontfile, _ = engine.font(bytes(rom.getFileByName(engine.FONT)), src["arm9"])
    rom.setFileByName(engine.FONT, fontfile)
    parts, at = {}, 0
    for s in code.sections:
        parts[s.ramAddress] = data[at:at + len(s.data)]
        at += len(s.data)
    engine.apply(parts, len(block))
    for s in code.sections:
        s.data = bytes(parts[s.ramAddress])
    if block:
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
