"""Put English back into the text sources (textfmt.load_rom layout): strings go into the space the replaced Japanese
leaves free, every pointer to them is rewritten, the rest is appended (overlays: at their end; ARM9: a new block)."""
import struct

from engine import SPACE
from textfmt import ARM9_BASE, MIC_LISTS, OVL_BASE, TOKEN, cstr, encode, entries, mic_words, offset_table, pointers


def to_game(en):
    """English script text -> bytes. Spaces become the 4 px space; code tokens stay."""
    out, at = [], 0
    for m in TOKEN.finditer(en):
        out += [en[at:m.start()].replace(" ", SPACE), m[0]]
        at = m.end()
    return encode("".join(out) + en[at:].replace(" ", SPACE))


def table(d, en, name):
    """CAMPDATA.DAT / CITR.DAT with the lines in `en` replaced."""
    strings = [en.get(f"{name}:{i:05}", cstr(d, o)) + b"\0" for i, o in enumerate(offset_table(d))]
    offs, at = [], 4 * len(strings)
    for s in strings:
        offs.append(at)
        at += len(s)
    return (struct.pack(f"<{len(offs)}I", *offs) + b"".join(strings)).ljust(len(d), b"\0")


def image(d, base, name, en, spill):
    """Code image with the strings in `en` replaced. spill = (address, bytearray) that takes what doesn't fit."""
    d, ents = bytearray(d), entries(name, d)
    used, free = bytearray(len(d)), bytearray(len(d))
    todo, refs = {}, pointers(d, base)
    mic = mic_words() if name == "arm9" else ()
    for e in ents:
        o, n = e["off"], len(cstr(d, e["off"])) + 1
        new = en.get(e["id"])
        if new is None:
            used[o:o + n] = b"\1" * n
        elif "max" in e:
            assert len(new) <= e["max"], f"{e['id']}: {len(new)} bytes, room for {e['max']}"
            size = e["max"] + 1
            d[o:o + size] = new.ljust(size, b"\0")
            used[o:o + size] = b"\1" * size
        else:
            slots = refs.get(o, [])
            if o in mic:  # the speech recognition still needs the kana; only the other pointers change
                used[o:o + n] = b"\1" * n
                slots = [r for r in slots if not MIC_LISTS[0] <= r < MIC_LISTS[1]]
            else:
                free[o:o + n] = b"\1" * n
            if (reading := en.get(e["id"] + ":reading")) is not None:  # item record: [reading][name] slots
                first = [r for r in slots if r + 4 in slots]
                slots = [r for r in slots if r not in first]
                todo.setdefault(reading, []).extend(first)
            todo.setdefault(new, []).extend(slots)
    spans, i = [], 0
    while (i := free.find(1, i)) >= 0:  # runs of free bytes, 4-aligned, with the zero padding behind each string
        j = i
        while j < len(d) and not used[j] and (free[j] or (d[j] == 0 and j % 4)):
            j += 1
        spans.append([i + 3 & ~3, j])
        i = max(j, i + 1)
    for a, b in spans:
        d[a:b] = bytes(max(0, b - a))
    for new, slots in sorted(todo.items(), key=lambda t: -len(t[0])):
        data = new + b"\0"
        span = next((s for s in spans if s[1] - s[0] >= len(data)), None)
        if span:
            at = span[0]
            d[at:at + len(data)] = data
            span[0] = at + len(data) + 3 & ~3
            addr = base + at
        else:
            addr = spill[0] + len(spill[1])
            spill[1].extend(data.ljust(len(data) + 3 & ~3, b"\0"))
        for r in slots:
            struct.pack_into("<I", d, r, addr)
    return d


def overlay(d, bss, name, en, limit):
    """Story overlay: (new bytes, new bss size). What doesn't fit goes after its bss, which then becomes file bytes."""
    spill = (OVL_BASE + len(d) + bss, bytearray())
    out = image(d, OVL_BASE, name, en, spill)
    if not spill[1]:
        return bytes(out), bss
    out += bytes(bss) + spill[1]
    out = out.ljust(len(out) + 31 & ~31, b"\0")
    assert OVL_BASE + len(out) <= limit, f"{name}: ends at {OVL_BASE + len(out):#x}, limit {limit:#x}"
    return bytes(out), 0


def arm9(d, en, spill_base):
    """Concatenated ARM9 sections: (new bytes, text block that loads at spill_base)."""
    spill = (spill_base, bytearray())
    return image(d, ARM9_BASE, "arm9", en, spill), bytes(spill[1])
