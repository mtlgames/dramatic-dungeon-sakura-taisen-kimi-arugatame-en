"""Build build/sakura-kimi-arugatame_en.nds from the dump. No edits yet: the output equals the dump (identity)."""
import sys

import ndspy.rom

import cpk
import ndsrom
from check_rom import ROOT, check

ROM = ROOT / "rom" / "Dramatic Dungeon Sakura Taisen - Kimi Arugatame.nds"
OUT = ROOT / "build" / "sakura-kimi-arugatame_en.nds"
CPK = "cpk/faCpkData.cpk"


def build():
    check()
    orig = ROM.read_bytes()
    rom = ndspy.rom.NintendoDSRom(orig)
    rom.setFileByName(CPK, cpk.rebuild(rom.getFileByName(CPK), {}))
    return ndsrom.save(rom, orig)


def main():
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_bytes(build())
    print(OUT.relative_to(ROOT))


if __name__ == "__main__":
    sys.exit(main())
