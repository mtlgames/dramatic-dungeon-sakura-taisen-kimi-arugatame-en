"""Engine patches: proportional ASCII (VWF) and room for longer text (docs/re/text.md §Engine).

The game draws ASCII from its small font (font/LD937742.dat, 6x12 1bpp, 12-byte records: SJIS code, 9 bytes of
pixels, a spare byte) at a fixed 6 px. The rebuilt font is in ASCII order, inked from column 1, and keeps each
character's advance in the spare byte; the draw and measure routines read it from there.
Digits and the game's own spaces (0x20, "%3d" padding) stay 6 px so number columns line up; spaces in our text are
0x7F (SPACE), 4 px.
"""
import struct

FONT = "font/LD937742.dat"
SPACE = "\x7f"
ARENA_LO = 0x2284760      # OS_GetInitArenaLo(main) = end of the largest overlay
ARENA_LIT = 0x211ED60     # its literal
OVL_ROOM = 0x4000         # how far the story overlays may grow past it
RES_BASE = ARENA_LO + OVL_ROOM  # autoload block for ARM9 text that no longer fits
RES_MAX = 0x10000         # shortcut: the heap has 300 KB free at worst (docs/re/text.md); raise if text needs it

# (address, original bytes, new bytes)
PATCHES = [
    # 201E20C glyph lookup: font + (c - 0x20) * 12 + 2; then 201E22C measure: r5 += advance of *r4++
    (0x201E20C, "f8b5071c3b68", "02681378521c0260203b0c225343034a9268921cd2180a6001207047c40b1d02"
                                "2078641c20380c214843034989684018c07a2d18704700bfc40b1d02"),
    (0x201EBA6, "ad1d641c", "fff741fb"),                          # measure: bl 201E22C instead of 6 px
    (0x1FF8112, "1822996e2420", "9a6e118b0398407a0918908c40189084c046"),  # draw: x += spacing + advance
    # glyph blit's right-edge test: an ASCII cell may start up to 2 px before the edge (was 6: a final "." or "!" was
    # dropped); blank columns past the edge aren't written. Needs the text itself to fit (boxgate.py).
    (0x201E6CC, "0199002912db0c99ca00191c521a009991420bdc", "019a002a12db0c9ad200521a043bc0469a420bdb"),
    (0x2022142, "2028", "7f28"),                                # automatic line break: at our space
    (0x2022294, "2028", "7f28"),
    # nicknamed items: "薬:" and "袋:" are copied as 4 bytes before the nickname; "Med:" and "Bag:" need their NUL: strcpy
    (0x20667EC, "1a784a555978417099788170d978", "191cc8f0c1fbc046c046c046c046"), (0x20667FC, "c170", "c046"),
    (0x20668F2, "1a784a555978417099788170d978", "191cc8f03efbc046c046c046c046"), (0x2066902, "c170", "c046"),
    # dungeon menu's status panel, 144 px at x 104: 200 px at x 48 from the start. Grown when drawn (fit.s), its text
    # moved left and the face, placed before that, covered the name and level
    (0x2074C80, "6821", "3021"), (0x2074C8E, "9021", "c821"), (0x2074C92, "943a", "cc3a"),
    # headings "Options" (72 px) and "Hint" (48 px): text x 6 -> centred
    (0x207FD84, "0621", "1121"), (0x2077A62, "0621", "0e21"),
    (0x21783E0, "253032642e257300", "2532642e20257300"),       # hint list: "%02d.%s" -> "%2d. %s"
]
# Menu code sizes windows and centres text as strlen * 6 px. CELLS returns the drawn width in 6 px cells instead
# (skips colour codes); these strlen calls go there.
STRLEN, CELLS = 0x212EF60, 0x201E248
CELLS_CODE = ("20b50021114dad680278401c002a18d0802a08d2202a09d3203a0c235a43aa18d27a8918f0e70c31401cede7012afbd0132ae9d1"
              "0278002ae6d0401c3b2af9d1e2e7481d02494843000c20bdc40b1d02ab2a0000")
CELL_CALLS = [0x202172C, 0x2043FA2, 0x2043FAC, 0x2072EC8, 0x20742C0, 0x20748F4, 0x207D966, 0x20A567E, 0x20A5686,
              0x20DF16C, 0x20DF174, 0x20E93F6, 0x20E941E, 0x20EA3C6, 0x20EA62A]
# the same calls in overlays ({overlay: addresses}): their copies of the "erase the Kotodama?" window
OVL_CELL_CALLS = {9: [0x227D56E, 0x227D596], 10: [0x227D882, 0x227D8AA]}
# {overlay: [(address, original bytes, new bytes)]}. 37 = Nintendo's Wi-Fi setup: dwc/utility.bin holds its text and
# pictures in seven languages; the getter of the language the game asks for (0 = Japanese) returns 1 = English
OVL_PATCHES = {37: [(0x2253F02, "0078", "0120")]}
# Kotodama tags. The game takes the name's length for its slots on the gear (a rule) and for its coloured block (a look):
# TAG_SLOTS returns the Japanese length from a table, so the rules stay; the blocks fit the English.
TAG_NAMES, TAG_COUNT = 0x219EAB8, 115
TAG_BLOCKS = [0x207BD52, 0x207BDDA, 0x207BFB8, 0x209851C]  # strlen calls: halved afterwards, so cells + 1
TAG_SLOTS = 0x20CC444, "08b5fff7f1ff62f089fdc003001408bd"
TAG_ROW = 0x207C002, "3c1c04940398002861dd0c217143"    # the item window's row: tools/asm/tags.s
TAG_HEADING = 0x207BF96, "a4f79ffd0298711e1c30"         # "Kotodama" before the row: left out, the tags need the room
TAGS_CODE = ("f0b585b0041c0d1c161c1f1c002000900190002f3bdd0099481c0090281c00f0efff00280ad01b49095c7f1a01f0e8ff029002f0e5ff"
             "0130400803e0013f16490291012003900c2141438919dc291edc0491201c311c102203f0d2ff201c0199039a04f0cdff201c311c1022"
             "03f0c8ff201c0a49029a05f0c3ff07490298884203d001980221081a0190049ec1e705b0f0bd00bf")
TAGS_CALLS = {0x1E: 0x20C9834, 0x2C: 0x20CC42C, 0x32: CELLS, 0x58: 0x20208F8, 0x62: 0x2021818, 0x6C: 0x20208F8, 0x76: 0x2020AD8}
TAG_BLANK, TAG_FORMAT = 0x2178A2C, 0x2177FAC
# Menu windows grow to their longest line when they are first drawn: tools/asm/fit.s
FIT_CODE = ("f0b582b06068013039d1256b0a2026561820205e0090013e1fd400202f56013f17d4b90069180191086a011c0a7801310a2af4d0002af9d1"
            "00f0e2ff41004018400001990989401800998842e7dd0090e5e7b62080002d18dde700981821615e88420cdd0730c008c00020831421"
            "615e0918f822521a02d5a18a8918a1821420225e02b0f0bd")
FIT_CALL, FIT_AT = 0x38, (0x2020D26, "1420225e")
PUNCT, PUNCT_TABLE, SPACE_PTR = "!\"#$%&'()*+,-./:;<=>?@[\\]^_`{|}~", 0x2155964, 0x21559E4

# redrawn: straight quotes (the game has only the closing pair)
OWN = {'"': ["#.#", "#.#", "#.#"], "'": ["#", "#", "#"], "`": ["#.", ".#"]}


def bl(at, target):
    """Thumb BL."""
    off = target - at - 4
    return struct.pack("<HH", 0xF000 | off >> 12 & 0x7FF, 0xF800 | off >> 1 & 0x7FF)


def sjis_codes(arm9):
    """ASCII character -> 2-byte code the game's own lookup uses."""
    def at(ptr):
        a = struct.unpack_from("<I", arm9, ptr - 0x2000000)[0] - 0x2000000
        return bytes(arm9[a:a + 2])
    out = {" ": at(SPACE_PTR)}
    out.update({c: at(PUNCT_TABLE + 4 * i) for i, c in enumerate(PUNCT)})
    for first, last, code in (("0", "9", 0x824F), ("A", "Z", 0x8260), ("a", "z", 0x8281)):
        out.update({chr(c): struct.pack(">H", code + c - ord(first)) for c in range(ord(first), ord(last) + 1)})
    return out


def font(orig, arm9):
    """(new font file, {character: advance})."""
    recs = {orig[i:i + 2]: orig[i + 2:i + 11] for i in range(0, len(orig), 12)}
    out, widths = bytearray(), {}
    codes = sjis_codes(arm9)
    for n in range(0x20, 0x80):
        c = chr(n)
        if c in OWN:
            rows = [sum(1 << x for x, p in enumerate(r) if p == "#") for r in OWN[c]] + [0] * (12 - len(OWN[c]))
        elif c == SPACE:
            rows = [0] * 12
        else:
            bits = int.from_bytes(recs[codes[c]], "little")
            rows = [bits >> 6 * y & 63 for y in range(12)]
            if c in "pq":  # one-pixel descenders read as "o" / "a"
                rows[11] = rows[10]
        ink = 0
        for r in rows:
            ink |= r
        if c.isdigit():
            width = 6
        elif ink:
            left = (ink & -ink).bit_length() - 1
            rows = [r >> left << 1 for r in rows]
            width = (ink >> left).bit_length() + 1
            assert width <= 6, c
        else:
            width = 4 if c == SPACE else 6
        out += struct.pack("<H", n) + sum(r << 6 * y for y, r in enumerate(rows)).to_bytes(9, "little") + bytes([width])
        widths[c] = width
    widths[SPACE] = 4
    return bytes(out), widths


def tag_code(base, arm9):
    """(code and slot table to load at base, [(address, old, new)]); arm9 = the original image."""
    row = bytearray.fromhex(TAGS_CODE)
    for at, target in TAGS_CALLS.items():
        row[at:at + 4] = bl(base + at, target)
    up = base + len(row) + 12
    table = up + 12
    names = struct.unpack_from(f"<{TAG_COUNT}I", arm9, TAG_NAMES - 0x2000000)
    slots = bytes((arm9.index(b"\0", p - 0x2000000) - (p - 0x2000000)) // 2 for p in names)
    assert set(slots) == {1, 2, 3}
    row += struct.pack("<3I", table, TAG_BLANK, TAG_FORMAT)
    row += b"\x08\xb5" + bl(up + 2, CELLS) + b"\x40\x1c\x08\xbd\0\0"  # push {r3,lr}; cells; +1; pop {r3,pc}
    call = bytes.fromhex("281c0099029a039b") + bl(TAG_ROW[0] + 8, base)  # (r5, item, x, slots), then to the end
    at = TAG_HEADING[0]
    patches = [(at, bytes.fromhex(TAG_HEADING[1]), bytes.fromhex("c046c0460298711e0030")),
               (TAG_ROW[0], bytes.fromhex(TAG_ROW[1]), call + bytes.fromhex("5fe0")),
               # ldr r1, =table; ldrb r0, [r1, r0]; bx lr
               (TAG_SLOTS[0], bytes.fromhex(TAG_SLOTS[1]), bytes.fromhex("0149085c7047c046") + struct.pack("<2I", table, 0))]
    patches += [(a, bl(a, STRLEN), bl(a, up)) for a in TAG_BLOCKS]
    return bytes(row) + slots, patches


def fit_code(base, _arm9):
    code = bytearray.fromhex(FIT_CODE)
    code[FIT_CALL:FIT_CALL + 4] = bl(base + FIT_CALL, CELLS)
    at, old = FIT_AT
    return bytes(code), [(at, bytes.fromhex(old), bl(at, base))]


def apply(sections, res_size, patches=()):
    """Patch the ARM9 sections ({ram address: bytearray}) and move the arena start past the text block.
    patches: more (address, old bytes, new bytes)."""
    def poke(addr, old, new):
        base = max(b for b in sections if b <= addr)
        d, o = sections[base], addr - base
        assert d[o:o + len(old)] == old, f"{addr:#x}: {bytes(d[o:o + len(old)]).hex()}"
        d[o:o + len(new)] = new
    for addr, old, new in PATCHES:
        poke(addr, bytes.fromhex(old), bytes.fromhex(new))
    for addr, old, new in patches:
        poke(addr, old, new)
    poke(CELLS,bytes.fromhex("7a2b0ed8"), bytes.fromhex(CELLS_CODE))
    for addr in CELL_CALLS:
        poke(addr, bl(addr, STRLEN), bl(addr, CELLS))
    assert res_size <= RES_MAX, f"ARM9 text overflow {res_size:#x} is past RES_MAX"
    poke(ARENA_LIT, struct.pack("<I", ARENA_LO), struct.pack("<I", RES_BASE + (res_size + 31 & ~31)))
