"""Phase 4: script/ holds every string of the dump, byte-exact, and no Japanese is left outside it."""
import json
import re
import struct
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from textfmt import ROM, VALID, ARM9_TEXT, cstr, decode, encode, entries, load_rom, offset_table  # noqa: E402

pytestmark = pytest.mark.skipif(not ROM.exists(), reason="no dump")

KANA = re.compile("[ぁ-ヿ]")
# three or more kana / Japanese punctuation in a row, as cp932 bytes
RUN = re.compile(rb"(?:\x82[\x9f-\xf1]|\x83[\x40-\x96]|\x81[\x41-\x49\x5b\x63\x75-\x7a]){3,}")
# Japanese bytes that are not script (docs/re/text.md §Not script): arm9 offsets
NOT_SCRIPT = {
    0x34858,  # code bytes
    0x1392B7,  # unpointed kana list in the code section
    0x1BCEF5,  # binary data
    # 8-character labels of 236-byte records, padded with the template "12345678"
    0x157C24, 0x157D10, 0x157DFC, 0x157EE8, 0x157FD4, 0x1580C0, 0x1581AC, 0x158298,
}


@pytest.fixture(scope="module")
def src():
    return load_rom()


def script(name):
    return json.loads((ROOT / "script" / f"{name}.json").read_text(encoding="utf-8"))


def test_codec_escapes():
    raw = b"\x01\x0b%d[\x81]\x13 0,4;\n\r\x87\x90\xed\x40\x81"
    assert encode(decode(raw)) == raw
    assert decode(b"\x01\x0b\xe0\n") == "[c:0B][E0][n]"


def test_roundtrip(src):
    """Every script entry encodes back to the bytes at its place, and the files list exactly what is extracted."""
    assert sorted(p.stem for p in (ROOT / "script").glob("*.json")) == sorted(src)
    for name, d in src.items():
        fresh = entries(name, d)
        have = script(name)
        assert [(e["id"], e["jp"]) for e in have] == [(e["id"], e["jp"]) for e in fresh], name
        for e, f in zip(have, fresh):
            assert encode(e["jp"]) == cstr(d, f["off"]), e["id"]


@pytest.mark.parametrize("name", ["campdata", "citr"])
def test_offset_tables_rebuild(src, name):
    d = src[name]
    strings = [encode(e["jp"]) + b"\0" for e in script(name)]
    offs, at = [], 4 * len(strings)
    for s in strings:
        offs.append(at)
        at += len(s)
    built = struct.pack(f"<{len(offs)}I", *offs) + b"".join(strings)
    assert len(offs) == len(offset_table(d))
    assert d.startswith(built) and not any(d[len(built):])  # the rest is zero padding


def test_coverage(src):
    """Japanese in the code images is either inside an extracted string or listed in NOT_SCRIPT."""
    left = []
    for name, d in src.items():
        if name in ("campdata", "citr"):
            continue  # offset tables: test_offset_tables_rebuild covers every byte
        covered = bytearray(len(d))
        for e in entries(name, d):
            n = len(cstr(d, e["off"]))
            covered[e["off"]:e["off"] + n] = b"\1" * n
        for chunk in re.finditer(rb"[^\0]+", d):
            start = chunk.start()
            hit = next((start + r.start() for r in RUN.finditer(chunk[0]) if not covered[start + r.start()]), None)
            # short strings (one or two kana) in the ARM9 data, where a whole chunk reads as text
            if hit is None and name == "arm9" and ARM9_TEXT[0] <= start < ARM9_TEXT[1] and not any(covered[start:chunk.end()]):
                try:
                    s = chunk[0].decode("cp932")
                except UnicodeError:
                    continue
                if VALID.fullmatch(s) and KANA.search(s):
                    hit = start
            if hit is not None and not (name == "arm9" and hit in NOT_SCRIPT):
                left.append(f"{name}:{hit:06x} {d[hit:hit + 30].decode('cp932', 'replace')!r}")
    assert not left, f"{len(left)} uncovered: {left[:20]}"


def test_no_partial_overlap(src):
    """No string starts inside another: such a "pointer" is code or a table of file ids, and insert would overwrite it
    (it broke the map of s066)."""
    for name in src:
        if name in ("campdata", "citr"):
            continue
        d, end = src[name], 0
        for off in sorted(e["off"] for e in entries(name, d)):
            stop = off + len(cstr(d, off))
            assert off >= end, f"{name}:{off:06x}"
            end = stop
