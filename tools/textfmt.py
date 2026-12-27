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
SHOW_LINE, PAGE_WAIT, CLOSE = 0x20E5AC4, 0x20E5B14, 0x20E5B20
SPEAKERS = 0x20E5B38, 0x20E5B2C  # (character, face); (character) with face 0
PORTRAIT = 0x20E5B4C  # (portrait number): phone calls
ARM9_TEXT = (0x150000, 0x1B0000)  # pointer strings outside this range are code bytes
MIC_LISTS = (0x1AB424, 0x1AB7D0)  # pointers to the words of the speech recognition: mic_words()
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
    """Text offset -> its pointers. A word that leads inside another string is no pointer: code, or a table of small
    numbers (file ids 0219 021A read as 021A0219)."""
    out, end = {}, 0
    for o, refs in sorted(pointers(d, base).items()):
        if not lo <= o < (hi or len(d)) or o < end:
            continue
        stop = d.find(b"\0", o)
        if stop <= o:
            continue
        try:
            s = bytes(d[o:stop]).decode("cp932")
        except UnicodeError:
            continue
        if JP.search(s) and VALID.fullmatch(s):
            out[o], end = refs, stop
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
    # character table: 36-byte records, name in the 16 bytes at +20
    for i in range(38):
        yield 0x18B7D4 + 36 * i, 16
    # command verbs: [u8 kind][name], each record padded to 4 bytes
    o = 0x1A71CC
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


def story_lines(d, base, strings):
    """Lines passed to show_line: string offset -> (offset of the first call, {page, speaker, row}). Same page = one box.
    row (1 or 2) marks a line whose box is not a unit: the compiler keeps equal strings once, so one line of that box is
    also drawn in other boxes, beside other lines. with = the Japanese beside it in its first box."""
    pages, speaker = [[]], None
    for at, target, r0, _ in thumb_calls(d, base):
        if target in SPEAKERS or target == PORTRAIT:
            speaker = portrait_owner(r0) if target == PORTRAIT and r0 is not None else r0
            pages.append([])
        elif target in (PAGE_WAIT, CLOSE):  # what follows CLOSE without a speaker call is narration
            speaker = None if target == CLOSE else speaker
            pages.append([])
        elif target == SHOW_LINE:
            last = pages[-1]
            # not ours to translate ("%s", or a name from RAM), but it takes a line of the box
            o = r0 - base if r0 and r0 - base in strings else decode(cstr(d, r0 - base)) if r0 and 0 <= r0 - base < len(d) else "%s"
            # a box holds two lines: a longer page is the branches of an if (one text per captain), split at the jumps
            if len(last) >= 2 and any(d[i + 1] >> 3 == 0x1C for i in range(last[-1][0] + 4, at, 2)):
                pages.append([])
            pages[-1].append((at, o, speaker))
    boxes = {}
    for lines in pages:
        for _, o, _ in lines:
            boxes.setdefault(o, set()).add(tuple(x[1] for x in lines))
    out, page = {}, 0
    for lines in filter(None, pages):
        shared = any(isinstance(o, str) or len(boxes[o]) > 1 for _, o, _ in lines)
        page += 1
        for n, (at, o, who) in enumerate(lines):
            if o not in out and not isinstance(o, str):
                page += shared and n > 0
                beside = lines[n - 1 if n else 1][1] if len(lines) > 1 else ""
                out[o] = at, {"page": page, **({} if who is None else {"speaker": f"c{who}"}),
                              **({"row": n + 1, "with": beside if isinstance(beside, str) else decode(cstr(d, beside))}
                                 if shared and len(lines) > 1 else {})}
    return out


@functools.lru_cache(maxsize=None)
def portrait_owner(n):
    """Character id a portrait number belongs to: the nearest first portrait below it (table at 0x217B254)."""
    d = load_rom()["arm9"]
    first = [struct.unpack_from("<h", d, 0x17B254 + 4 * i)[0] for i in range(1, 0xAB)]
    return 1 + max((i for i, p in enumerate(first) if 0 < p <= n), key=lambda i: (first[i], -i))


def ally_lines(d):
    """Dungeon lines of the allies: string offset -> character id. One 0x188-byte table per character from id 8 on;
    a line about the captain has two pointers (Ogami, Shinjiro). The slot at 0x68 is the captain calling the ally."""
    out = {}
    for who in range(8, 37):
        for i in range(0, 0x188, 4):
            o = struct.unpack_from("<I", d, 0x1917A8 + (who - 8) * 0x188 + i)[0] - ARM9_BASE
            out.setdefault(o, 1 + (i & 7) // 4 if i & ~7 == 0x68 else who)
    return out


@functools.lru_cache(maxsize=1)
def item_readings():
    """ARM9 offset of an item name's kana reading -> offset of the name (first two words of an item record). The
    reading is what the player types on a blank seal; the build writes it from the English name."""
    d = load_rom()["arm9"]
    text = lambda p: ARM9_TEXT[0] <= p - ARM9_BASE < ARM9_TEXT[1]  # noqa: E731
    out = {}
    for o, refs in pointed_strings(d, ARM9_BASE, *ARM9_TEXT).items():
        for r in refs:
            name, after = struct.unpack_from("<2I", d, r + 4)
            if 0x19A900 <= r < 0x19F140 and text(name) and not text(after) and re.fullmatch("[ぁ-んーＡ-Ｚａ-ｚ０-９・＆！]+",
                                                                                              decode(cstr(d, o))):
                out[o] = name - ARM9_BASE
    return out


@functools.lru_cache(maxsize=1)
def mic_words():
    """ARM9 offsets of the names the speech recognition listens for (lists at 0x21AC12C and 0x21AB6B4, 0x20E7540)."""
    d = load_rom()["arm9"]
    word = lambda o: struct.unpack_from("<I", d, o)[0]  # noqa: E731
    out = set()
    for table, n in ((0x1AC12C, 36), (0x1AB6B4, 6)):
        for i in range(n):
            p = word(table + 4 * i)
            while 0x21AB000 <= p < 0x21AC000 and word(p - ARM9_BASE):
                out.add(word(p - ARM9_BASE) - ARM9_BASE)
                p += 4
    return out


def entries(name, d):
    """Script entries of one source in reading order: {id, off, jp} plus speaker / page on story lines, max (bytes)
    on fixed fields."""
    if name in ("campdata", "citr"):
        return [{"id": f"{name}:{i:05}", "off": o, "jp": decode(cstr(d, o))}
                for i, o in enumerate(offset_table(d))]
    order, found = {}, {}
    if name == "arm9":
        for o in pointed_strings(d, ARM9_BASE, *ARM9_TEXT):
            found[o], order[o] = {}, o
        for o, size in arm9_slots(d):
            if JP.search(cstr(d, o).decode("cp932")):
                found[o], order[o] = {"max": size - 1}, o
        for o, who in ally_lines(d).items():
            if o in found:
                found[o]["speaker"] = f"c{who}"
        for o, (_, line) in story_lines(d, ARM9_BASE, found).items():
            found[o].update(line)
    else:
        for o, refs in pointed_strings(d, OVL_BASE).items():
            found[o], order[o] = {}, min(refs)
        for o, (at, line) in story_lines(d, OVL_BASE, found).items():
            found[o], order[o] = line, at
    return [{"id": f"{name}:{o:06x}", "off": o, "jp": decode(cstr(d, o)), **found[o]}
            for o in sorted(found, key=order.get)]
