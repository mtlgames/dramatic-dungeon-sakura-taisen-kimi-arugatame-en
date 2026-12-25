"""The game's text: codec and where every string is (docs/re/text.md). Used by extract.py, the tests and the build.

Codec: cp932 with control bytes as bracket tokens. [n] newline, [r] CR, [c:XX] colour (01 XX), [XX] any other byte
(also the second spelling cp932 has for some characters), so encode(decode(b)) == b for every string.
"""
import functools
import re
import struct
from pathlib import Path

import ndspy.code
import ndspy.rom

ROOT = Path(__file__).resolve().parents[1]
ROM = ROOT / "rom" / "Dramatic Dungeon Sakura Taisen - Kimi Arugatame.nds"

TOKEN = re.compile(r"\[(?:n|r|c:[0-9A-F]{2}|[0-9A-F]{2})\]")
ARM9_BASE = 0x2000000
OVL_BASE = 0x227C3C0  # overlays 1-34 all load here
SHOW_LINE, SPEAKER, PAGE_WAIT = 0x20E5AC4, 0x20E5B38, 0x20E5B14
ARM9_TEXT = (0x150000, 0x1B0000)  # pointer strings outside this range are code bytes
JP = re.compile("[ぁ-ヿ一-龠々！-ｚ　-〿…‥○×△□◎♪～・ー―☆★]")
# what a real string is made of; anything else at a pointer target is binary data
VALID = re.compile(r"(?:\x01[\x01-\x0f]|\x13[ 0-9,%d]*;|\r|\n|[^\x00-\x1f\x7f\uff61-\uff9f\ue000-\uf8ff])+")


def decode(b):
    out, i = [], 0
    while i < len(b):
        c = b[i]
        if c == 0x0A:
            out.append("[n]")
        elif c == 0x0D:
            out.append("[r]")
        elif c == 1 and i + 1 < len(b) and b[i + 1] < 0x20:
            out.append(f"[c:{b[i + 1]:02X}]")
            i += 1
        elif 0x20 <= c < 0x7F and c != 0x5B:
            out.append(chr(c))
        else:
            n = 2 if (0x81 <= c <= 0x9F or 0xE0 <= c <= 0xFC) and i + 1 < len(b) else 1
            try:
                ch = b[i:i + n].decode("cp932")
                if c < 0x80 or ch.encode("cp932") != b[i:i + n]:
                    raise UnicodeError
                out.append(ch)
            except UnicodeError:
                n = 1
                out.append(f"[{c:02X}]")
            i += n - 1
        i += 1
    return "".join(out)


def encode(text):
    out, i = bytearray(), 0
    while i < len(text):
        m = TOKEN.match(text, i)
        if m:
            code = m[0][1:-1]
            if code in ("n", "r"):
                out.append(0x0A if code == "n" else 0x0D)
            elif code.startswith("c:"):
                out += bytes((1, int(code[2:], 16)))
            else:
                out.append(int(code, 16))
            i = m.end()
        else:
            if text[i] == "[":
                raise ValueError(f"unknown code in {text!r}")
            out += text[i].encode("cp932")
            i += 1
    return bytes(out)


def cstr(d, o):
    return bytes(d[o:d.index(b"\0", o)])


def pointers(d, base):
    """target offset -> offsets of the aligned words holding its address."""
    out = {}
    for i in range(0, len(d) - 3, 4):
        v = struct.unpack_from("<I", d, i)[0]
        if base <= v < base + len(d):
            out.setdefault(v - base, []).append(i)
    return out


def pointed_strings(d, base, lo=0, hi=None):
    out = {}
    for o, refs in pointers(d, base).items():
        if not lo <= o < (hi or len(d)):
            continue
        end = d.find(b"\0", o)
        if end <= o:
            continue
        try:
            s = bytes(d[o:end]).decode("cp932")
        except UnicodeError:
            continue
        if JP.search(s) and VALID.fullmatch(s):
            out[o] = refs
    return out


def offset_table(d):
    """CAMPDATA.DAT / CITR.DAT: u32 offset per string, then the strings."""
    count = struct.unpack_from("<I", d)[0] // 4
    return struct.unpack_from(f"<{count}I", d)


def thumb_calls(d, base):
    """Linear sweep of Thumb code: (offset, target, r0, r1) per BL/BLX, with the constants loaded before it."""
    regs, i = {}, 0
    while i < len(d) - 1:
        h = struct.unpack_from("<H", d, i)[0]
        if h >> 11 == 9:  # ldr rX, [pc, #imm]
            a = ((i + 4) & ~3) + (h & 255) * 4
            if a + 4 <= len(d):
                regs[h >> 8 & 7] = struct.unpack_from("<I", d, a)[0]
        elif h >> 11 == 4:  # movs rX, #imm
            regs[h >> 8 & 7] = h & 255
        elif h >> 11 == 0x1E and i + 3 < len(d):
            h2 = struct.unpack_from("<H", d, i + 2)[0]
            if h2 >> 11 in (0x1F, 0x1D):
                off = (h & 0x7FF) << 12 | (h2 & 0x7FF) << 1
                if off & 0x400000:
                    off -= 0x800000
                target = base + i + 4 + off
                yield i, target & ~3 if h2 >> 11 == 0x1D else target, regs.get(0), regs.get(1)
                regs, i = {}, i + 4
                continue
        i += 2


def arm9_slots(d):
    """Strings stored inline in tables, with no pointer of their own: (offset, field size with the NUL)."""
    # character table: 36-byte records, name in the 16 bytes at +16
    for i in range(37):
        yield 0x18B7F8 + 36 * i, 16
    # command verbs: [u8 kind][name], each record padded to 4 bytes
    o = 0x1A71E4
    while o < 0x1A72A4:
        end = d.index(b"\0", o + 1)
        size = (end + 1 - o + 3) & ~3
        yield o + 1, size - 1
        o += size


@functools.lru_cache(maxsize=1)
def load_rom(path=ROM):
    """source name -> bytes: the two offset-table files, the decompressed ARM9 and overlays 1-34."""
    rom = ndspy.rom.NintendoDSRom.fromFile(str(path))
    arm9 = ndspy.code.MainCodeFile(rom.arm9, rom.arm9RamAddress)
    src = {"campdata": bytes(rom.getFileByName("text/CAMPDATA.DAT")),
           "citr": bytes(rom.getFileByName("text/CITR.DAT")),
           "arm9": b"".join(bytes(s.data) for s in arm9.sections)}
    ovs = rom.loadArm9Overlays(range(1, 35))
    for i, ov in sorted(ovs.items()):
        assert ov.ramAddress == OVL_BASE and not ov.compressed
        src[f"ov{i:02}"] = bytes(ov.data)
    return src


def entries(name, d):
    """Script entries of one source in reading order: {id, off, jp} plus speaker / page on story lines, max (bytes)
    on fixed fields."""
    if name in ("campdata", "citr"):
        return [{"id": f"{name}:{i:05}", "off": o, "jp": decode(cstr(d, o))}
                for i, o in enumerate(offset_table(d))]
    story, order, found = {}, {}, {}
    if name == "arm9":
        for o in pointed_strings(d, ARM9_BASE, *ARM9_TEXT):
            found[o], order[o] = {}, o
        for o, size in arm9_slots(d):
            if JP.search(cstr(d, o).decode("cp932")):
                found[o], order[o] = {"max": size - 1}, o
    else:
        for o, refs in pointed_strings(d, OVL_BASE).items():
            found[o], order[o] = {}, min(refs)
        speaker, page = None, 0
        for at, target, r0, _ in thumb_calls(d, OVL_BASE):
            if target == SPEAKER:
                speaker, page = r0, page + 1
            elif target == PAGE_WAIT:
                page += 1
            elif target == SHOW_LINE and r0 and r0 - OVL_BASE in found:
                o = r0 - OVL_BASE
                if o not in story:
                    story[o] = True
                    order[o] = at
                    found[o] = {"page": page, **({} if speaker is None else {"speaker": f"c{speaker}"})}
    return [{"id": f"{name}:{o:06x}", "off": o, "jp": decode(cstr(d, o)), **found[o]}
            for o in sorted(found, key=order.get)]
