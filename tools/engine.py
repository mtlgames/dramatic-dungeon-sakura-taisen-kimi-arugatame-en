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
]
# Menu code sizes windows and centres text as strlen * 6 px. CELLS returns the drawn width in 6 px cells instead
# (skips colour codes); these strlen calls go there.
STRLEN, CELLS = 0x212EF60, 0x201E248
CELLS_CODE = ("20b50021114dad680278401c002a18d0802a08d2202a09d3203a0c235a43aa18d27a8918f0e70c31401cede7012afbd0132ae9d1"
              "0278002ae6d0401c3b2af9d1e2e7481d02494843000c20bdc40b1d02ab2a0000")
CELL_CALLS = [0x202172C, 0x2043FA2, 0x2043FAC, 0x2072EC8, 0x20742C0, 0x20748F4, 0x207BD52, 0x207BDDA, 0x207BFB8,
              0x207C034, 0x207D966, 0x209851C, 0x20A567E, 0x20A5686, 0x20CC44A, 0x20DF16C, 0x20DF174, 0x20E93F6,
              0x20E941E, 0x20EA3C6, 0x20EA62A]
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


def apply(sections, res_size):
    """Patch the ARM9 sections ({ram address: bytearray}) and move the arena start past the text block."""
    def poke(addr, old, new):
        base = max(b for b in sections if b <= addr)
        d, o = sections[base], addr - base
        assert d[o:o + len(old)] == old, f"{addr:#x}: {bytes(d[o:o + len(old)]).hex()}"
        d[o:o + len(new)] = new
    for addr, old, new in PATCHES:
        poke(addr, bytes.fromhex(old), bytes.fromhex(new))
    poke(CELLS, bytes.fromhex("7a2b0ed8"), bytes.fromhex(CELLS_CODE))
    for addr in CELL_CALLS:
        poke(addr, bl(addr, STRLEN), bl(addr, CELLS))
    assert res_size <= RES_MAX, f"ARM9 text overflow {res_size:#x} is past RES_MAX"
    poke(ARENA_LIT, struct.pack("<I", ARENA_LO), struct.pack("<I", RES_BASE + (res_size + 31 & ~31)))
