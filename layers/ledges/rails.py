#!/usr/bin/env python3
"""A city's walls and fences as rails to grind (ledges layer): which of the collision file's walls have a fence drawn on them, or end
low, and how high they stand.

    rails.py <decomp> <Crazy Taxi .gdi> <out> [arcade|original]

<out> goes on the disc under its city's name in RAIL_FILES (src/mod_ledges.h): XRAILS1.BIN the Arcade city's, XRAILS2.BIN the Original's.

A wall of the collision file (COLDC1.BIN, the Original city's COLDC2.BIN: CheckColliWallSegment's eight floats, src/collide.c) says nothing
of what it is: a fence, a house front and the edge of a block are the same record, and nearly all stand as high as the sky. The drawn city
(BINC1.AFS, BINC2.AFS: pieces in the game's flat model format, docs/engine.md, in the collision file's own coordinates) has the fences as
see-through records with a few textures (FENCES, and a city's own in CITIES). A wall is a rail when edges of such records run along it,
within REACH of its line, over at least half its length; the rail's top is a line through the fence's highest points, and its place is the
fence's own distance from the wall (some fences are drawn a few units behind theirs).

A wall with no fence is a rail too when what is drawn along it ends low: a kerb wall, a ledge, a guard rail, a handrail. Its top is the
highest thing drawn within REACH of its line, whatever the texture; a house front goes on above HIGH, so it is none. A city's grass and
bushes (the last list in CITIES) are not counted: a bank or a hedge is no rail. A few places higher than HIGH (a lamp, a tree, a beam
overhead) are left out of the line; more than a quarter of the wall's places that high is a building.

A wall down a slope (beside stairs, a ramp) is one wall from the lowest step to the top of the highest: a rail none of the above makes is
tried again with its heights taken from the ground along the wall (the collision file's surfaces) in the bottom's place.

A railing that stands free of any wall (a city's BARS textures in CITIES) is a rail of its own: its top edge, where both ends are a rail's
height over ground, there is ground along one side of it at least (its front, where he rides), and no wall's rail already runs there. The
file carries it as a wall the collision file never had: a wall record (CheckColliWall's 8 floats: the line, the end point, the top, the
bottom, the length) and its rail entry after it.

The file: "RAIL", the count, the lowest wall address, the count of free rails; then 8 bytes a rail, by wall address: (address - lowest) / 4
as a halfword, the top at the wall's end point and at its other end (heights over the wall's bottom, * 16), the fence's distance from the
wall's line along the wall's normal (* 256, negative: behind it). Then 40 bytes a free rail: its wall record, and the same four halfwords
(the first 0)."""
import collections
import math
import os
import struct
import sys

LOAD = 0x0CB40000                                       # where the game reads the collision file
EXE = 0x0C010000
# A city: its collision file, its drawn pieces, the wall grid's header in the executable (x0, z0, x1, z1, columns, rows, cells, cell
# size), the grid's cell pointers in the collision file (both as the game sets them for that city), the fence textures only that city has
# (the Original's 283: a wooden fence, 314: a metal railing; other pictures in the Arcade one), its grass and bushes, and its free
# railings' textures (BARS).
CITIES = {'arcade': ('COLDC1.BIN', 'BINC1.AFS', 0x0C08F6E8, 0x0CDF6150, (), (32, 46, 47, 48, 49, 50, 51, 52), ()),
          'original': ('COLDC2.BIN', 'BINC2.AFS', 0x0C08F9D0, 0x0CE36B90, (283, 314), (51, 52, 53, 54, 55), (280,))}
FENCES = (90, 91, 92, 93)                               # the fence textures both cities have (the drawn records' texture numbers)
FREE_LONG, FREE_SAME, FREE_SIDE = 12.0, 3.0, 5.5       # a free rail: at least this long; an edge this near a higher one is the same
                                                        # railing's; ground this far to the side of it (where the game has him)
REACH = 6.0                                             # a fence this near its wall's line is that wall's
LOW, HIGH = 3.0, 40.0                                   # a rail's top above the wall's bottom: lower is a kerb, higher is not a fence


def main():
    if len(sys.argv) < 4:
        sys.exit(__doc__)
    decomp, gdi, out = sys.argv[1:4]
    COL, CITY, WALL_GRID, WALL_CELLS, own, green, bars = CITIES[sys.argv[4] if len(sys.argv) > 4 else 'arcade']
    sys.path.insert(0, os.path.join(decomp, 'tools', '1-2-baseline'))
    import gdi_read
    disc = gdi_read.Disc(gdi)

    def read(name):
        lba, size = [(l, z) for l, z, p in disc.files() if p.upper() == '/' + name][0]
        return disc.read(lba, size)

    col, exe, city = read(COL), read('1ST_READ.BIN'), read(CITY)
    w = struct.unpack_from('<4i3if', exe, WALL_GRID - EXE)
    walls = {}
    for c in range(w[4] * w[5]):
        p, = struct.unpack_from('<I', col, WALL_CELLS - LOAD + 4 * c)
        if not p:
            continue
        count, = struct.unpack_from('<H', col, p - LOAD)
        for i in range(count):
            q, = struct.unpack_from('<I', col, p - LOAD + 4 + 4 * i)
            walls[q] = struct.unpack_from('<8f', col, q - LOAD)

    # The ground: the file starts with its surfaces (0x4C bytes each: the plane, a radius, four corners, the kind, the shape).
    surfaces = collections.defaultdict(list)
    o = 0
    while o + 0x4C <= len(col):
        pa, pb, pc, pd = struct.unpack_from('<4f', col, o)
        kind, = struct.unpack_from('<i', col, o + 0x44)
        if not (0.98 < pa * pa + pb * pb + pc * pc < 1.02 and 0 <= kind < 64):
            break
        corners = [struct.unpack_from('<3f', col, o + 0x14 + 12 * k) for k in range(4)]
        if abs(pb) > 0.3 and kind != 13:
            for i in range(int(min(c[0] for c in corners) // 40), int(max(c[0] for c in corners) // 40) + 1):
                for j in range(int(min(c[2] for c in corners) // 40), int(max(c[2] for c in corners) // 40) + 1):
                    surfaces[(i, j)].append((pa, pb, pc, pd, corners))
        o += 0x4C

    def ground(x, y, z):                                # the highest ground at (x, z) not above y, or None
        best = None
        for pa, pb, pc, pd, corners in surfaces.get((int(x // 40), int(z // 40)), ()):
            sign = 0
            for k in range(4):
                c0, c1 = corners[k], corners[(k + 1) % 4]
                cross = (c1[0] - c0[0]) * (z - c0[2]) - (c1[2] - c0[2]) * (x - c0[0])
                if abs(cross) < 1e-6:
                    continue
                if sign == 0:
                    sign = 1 if cross > 0 else -1
                elif (cross > 0) != (sign > 0):
                    break
            else:
                h = -(pa * x + pc * z + pd) / pb
                if h <= y + 1.0 and (best is None or h > best):
                    best = h
        return best

    # The fences' edges: every two vertices next to each other in a strip (or one apart: a strip's rails run along both).
    cell = 40.0
    grid = collections.defaultdict(list)
    loose = []                                          # the BARS textures' long edges
    n, = struct.unpack_from('<I', city, 4)
    for i in range(n):
        o, z = struct.unpack_from('<2I', city, 8 + 8 * i)
        m = city[o:o + z]
        p = 24
        while p + 0x50 <= len(m) and struct.unpack_from('<I', m, p)[0]:
            texture, = struct.unpack_from('<i', m, p + 0x20)
            length, = struct.unpack_from('<I', m, p + 0x4C)
            q, e = p + 0x50, p + 0x50 + length
            while q < e:
                gflag, count = struct.unpack_from('<2I', m, q)
                q += 8
                if not gflag:
                    break
                vs = []
                every = []                              # with the referred ones in their places (the bars' only)
                for _ in range(count * 3 if gflag & 8 and not gflag & 0x10 else count):
                    if struct.unpack_from('<I', m, q)[0] & 1:       # a whole vertex; else a reference to one
                        vs.append(struct.unpack_from('<3f', m, q))
                        every.append(vs[-1])
                        q += 32
                    else:
                        at = q + 8 + struct.unpack_from('<i', m, q + 4)[0]
                        every.append(struct.unpack_from('<3f', m, at) if 0 <= at <= len(m) - 12 else (1e9, 1e9, 1e9))
                        q += 8
                if texture in bars:
                    for k in range(len(every)):
                        for step in (1, 2):
                            if k + step < len(every):
                                a, b = every[k], every[k + step]
                                run = math.hypot(b[0] - a[0], b[2] - a[2])
                                if run >= FREE_LONG and abs(b[1] - a[1]) < run * 0.6 and all(abs(t) < 1e6 for t in a + b):
                                    loose.append((a, b, run))
                if texture not in green:
                    fence = texture in FENCES or texture in own
                    for k in range(len(vs)):
                        for step in (1, 2):
                            if k + step < len(vs):
                                a, b = vs[k], vs[k + step]
                                run = math.hypot(b[0] - a[0], b[2] - a[2])
                                if run < 0.5:
                                    continue
                                for s in range(int(run // cell) + 2):
                                    f = min(1.0, s * cell / run)
                                    grid[(int((a[0] + (b[0] - a[0]) * f) // cell), int((a[2] + (b[2] - a[2]) * f) // cell))].append((a, b, fence))
            p = e

    rails = []
    kinds = collections.Counter()
    for address, (a, b, ex, ez, d, top, bottom, length) in sorted(walls.items()):
        ux, uz = -b, a                                  # the wall runs from its end point along this
        bins = max(1, int(length // 4))
        near = []                                       # the edges within REACH of the wall's line, along it
        seen = set()
        for k in range(int(length // cell) + 2):
            t = min(k * cell, length)
            cx, cz = int((ex + ux * t) // cell), int((ez + uz * t) // cell)
            for i in (-1, 0, 1):
                for j in (-1, 0, 1):
                    if (cx + i, cz + j) in seen:
                        continue
                    seen.add((cx + i, cz + j))
                    for p, q, fence in grid.get((cx + i, cz + j), ()):
                        dp, dq = (p[0] - ex) * a + (p[2] - ez) * b, (q[0] - ex) * a + (q[2] - ez) * b
                        if abs(dp) > REACH or abs(dq) > REACH:
                            continue
                        t0, t1 = sorted(((p[0] - ex) * ux + (p[2] - ez) * uz, (q[0] - ex) * ux + (q[2] - ez) * uz))
                        if t1 < 0 or t0 > length:
                            continue
                        near.append((p, q, dp, dq, t0, t1, fence))
        slope = None                                    # a wall down a slope (stairs, a ramp): its foot is the ground along it,
        if top - bottom > HIGH:                         # not its lowest point, which the rail at its upper end is far above
            g0, g1 = [ground(ex + ux * t + a * 2.0, top, ez + uz * t + b * 2.0) for t in (1.0, length - 1.0)]
            if g0 is not None and g1 is not None and abs(g1 - g0) > 4.0 and abs(g1 - g0) < length * 1.2:
                slope = (g0, (g1 - g0) / length)
        # a fence on it first; else whatever is drawn along it, when that ends low; then both again from the sloping foot
        for kind, foot in (('fence', None), ('low', None)) + ((('fence', slope), ('low', slope)) if slope else ()):
            hit = [0] * bins
            tops = {}
            away = {}
            for p, q, dp, dq, t0, t1, fence in near:
                if kind == 'fence' and not (fence and max(p[1], q[1]) < bottom + HIGH + length):
                    continue
                if not bottom + LOW < max(p[1], q[1]):
                    continue
                if foot and kind == 'low' and not min(p[1] - foot[0] - foot[1] * ((p[0] - ex) * ux + (p[2] - ez) * uz),
                                                      q[1] - foot[0] - foot[1] * ((q[0] - ex) * ux + (q[2] - ez) * uz)) > LOW:
                    continue                            # (the steps themselves)
                for n_ in range(max(0, int(t0 // 4)), min(bins - 1, int(t1 // 4)) + 1):
                    hit[n_] = 1
                for v, dist in ((p, dp), (q, dq)):
                    t = (v[0] - ex) * ux + (v[2] - ez) * uz
                    if -1.0 <= t <= length + 1.0:
                        key = round(t)
                        if v[1] > tops.get(key, -1e9):  # the highest point at each place along the wall
                            tops[key] = v[1]
                            away[key] = dist
            if kind == 'low':                           # a few places over HIGH are not the wall's; many are a building
                over = [t for t in tops if tops[t] >= (foot[0] + foot[1] * t if foot else bottom) + HIGH]
                if len(over) * 4 > len(tops):
                    continue
                for t in over:
                    del tops[t]
            if sum(hit) * 2 < bins or not tops:
                continue
            ts = sorted(tops)
            if len(ts) > 1 and ts[-1] - ts[0] > 1:      # the line through the tops
                mt = sum(ts) / len(ts)
                my = sum(tops[t] for t in ts) / len(ts)
                slope = sum((t - mt) * (tops[t] - my) for t in ts) / sum((t - mt) ** 2 for t in ts)
                y0, y1 = my - slope * mt, my + slope * (length - mt)
            else:
                y0 = y1 = max(tops.values())
            f0, f1 = (foot[0], foot[0] + foot[1] * length) if foot else (bottom, bottom)
            if not (f0 + LOW < y0 < f0 + HIGH + 0.5 and f1 + LOW < y1 < f1 + HIGH + 0.5):   # (a fence of HIGH itself is one)
                continue
            if foot:
                kinds['down a slope'] += 1
            rails.append((address, y0 - bottom, y1 - bottom, sum(away[t] for t in ts) / len(ts)))
            kinds[kind] += 1
            break

    # The free rails: the highest first, so a railing's lower bars and its panels' diagonals fall to the top edge over them.
    taken = dict((r[0], r) for r in rails)
    free = []
    for p, q, run in sorted(loose, key=lambda e: -(e[0][1] + e[1][1])):
        ux, uz = (q[0] - p[0]) / run, (q[2] - p[2]) / run
        a, b = uz, -ux                                  # a wall runs from its end point along (-b, a)

        def off(v, s):                                  # how far a point is from the segment s, seen from above
            sx, sz, sl = s[1][0] - s[0][0], s[1][2] - s[0][2], s[2]
            t = min(max(((v[0] - s[0][0]) * sx + (v[2] - s[0][2]) * sz) / sl, 0.0), sl)
            return math.hypot(v[0] - s[0][0] - sx / sl * t, v[2] - s[0][2] - sz / sl * t)
        if any(off(p, s) < FREE_SAME and off(q, s) < FREE_SAME for s in free):
            continue
        mx, mz = (p[0] + q[0]) / 2, (p[2] + q[2]) / 2
        served = False                                  # a wall's rail along it
        for wa, wb, wx, wz, wd, wtop, wbottom, wlength in (walls[ad] for ad in taken):
            if abs(wa * a + wb * b) > 0.9 and abs((mx - wx) * wa + (mz - wz) * wb) <= REACH and 0 <= (mx - wx) * -wb + (mz - wz) * wa <= wlength:
                served = True
                break
        if served:
            continue
        g = [ground(v[0], v[1], v[2]) for v in (p, q)]
        if None in g or not all(LOW < v[1] - h < HIGH + 0.5 for v, h in zip((p, q), g)):
            continue
        side = [s for s in (1, -1)                      # ground beside it, all along: the side he rides it on, the wall's front
                if None not in [ground(p[0] + ux * run * f + a * s * FREE_SIDE, max(p[1], q[1]), p[2] + uz * run * f + b * s * FREE_SIDE)
                                for f in (0.1, 0.5, 0.9)]]
        if not side:
            continue
        if side[0] < 0:                                 # the other way round: the front is that side
            p, q, a, b = q, p, -a, -b
        free.append((p, q, run, a, b, min(g)))

    base = min(r[0] for r in rails)
    data = struct.pack('<4I', 0x4C494152, len(rails), base, len(free))
    for address, y0, y1, off in rails:
        key = (address - base) // 4
        assert (address - base) % 4 == 0 and key < 0x10000, 'wall addresses do not fit a halfword'
        assert abs(y0 * 16) < 0x8000 and abs(y1 * 16) < 0x8000 and abs(off * 256) < 0x8000
        data += struct.pack('<H3h', key, int(round(y0 * 16)), int(round(y1 * 16)), int(round(off * 256)))
    for p, q, run, a, b, bottom in free:
        data += struct.pack('<8f', a, b, p[0], p[2], -(a * p[0] + b * p[2]), max(p[1], q[1]), bottom, run)
        data += struct.pack('<4h', 0, int(round((p[1] - bottom) * 16)), int(round((q[1] - bottom) * 16)), 0)
    open(out, 'wb').write(data)
    high = collections.Counter(min(int(((y0 + y1) / 2) // 4) * 4, 40) for ad, y0, y1, off in rails)
    print('%d on a fence, %d on a low top; %d of them down a slope' % (kinds['fence'], kinds['low'], kinds['down a slope']))
    for p, q, run, a, b, bottom in free:
        print('free rail: (%.0f %.1f %.0f) to (%.0f %.1f %.0f), %.0f long, %.1f over the ground' % (p + q + (run, (p[1] + q[1]) / 2 - bottom)))
    print('%d walls, %d rails, %d bytes; tops above the wall bottom (4-unit bins): %s' % (len(walls), len(rails), len(data), sorted(high.items())))


main()
