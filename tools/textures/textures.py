#!/usr/bin/env python3
"""A picture as the game's texture: twiddled, VQ-compressed ARGB4444, and its texture table entry.

    textures.py <picture.png> <size> <out> [--mip] [--alpha] [--at=<address>] [--look=<out.png>]

<size>: 8 to 1024, a power of two; the texture is square. --mip adds its smaller copies (far away or at a shallow angle a picture without
them breaks into stray texels). --alpha keeps the picture's own alpha; without it the texture is opaque. --at: the address the data will be
at, for the table entry. --look writes what the texture shows, to check by eye beside the picture.

The data: a codebook of 256 entries of 2 x 2 texels (top-left, bottom-left, top-right, bottom-right, 2 bytes each), then one byte a 2 x 2
block in twiddled order (x's and y's bits interleaved): 2 KB + size * size / 4. With --mip the copies lie between the two, the smallest
first. The table entry: {height << 16 | width, type << 8 | pixel format, the data's address, 0}; the type is 3, with copies 4, and the pixel
format 2, ARGB4444.

The blocks stay at 8 bits a channel while the codebook is found, and only the finished entries are cut to 4 bits: cut first, a grey's
channels fall on different steps and plaster or asphalt gets coloured blotches. Every sum is of whole numbers, so any machine, or a browser,
gives the same bytes.

Used from another tool:
    picture = read_png(path)                    (width, height, rows of (r, g, b, a))
    data = texture(picture, 128, mip=True)      solid((r, g, b), 8) for one flat colour
    words = entry(128, address, mip=True)"""
import os
import struct
import sys
import zlib
from operator import mul, sub

ARGB4444, VQ, VQ_MIP = 2, 3, 4
UNIT = 16                                               # a channel is 0 to 255 * UNIT while the codebook is found
STEP = 17 * UNIT                                        # one of the 4-bit levels: the hardware repeats the nibble, so level n shows as n * 17
ROUNDS = 14
TEXELS = ((0, 0), (0, 1), (1, 0), (1, 1))               # a block's texels (x, y) in the codebook's order


def read_png(path, most=255):
    """(width, height, rows of (r, g, b, a)), each 0 to `most`."""
    d = open(path, 'rb').read()
    if d[:8] != b'\x89PNG\r\n\x1a\n':
        raise SystemExit('[ERROR] %s is not a PNG' % path)
    at, idat, palette, clear = 8, b'', [], b''
    while at < len(d):
        n, kind = struct.unpack_from('>I4s', d, at)
        body = d[at + 8:at + 8 + n]
        at += 12 + n
        if kind == b'IHDR':
            w, h, depth, colour, _, _, interlaced = struct.unpack('>2I5B', body)
        elif kind == b'PLTE':
            palette = [tuple(body[i:i + 3]) for i in range(0, len(body), 3)]
        elif kind == b'tRNS':
            clear = body
        elif kind == b'IDAT':
            idat += body
    if interlaced:
        raise SystemExit('[ERROR] %s is interlaced: save it without' % path)
    parts = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}[colour]
    line, back = (w * parts * depth + 7) // 8, max(1, parts * depth // 8)
    raw, last, rows = zlib.decompress(idat), bytearray(line), []
    for y in range(h):
        kind = raw[y * (line + 1)]
        cur = bytearray(raw[y * (line + 1) + 1:(y + 1) * (line + 1)])
        for i in range(line) if kind else ():
            a, b = cur[i - back] if i >= back else 0, last[i]
            if kind == 1:
                p = a
            elif kind == 2:
                p = b
            elif kind == 3:
                p = (a + b) // 2
            else:
                c = last[i - back] if i >= back else 0
                pa, pb, pc = abs(b - c), abs(a - c), abs(a + b - 2 * c)
                p = a if pa <= pb and pa <= pc else b if pb <= pc else c
            cur[i] = (cur[i] + p) & 255
        last = cur
        if depth == 8:
            v = cur
        elif depth == 16:
            v = [cur[2 * i] << 8 | cur[2 * i + 1] for i in range(w * parts)]
        else:
            v = [cur[i * depth // 8] >> (8 - depth - i * depth % 8) & ((1 << depth) - 1) for i in range(w * parts)]
        if colour == 3:
            rows.append([tuple(t * most // 255 for t in palette[i] + (clear[i] if i < len(clear) else 255,)) for i in v[:w]])
            continue
        top = (1 << depth) - 1
        key = struct.unpack('>%dH' % parts, clear) if clear and colour in (0, 2) else None
        row = []
        for x in range(w):
            p = tuple(v[x * parts:(x + 1) * parts])
            e = tuple((t * most + top // 2) // top for t in p) if top != most else p
            a = e[-1] if colour in (4, 6) else 0 if p == key else most
            row.append((e[0], e[0], e[0], a) if colour in (0, 4) else e[:3] + (a,))
        rows.append(row)
    return w, h, rows


def write_png(path, rows):
    """rows of (r, g, b, a)."""
    raw = b''.join(b'\0' + bytes(c for p in row for c in p) for row in rows)
    part = lambda kind, body: struct.pack('>I', len(body)) + kind + body + struct.pack('>I', zlib.crc32(kind + body))
    open(path, 'wb').write(b'\x89PNG\r\n\x1a\n' + part(b'IHDR', struct.pack('>2I5B', len(rows[0]), len(rows), 8, 6, 0, 0, 0))
                           + part(b'IDAT', zlib.compress(raw, 9)) + part(b'IEND', b''))


def _cover(n, size):
    """For each of size pixels, the source's it covers of n and how much of each (in 1 / size of a source pixel)."""
    out = []
    for k in range(size):
        a, b = k * n, (k + 1) * n
        out.append([(i, min(b, (i + 1) * size) - max(a, i * size)) for i in range(a // size, (b + size - 1) // size)])
    return out


def resized(picture, size):
    """The picture at size x size: each pixel the average of what it covers, a colour weighted by its alpha, so an edge does not darken.
    What is see-through has the average colour of the rest."""
    w, h, rows = picture
    xs, ys = _cover(w, size), _cover(h, size)
    sums = []
    for cover in ys:
        line = [[0, 0, 0, 0] for _ in range(w)]
        for y, part in cover:
            for s, (r, g, b, a) in zip(line, rows[y]):
                k = a * part
                s[0] += r * k
                s[1] += g * k
                s[2] += b * k
                s[3] += k
        out = []
        for cover_x in xs:
            t = [0, 0, 0, 0]
            for x, part in cover_x:
                s = line[x]
                for c in range(4):
                    t[c] += s[c] * part
            out.append(t)
        sums.append(out)
    total = [sum(t[c] for row in sums for t in row) for c in range(4)]
    mean = tuple((2 * total[c] + total[3]) // (2 * total[3]) for c in range(3)) if total[3] else (0, 0, 0)
    area = w * h
    return [[(tuple((2 * t[c] + t[3]) // (2 * t[3]) for c in range(3)) if t[3] else mean) + ((2 * t[3] + area) // (2 * area),) for t in row]
            for row in sums]


def twiddle(x, y):
    i = k = 0
    while x >> k or y >> k:
        i |= ((x >> k) & 1) << (2 * k + 1) | ((y >> k) & 1) << (2 * k)
        k += 1
    return i


def _vector(texels, alpha):
    """A block as one list of numbers: green counted twice, as the eye does, and alpha twice."""
    out = []
    for r, g, b, a in texels:
        out += (r * UNIT, g * UNIT, g * UNIT, b * UNIT, a * UNIT, a * UNIT) if alpha else (r * UNIT, g * UNIT, g * UNIT, b * UNIT)
    return tuple(out)


def _blocks(rows, alpha):
    """The picture's 2 x 2 blocks, row by row."""
    return [_vector([rows[y + dy][x + dx] for dx, dy in TEXELS], alpha) for y in range(0, len(rows), 2) for x in range(0, len(rows), 2)]


def _far(p, q):
    d = tuple(map(sub, p, q))
    return sum(map(mul, d, d))


class _Book:
    """Finds a block's nearest entry. The entries are gone through outward from the one whose numbers add up nearest to the block's: two
    blocks are at least (difference of the sums) squared / (how many numbers) apart, so the search stops early and misses none."""

    def __init__(self, entries):
        self.by_sum = sorted((sum(e), k, e) for k, e in enumerate(entries))
        self.sums = [s for s, _, _ in self.by_sum]
        self.known = {}

    def nearest(self, p):
        if p in self.known:
            return self.known[p]
        s, n, sums, by_sum = sum(p), len(p), self.sums, self.by_sum
        lo, hi = 0, len(sums)
        while lo < hi:
            m = (lo + hi) // 2
            lo, hi = (m + 1, hi) if sums[m] < s else (lo, m)
        down, up, best, at = lo - 1, lo, None, 0
        while down >= 0 or up < len(sums):
            a = s - sums[down] if down >= 0 else None
            b = sums[up] - s if up < len(sums) else None
            if b is None or (a is not None and a <= b):
                gap, (_, k, e) = a, by_sum[down]
                down -= 1
            else:
                gap, (_, k, e) = b, by_sum[up]
                up += 1
            if best is not None and gap * gap > best * n:
                break
            d = _far(p, e)
            if best is None or d < best or (d == best and k < at):
                best, at = d, k
        self.known[p] = at, best
        return at, best


def _codebook(blocks):
    """256 entries at full precision: the first centre is the average, each next one the block farthest from those chosen, then ROUNDS of
    moving each centre to the average of its blocks; a centre left without blocks is given the block worst served."""
    count = {}
    for b in blocks:
        count[b] = count.get(b, 0) + 1
    points = sorted(count)
    if len(points) <= 256:
        return points
    width, total = len(points[0]), len(blocks)
    centres = [tuple((2 * sum(p[c] * count[p] for p in points) + total) // (2 * total) for c in range(width))]
    far = [_far(p, centres[0]) for p in points]
    while len(centres) < 256:
        new = points[far.index(max(far))]
        centres.append(new)
        far = [f if f == 0 else min(f, _far(p, new)) for f, p in zip(far, points)]
    for _ in range(ROUNDS):
        book = _Book(centres)
        sums, held, worst = [[0] * width for _ in centres], [0] * 256, []
        for p in points:
            k, d = book.nearest(p)
            n = count[p]
            held[k] += n
            s = sums[k]
            for c in range(width):
                s[c] += p[c] * n
            worst.append((-d, p))
        empty = held.count(0)
        spare = iter(sorted(worst)[:empty] if empty else ())
        centres = [tuple((2 * t + held[k]) // (2 * held[k]) for t in sums[k]) if held[k] else next(spare)[1] for k in range(256)]
    return centres


def _cut(entry, alpha, flat):
    """An entry's texels at 4 bits, as (r, g, b, a) levels. What a channel loses to the cut is carried to the next texel, so the block's
    average keeps within a quarter of a level of the picture's, and a near-grey is not tinted. A flat colour is not carried: it would
    come out as a checker."""
    parts = len(entry) // 4
    out, lost = [], [0, 0, 0]
    for t in range(4):
        e = entry[t * parts:(t + 1) * parts]
        level = []
        for c, v in enumerate((e[0], e[1], e[3])):
            v += 0 if flat else lost[c]
            n = min(15, max(0, (v + STEP // 2) // STEP))
            lost[c] = v - n * STEP
            level.append(n)
        out.append(tuple(level) + ((e[4] + STEP // 2) // STEP if alpha else 15,))
    return out


def _indices(rows, book, alpha):
    half = len(rows) // 2
    out = bytearray(half * half)
    for n, b in enumerate(_blocks(rows, alpha)):
        out[twiddle(n % half, n // half)] = book.nearest(b)[0]
    return bytes(out)


def texture(picture, size, mip=False, alpha=False):
    """The texture's data."""
    if size not in (8, 16, 32, 64, 128, 256, 512, 1024):
        raise SystemExit('[ERROR] a texture of %s: the size is a power of two, 8 to 1024' % size)
    rows = resized(picture, size)
    if not alpha:
        rows = [[p[:3] + (255,) for p in row] for row in rows]
    flat = len({p for row in rows for p in row}) == 1
    levels = [_cut(e, alpha, flat) for e in _codebook(_blocks(rows, alpha))]
    code = b''.join(struct.pack('<H', a << 12 | r << 8 | g << 4 | b) for e in levels for r, g, b, a in e).ljust(2048, b'\0')
    book = _Book([_vector([tuple(17 * c for c in t) for t in e], alpha) for e in levels])
    small = b''
    level, n = rows, size
    while mip and n > 1:
        n //= 2
        level = resized((2 * n, 2 * n, level), n)
        small = (_indices(level, book, alpha) if n > 1 else bytes([book.nearest(_vector([level[0][0]] * 4, alpha))[0]])) + small
    return code + small + _indices(rows, book, alpha)


def solid(colour, size=8):
    """One flat colour's texture."""
    return texture((1, 1, [[tuple(colour[:3]) + (255,)]]), size)


def entry(size, address, mip=False):
    """The texture table's 16 bytes."""
    return struct.pack('<4I', size << 16 | size, (VQ_MIP if mip else VQ) << 8 | ARGB4444, address, 0)


def shown(data, size):
    """What the texture's full size shows: rows of (r, g, b, a)."""
    half = size // 2
    top = data[len(data) - half * half:]
    rows = [[None] * size for _ in range(size)]
    for y in range(half):
        for x in range(half):
            for t, (dx, dy) in enumerate(TEXELS):
                v, = struct.unpack_from('<H', data, 8 * top[twiddle(x, y)] + 2 * t)
                rows[2 * y + dy][2 * x + dx] = tuple(17 * (v >> s & 15) for s in (8, 4, 0, 12))
    return rows


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    opts = dict((a[2:].split('=', 1) + [''])[:2] for a in sys.argv[1:] if a.startswith('--'))
    if len(args) != 3 or set(opts) - {'mip', 'alpha', 'at', 'look'}:
        sys.exit(__doc__)
    size, mip = int(args[1]), 'mip' in opts
    data = texture(read_png(args[0]), size, mip, 'alpha' in opts)
    open(args[2], 'wb').write(data)
    if opts.get('look'):
        write_png(opts['look'], shown(data, size))
    print('%s: %d bytes; its table entry: { %s }' % (os.path.basename(args[2]), len(data), ', '.join(
        '0x%08X' % w for w in struct.unpack('<4I', entry(size, int(opts.get('at') or '0', 0), mip)))))


if __name__ == '__main__':
    main()
