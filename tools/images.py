"""Minimal PNG and GIF reading/writing, standard library only."""
import struct
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ART = ROOT / "art"

INK, BACKLIGHT = (20, 16, 12), (255, 140, 41)  # preview colors


def read_png(path):
    """Return rows of (r, g, b, a). Non-interlaced PNG, up to 8 bits."""
    data = Path(path).read_bytes()
    pos, idat, palette, alpha = 8, b"", b"", b""
    while pos < len(data):
        size = struct.unpack(">I", data[pos:pos + 4])[0]
        kind, body = data[pos + 4:pos + 8], data[pos + 8:pos + 8 + size]
        pos += 12 + size
        if kind == b"IHDR":
            width, height, depth, mode = struct.unpack(">IIBB", body[:10])
        elif kind == b"IDAT":
            idat += body
        elif kind == b"PLTE":
            palette = body
        elif kind == b"tRNS":
            alpha = body
    channels = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}[mode]
    stride = (width * channels * depth + 7) // 8
    step = max(1, channels * depth // 8)
    raw, prev, rows = zlib.decompress(idat), bytearray(stride), []

    for y in range(height):
        start = y * (stride + 1)
        method, line = raw[start], bytearray(raw[start + 1:start + 1 + stride])
        if method:
            for x in range(stride):
                a = line[x - step] if x >= step else 0
                b = prev[x]
                c = prev[x - step] if x >= step else 0
                if method == 4:
                    p = a + b - c
                    pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                    add = a if pa <= pb and pa <= pc else b if pb <= pc else c
                else:
                    add = (0, a, b, (a + b) // 2)[method]
                line[x] = (line[x] + add) & 255
        prev = line

        if depth < 8:
            values = [(line[x * depth // 8] >> (8 - depth - x * depth % 8))
                      & ((1 << depth) - 1) for x in range(width)]
        else:
            values = line
        if mode == 6:
            row = [tuple(values[i:i + 4]) for i in range(0, stride, 4)]
        elif mode == 2:
            row = [(*values[i:i + 3], 255) for i in range(0, stride, 3)]
        elif mode == 3:
            row = [(*palette[3 * v:3 * v + 3], alpha[v] if v < len(alpha) else 255)
                   for v in values]
        elif mode == 4:
            row = [(values[i],) * 3 + (values[i + 1],)
                   for i in range(0, stride, 2)]
        else:
            row = [(v * 255 // ((1 << depth) - 1),) * 3 + (255,) for v in values]
        rows.append(row)
    return rows


def _write(path, width, rows, depth, mode):
    def chunk(kind, body):
        crc = struct.pack(">I", zlib.crc32(kind + body))
        return struct.pack(">I", len(body)) + kind + body + crc

    header = struct.pack(">IIBBBBB", width, len(rows), depth, mode, 0, 0, 0)
    raw = b"".join(b"\0" + row for row in rows)
    Path(path).write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header)
                           + chunk(b"IDAT", zlib.compress(raw, 9))
                           + chunk(b"IEND", b""))


def write_bitmap(path, screen):
    """1-bit grayscale PNG for the asset pack sources: black pixel = 1."""
    width = len(screen[0])
    rows = []
    for line in screen:
        packed = bytearray((width + 7) // 8)
        for x, on in enumerate(line):
            if not on:
                packed[x // 8] |= 0x80 >> (x % 8)
        rows.append(bytes(packed))
    _write(path, width, rows, depth=1, mode=0)


def _scaled(screen, scale):
    return [[on for on in row for _ in range(scale)]
            for row in screen for _ in range(scale)]


def write_preview(path, screen, scale=4):
    """Enlarged PNG in the colors of the Flipper display."""
    big = _scaled(screen, scale)
    rows = [b"".join(bytes(INK if on else BACKLIGHT) for on in row)
            for row in big]
    _write(path, len(big[0]), rows, depth=8, mode=2)


def _lzw(pixels):
    clear, end, size = 4, 5, 3
    out, bits, count = bytearray(), 0, 0

    def emit(code):
        nonlocal bits, count
        bits |= code << count
        count += size
        while count >= 8:
            out.append(bits & 255)
            bits >>= 8
            count -= 8

    table, free = {}, end + 1
    emit(clear)
    prefix = pixels[0]
    for pixel in pixels[1:]:
        if (prefix, pixel) in table:
            prefix = table[prefix, pixel]
            continue
        emit(prefix)
        table[prefix, pixel] = free
        if free == 1 << size:
            size += 1
        free += 1
        if free == 4096:
            emit(clear)
            table, free, size = {}, end + 1, 3
        prefix = pixel
    emit(prefix)
    emit(end)
    if count:
        out.append(bits & 255)
    return bytes(out)


def write_gif(path, frames, scale=4):
    """Looping two-color GIF; frames is a list of (screen, milliseconds)."""
    width = len(frames[0][0][0]) * scale
    height = len(frames[0][0]) * scale
    data = bytearray(b"GIF89a" + struct.pack("<HHBBB", width, height, 0x80, 0, 0))
    data += bytes(BACKLIGHT) + bytes(INK)
    data += b"\x21\xff\x0bNETSCAPE2.0\x03\x01\x00\x00\x00"  # loop forever
    for screen, millis in frames:
        data += b"\x21\xf9\x04\x00" + struct.pack("<H", millis // 10) + b"\0\0"
        data += b"\x2c" + struct.pack("<HHHHB", 0, 0, width, height, 0)
        packed = _lzw([v for row in _scaled(screen, scale) for v in row])
        data.append(2)
        for i in range(0, len(packed), 255):
            block = packed[i:i + 255]
            data += bytes((len(block),)) + block
        data.append(0)
    Path(path).write_bytes(bytes(data) + b"\x3b")
