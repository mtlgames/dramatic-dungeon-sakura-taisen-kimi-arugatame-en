"""CRILAYLA decompression. This game's cpk stores the blocks with the 8-byte magic zeroed."""
import struct


def decompress(data):
    size, csize = struct.unpack_from("<II", data, 8)
    head = data[16 + csize:16 + csize + 0x100]
    out = bytearray(size)
    bits = nbits = 0
    at = 16 + csize

    def take(n):
        nonlocal bits, nbits, at
        while nbits < n:
            at -= 1
            bits = (bits << 8 | data[at]) & 0xFFFFFF
            nbits += 8
        nbits -= n
        return bits >> nbits & ((1 << n) - 1)

    w = size
    while w > 0:
        if not take(1):
            w -= 1
            out[w] = take(8)
            continue
        src = w - 1 + take(13) + 3
        length = 3
        for n in (2, 3, 5, 8):
            v = take(n)
            length += v
            if v != (1 << n) - 1:
                break
        else:
            while v == 255:
                v = take(8)
                length += v
        for _ in range(min(length, w)):
            w -= 1
            out[w] = out[src]
            src -= 1
    return bytes(head) + bytes(out)
