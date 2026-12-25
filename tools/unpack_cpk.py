"""Extract faCpkData.cpk (decompressed, ADX audio skipped) to work/unpacked/cpk/<id>.bin. Run unpack.py first."""
from pathlib import Path

from cpk import open_cpk
from crilayla import decompress

UNPACKED = Path(__file__).resolve().parents[1] / "work" / "unpacked"


def main():
    src = UNPACKED / "fs" / "cpk" / "faCpkData.cpk"
    out = UNPACKED / "cpk"
    out.mkdir(exist_ok=True)
    data = src.read_bytes()
    for e in open_cpk(str(src))[1]:
        d = data[e.off:e.off + e.csize]
        if d[:2] != b"\x80\x00":
            (out / f"{e.id:04}.bin").write_bytes(decompress(d) if e.size != e.csize else d)


if __name__ == "__main__":
    main()
