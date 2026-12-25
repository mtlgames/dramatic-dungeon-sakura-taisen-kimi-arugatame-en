"""Dump the ROM's files, ARM9 and overlays (decompressed) to work/unpacked/ for recon and tools."""
import sys
from pathlib import Path

import ndspy.code
import ndspy.rom

ROOT = Path(__file__).resolve().parents[1]
ROM = ROOT / "rom" / "Dramatic Dungeon Sakura Taisen - Kimi Arugatame.nds"
OUT = ROOT / "work" / "unpacked"


def main():
    rom = ndspy.rom.NintendoDSRom.fromFile(str(ROM))
    def walk(folder, prefix):
        for i, name in enumerate(folder.files):
            yield prefix + name, folder.firstID + i
        for name, sub in folder.folders:
            yield from walk(sub, prefix + name + "/")
    files = list(walk(rom.filenames, ""))
    for name, fid in files:
        p = OUT / "fs" / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(rom.files[fid])
    arm9 = ndspy.code.MainCodeFile(rom.arm9, rom.arm9RamAddress)
    (OUT / "arm9.bin").write_bytes(b"".join(bytes(s.data) for s in arm9.sections))
    lines = [f"arm9 ram={rom.arm9RamAddress:#x} packed={len(rom.arm9)}"]
    lines += [f"section ram={s.ramAddress:#x} size={len(s.data):#x} bss={s.bssSize:#x}" for s in arm9.sections]
    for i, ov in sorted(rom.loadArm9Overlays().items()):
        (OUT / f"ov{i:02}.bin").write_bytes(bytes(ov.data))
        lines.append(f"ov{i:02} ram={ov.ramAddress:#x} size={len(ov.data):#x} bss={ov.bssSize:#x} compressed={ov.compressed} file={ov.fileID}")
    (OUT / "map.txt").write_text("\n".join(lines) + "\n")
    print(len(files), "files")


if __name__ == "__main__":
    sys.exit(main())
