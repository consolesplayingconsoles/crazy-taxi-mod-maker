#!/usr/bin/env python3
"""A mod's subtitle (the text given) painted under the CRAZY TAXI logo of the title screen: SPRCOMM.BIN with the logo's
bottom flame tiles redrawn.

The logo is sprCOMM textures 100-112 (texture table at 0C1433D8 in 1ST_READ.BIN: 16-byte entries h<<16|w, format, address, 0; the file
loads at 0CB40000), drawn by execAdvSprite: 106-112 (64x64) at x 80+64k, y 304, under the lower flames. They are VQ ARGB4444 (a
256-entry codebook of 2x2 blocks, then the block indices in twiddled order) and stored upside down. The text lands in the
transparent strip of 106-112, right-aligned under the TM.

Each tile the text touches keeps its codebook entries and block indices; the text's new 2x2 blocks take the entries the tile does
not use. If there are more than the free entries, the rarest of them take the nearest entry already there. So the file keeps its
size, the logo its bytes, and every other texture its bytes.

The text is drawn with the font below: 5x7 capitals, digits and a few marks, doubled, slanted and outlined in black. Lowercase is
drawn as capitals. Python standard library only, plain integer maths: the same steps run in a browser patcher.

    subtitle.py <text> <SPRCOMM.BIN original> <1ST_READ.BIN original> <SPRCOMM.BIN out> [preview.png]
"""
import struct
import sys
import zlib

RIGHT = 488          # right edge of the text: under the TM
LEFT = 48            # left edge of the lower tiles (106 at x 80, 64 wide)
BASELINE = 328       # the row under the text
SCALE = 2            # each font pixel is SCALE x SCALE screen pixels
SLANT = 4            # the italic slant: one pixel right every SLANT rows up
OUTLINE = 2          # black outline width, pixels
GAP = 1              # font pixels between letters
WHITE, BLACK = 0xFFFF, 0xF000    # ARGB4444

BASE = 0x0CB40000
TABLE = 0x0C1433D8
EXE = 0x0C010000
TILES = [(106 + k, 80 + 64 * k, 304) for k in range(7)]

FONT = {     # 5 wide, 7 high; '#' set
    "A": " ### #   ##   #######   ##   ##   #", "B": "#### #   ##   ##### #   ##   ##### ",
    "C": " ### #   ##    #    #    #   # ### ", "D": "#### #   ##   ##   ##   ##   ##### ",
    "E": "######    #    #### #    #    #####", "F": "######    #    #### #    #    #    ",
    "G": " ### #   ##    # ####   ##   # ####", "H": "#   ##   ##   #######   ##   ##   #",
    "I": " ###   #    #    #    #    #   ### ", "J": "  ###   #    #    #    ##   # ###  ",
    "K": "#   ##  # # #  ##   # #  #  # #   #", "L": "#    #    #    #    #    #    #####",
    "M": "#   ### ### # ##   ##   ##   ##   #", "N": "#   ###  ## # ##  ###   ##   ##   #",
    "O": " ### #   ##   ##   ##   ##   # ### ", "P": "#### #   ##   ##### #    #    #    ",
    "Q": " ### #   ##   ##   ## # ##  #  ## #", "R": "#### #   ##   ##### # #  #  # #   #",
    "S": " #####    #     ###     #    ##### ", "T": "#####  #    #    #    #    #    #  ",
    "U": "#   ##   ##   ##   ##   ##   # ### ", "V": "#   ##   ##   ##   ##   # # #   #  ",
    "W": "#   ##   ##   ## # ## # ### ###   #", "X": "#   ##   # # #   #   # # #   ##   #",
    "Y": "#   ##   # # #   #    #    #    #  ", "Z": "#####    #   #   #   #   #    #####",
    "0": " ### #   ##  ### # ###  ##   # ### ", "1": "  #   ##    #    #    #    #   ### ",
    "2": " ### #   #    #   #   #   #   #####", "3": "#####   #   #     #     ##   # ### ",
    "4": "   #   ##  # # #  # #####   #    # ", "5": "######    ####     #    ##   # ### ",
    "6": "  ##  #   #    #### #   ##   # ### ", "7": "#####    #   #   #   #    #    #   ",
    "8": " ### #   ##   # ### #   ##   # ### ", "9": " ### #   ##   # ####    #   #  ##  ",
    " ": " " * 35, ".": " " * 30 + "  #  ", ",": " " * 25 + "  #   #   ",
    "!": "  #    #    #    #    #         #  ", "?": " ### #   #    #   #   #         #  ",
    "-": " " * 15 + " ### " + " " * 15, "'": "  #    #   #   " + " " * 20,
    ":": " " * 10 + "  #  " + " " * 10 + "  #  " + " " * 5, "&": " ##  #  #  # #   #   # ###  #  ## #",
}


def text_layer(text):
    """The text as a 640x480 ARGB4444 layer, 0 where nothing is drawn."""
    text = text.upper()
    bad = sorted(set(c for c in text if c not in FONT))
    if bad:
        raise SystemExit("subtitle.py: no letter for %s; the font has %s" % (" ".join(map(repr, bad)), "".join(sorted(FONT))))
    cols = len(text) * (5 + GAP) - GAP
    ink = set()                                       # font pixels set, (column, row), row 0 the top
    for i, c in enumerate(text):
        g = FONT[c][:35].ljust(35)
        for r in range(7):
            for x in range(5):
                if g[r * 5 + x] == "#":
                    ink.add((i * (5 + GAP) + x, r))
    h = 7 * SCALE
    w = cols * SCALE + (h - 1) // SLANT
    if w + 2 * OUTLINE > RIGHT - LEFT:
        raise SystemExit("subtitle.py: %r is too long for the strip under the logo" % text)
    x0 = RIGHT - OUTLINE - w                          # right-aligned
    y0 = BASELINE - OUTLINE - h
    white = set()
    for (cx, r) in ink:
        for dy in range(SCALE):
            y = r * SCALE + dy
            shift = (h - 1 - y) // SLANT              # the slant: the top leans right
            for dx in range(SCALE):
                white.add((x0 + cx * SCALE + dx + shift, y0 + y))
    layer = [[0] * 640 for _ in range(480)]
    for (x, y) in white:
        for oy in range(-OUTLINE, OUTLINE + 1):
            for ox in range(-OUTLINE, OUTLINE + 1):
                layer[y + oy][x + ox] = BLACK
    for (x, y) in white:
        layer[y][x] = WHITE
    return layer


def twiddled(n):
    """(x, y) of an n x n grid in storage order (y in the low bit)."""
    out = []
    for i in range(n * n):
        x = y = 0
        for b in range(16):
            y |= ((i >> (2 * b)) & 1) << b
            x |= ((i >> (2 * b + 1)) & 1) << b
        out.append((x, y))
    return out


def block_of(img, x, y):
    """A 2x2 block in codebook order: (2y,2x), (2y+1,2x), (2y,2x+1), (2y+1,2x+1)."""
    return (img[2 * y][2 * x], img[2 * y + 1][2 * x], img[2 * y][2 * x + 1], img[2 * y + 1][2 * x + 1])


def channels(v):
    return ((v >> 12) & 15, (v >> 8) & 15, (v >> 4) & 15, v & 15)


def distance(a, b):
    d = 0
    for p, q in zip(a, b):
        ca, cb = channels(p), channels(q)
        wa = (ca[0] + cb[0]) / 30.0 + 0.05            # colour counts by its alpha
        d += (ca[0] - cb[0]) ** 2 + wa * sum((s - t) ** 2 for s, t in zip(ca[1:], cb[1:]))
    return d


def decode(data, off, n):
    """Tile pixels as stored (upside down), rows of ARGB4444."""
    book = [struct.unpack_from("<4H", data, off + 8 * e) for e in range(256)]
    idx = data[off + 2048:off + 2048 + (n // 2) ** 2]
    img = [[0] * n for _ in range(n)]
    for k, (x, y) in enumerate(twiddled(n // 2)):
        e = book[idx[k]]
        img[2 * y][2 * x], img[2 * y + 1][2 * x], img[2 * y][2 * x + 1], img[2 * y + 1][2 * x + 1] = e
    return book, list(idx), img


def paint_tile(data, off, n, sub, tex):
    """The text (sub: n x n, screen rows, 0 = none) on one tile; returns the tile's new bytes, or None if untouched."""
    book, idx, img = decode(data, off, n)
    stored = [row[:] for row in img]
    touched = False
    for sy in range(n):
        y = n - 1 - sy                               # stored upside down
        for x in range(n):
            if sub[sy][x]:
                if channels(img[y][x])[0]:
                    raise SystemExit("subtitle.py: the text would cover the logo on texture %d" % tex)
                stored[y][x] = sub[sy][x]
                touched = True
    if not touched:
        return None
    order = twiddled(n // 2)
    used = set(idx)
    entry = {tuple(book[e]): e for e in sorted(used)}
    new = {}                                          # new block -> how many times
    for (x, y) in order:
        b = block_of(stored, x, y)
        if b not in entry:
            new[b] = new.get(b, 0) + 1
    free = [e for e in range(256) if e not in used]
    for b in sorted(new, key=lambda b: (-new[b], b)):
        if free:
            e = free.pop(0)
            book[e] = b
        else:                                         # no entry left: the nearest one already there
            e = min(entry.values(), key=lambda e: (distance(book[e], b), e))
        entry[b] = e
    out = bytearray()
    for e in range(256):
        out += struct.pack("<4H", *book[e])
    out += bytes(entry[block_of(stored, x, y)] for (x, y) in order)
    return out


def png(path, rows):
    """An RGBA PNG of ARGB4444 rows."""
    raw = bytearray()
    for row in rows:
        raw.append(0)
        for v in row:
            a, r, g, b = channels(v)
            raw += bytes((r * 17, g * 17, b * 17, a * 17))
    def chunk(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)
    h, w = len(rows), len(rows[0])
    with open(path, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0)) +
                chunk(b"IDAT", zlib.compress(bytes(raw), 9)) + chunk(b"IEND", b""))


def main():
    if len(sys.argv) < 5:
        raise SystemExit(__doc__)
    text, src, exe, dst = sys.argv[1:5]
    prev = sys.argv[5] if len(sys.argv) > 5 else None
    d = bytearray(open(src, "rb").read())
    x = open(exe, "rb").read()
    layer = text_layer(text)
    view = [[0x0000] * 512 for _ in range(64)]       # the tiles' strip x 0-511, y 272-335, for the preview
    for tex, cx, cy in TILES:
        size, fmt, addr, _ = struct.unpack_from("<4I", x, TABLE - EXE + 16 * tex)
        n = size & 0xFFFF
        if fmt != 0x302 or size >> 16 != n:
            raise SystemExit("subtitle.py: texture %d is not a square VQ ARGB4444 (%08X %08X)" % (tex, size, fmt))
        off = addr - BASE
        X, Y = cx - n // 2, cy - n // 2
        sub = [layer[Y + r][X:X + n] for r in range(n)]
        enc = paint_tile(d, off, n, sub, tex)
        if enc is not None:
            d[off:off + len(enc)] = enc
            print("subtitle: texture %d redrawn" % tex)
        _, _, img = decode(d, off, n)
        for r in range(n):
            sy = Y + r - 272
            if 0 <= sy < 64:
                for c in range(n):
                    v = img[n - 1 - r][c]
                    if channels(v)[0] and 0 <= X + c < 512:
                        view[sy][X + c] = v
    open(dst, "wb").write(d)
    if prev:
        png(prev, [[v if channels(v)[0] else 0xF248 for v in row] for row in view])


if __name__ == "__main__":
    main()
