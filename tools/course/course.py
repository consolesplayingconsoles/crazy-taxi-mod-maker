#!/usr/bin/env python3
"""A course in place of a city: its model, its ground and its walls, written into the city's collision file at build time.

    course.py height <decomp> <Crazy Taxi .gdi> <heights.png> <ground.png>:<size> <out .BIN> <out header>
              --across=<metres> --high=<metres> [--step=<pixels>] [--repeat=<metres>] [--start=<x>,<y>] [--heading=<degrees>]
    course.py design <decomp> <Crazy Taxi .gdi> <model.obj> <ground.obj> <out .BIN> <out header>
              --texture=<material>=<picture.png>:<size>[:alpha] ... --start=<x>,<z> [--heading=<degrees>] [--walls=<walls.obj>]
              [--spots=<spots.txt>]
    both: [--original]      the Original city's file (COLDC2.BIN) in place of the Arcade one's (COLDC1.BIN)

height: the picture is the ground seen from above, black the lowest and white --high metres over it, --across metres wide; 16 bits a pixel
give a smooth slope. A square of the mesh is --step pixels (4). The ground picture repeats every --repeat metres (16). --start is a pixel
(the middle); walls hold the cab inside the edges.

design: OBJ files in the game's units, 10 a metre, y up, around the origin. The model is what is drawn; every triangle of the ground file is
driven on; every upright face of the walls file holds the cab, on the side its normal points to. A spot is "x z" a line: a place where
a customer may wait. The origin goes to the middle of the city's grid.

The file is read at 0CB40000 and holds absolute pointers (docs/engine.md, "The ground and the swept move"). The grids' cell arrays stay at
their places and the file keeps its length, so it is written over the old one; in its free part go, in turn, the ground, the model and the
walls. The header says where the model is (COURSE_MODEL), the start (COURSE_START_*: the course-setup layer's values) and the area
(COURSE_X0 ...). course_draw.h loads the textures and draws the model. The model block, little-endian:

    +0 "CRSE", +4 the texture count, +8 the tile list's offset, +12 the texture table's offset, +16 the first texture's number, +20 the tile
    count, +24 the first see-through tile, +28 the spots' offset, +32 how many (x, y, z each)
    the tile list: 16 bytes a tile: its model's offset, its centre's x and z, its record count

Used from another tool: write() takes the model as lists of triangles, so a mod that makes its course in code needs no OBJ."""
import math
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, '..', t) for t in ('textures', 'mesh')]
import mesh                                             # noqa: E402  read_obj()
import textures                                         # noqa: E402

LOAD, EXE = 0x0CB40000, 0x0C010000
# A city: its collision file, the headers of its ground and wall grids in the executable, their cell arrays in the collision file.
CITIES = {'arcade': ('COLDC1.BIN', 0x0C08F6C8, 0x0C08F6E8, 0x0CD5A3D8, 0x0CDF6150),
          'original': ('COLDC2.BIN', 0x0C08F9B0, 0x0C08F9D0, 0x0CDC1EC8, 0x0CE36B90)}
UNITS = 10.0                                            # a metre
TILE = 1024.0                                           # a tile's side: a tile is a model of its own, so the far ones are not drawn
PAGE = 0x1000
FIRST = 1975                                            # the first texture's number in the file; the loader moves them to a free run
FAR = 1.0e6                                             # a wall this high has no top
# A record's settings: PCW, ISP, TSP, TCW, specular, then ambient, colour (a, r, g, b) and the specular colour.
GROUND = (0x800000AC, 0x83000000, 0x2008245B, 0x4C000000, -1, (1.0, 1.0, 1.0, 1.0, 1.0, 0.0, 0.0, 0.0, 0.0))     # opaque, as the city's
CLEAR = (0x820000AC, 0x83000000, 0x9401A440, 0x4C000000, -1, (1.0, 1.0, 1.0, 1.0, 1.0, 0.0, 0.0, 0.0, 0.0))      # translucent, as the city's billboards
PERSON = (0x8000002C, 0x83000000, 0x2009A452, 0x88000000, 0, (0.75, 1.0, 1.0, 1.0, 1.0, 0.0, 1.0, 1.0, 1.0))     # lit as a person's parts


# ---- The model

def odd(x):
    """A float's bits with the lowest set."""
    return struct.unpack('<I', struct.pack('<f', x))[0] | 1


def vertex(x, y, z, nx, ny, nz, u, v):
    """32 bytes. Bit 0 is set on the first word and the last, as in the game's own: the clipping tells a vertex from a 2-word
    reference by them."""
    return struct.pack('<I6fI', odd(x), y, z, nx, ny, nz, u, odd(v))


def strips(tris):
    """Triangle strips: each grows by a triangle that shares its last two vertices. Nothing is culled, so the winding does not matter."""
    edge = {}
    for n, t in enumerate(tris):
        for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
            edge.setdefault((min(a, b), max(a, b)), []).append(n)
    done, out = [False] * len(tris), []
    for n, t in enumerate(tris):
        if done[n]:
            continue
        best = None
        for r in range(3):
            strip, seen = [t[r], t[(r + 1) % 3], t[(r + 2) % 3]], {n}
            while True:
                a, b = strip[-2], strip[-1]
                new = next((m for m in edge[(min(a, b), max(a, b))] if m not in seen and not done[m]), None)
                if new is None:
                    break
                seen.add(new)
                strip.append(([v for v in tris[new] if v != a and v != b] or [a])[0])
            if best is None or len(strip) > len(best[0]):
                best = strip, seen
        for m in best[1]:
            done[m] = True
        out.append(best[0])
    return out


def sphere(points):
    lo, hi = [min(p[k] for p in points) for k in range(3)], [max(p[k] for p in points) for k in range(3)]
    c = [(lo[k] + hi[k]) / 2 for k in range(3)]
    far = max((p[0] - c[0]) * (p[0] - c[0]) + (p[1] - c[1]) * (p[1] - c[1]) + (p[2] - c[2]) * (p[2] - c[2]) for p in points)
    return c + [math.sqrt(far) * 1.02]


def model(records, look=GROUND):
    """(a model in the game's flat format, its sphere). records: [(texture number, triangles)], a triangle three vertices
    (x, y, z, nx, ny, nz, u, v)."""
    pcw, isp, tsp, tcw, specular, light = look
    body, every = b'', []
    for number, tris in records:
        flat = [t for t in tris if len(set(t)) == 3]
        if not flat:
            continue
        points = [v[:3] for t in flat for v in t]
        data = b''.join(struct.pack('<2I', 0x50, len(s)) + b''.join(vertex(*v) for v in s) for s in strips(flat))     # 0x50: no culling
        body += struct.pack('<4I4f2i', pcw, isp, tsp, tcw, *sphere(points), number, specular) + struct.pack('<9fI', *light, len(data)) + data
        every += points
    s = sphere(every)
    return struct.pack('<2I4f', 1, 1, *s) + body + bytes(4), s


def block(faces, pictures, base, spots=()):
    """The model block, to be read at `base`. faces: {texture: triangles}; pictures: {texture: (data, size, mip, clear)}."""
    names = sorted(faces)
    number = {n: FIRST + i for i, n in enumerate(names)}
    tiles = {}
    for n in names:
        for t in faces[n]:
            at = tuple(int(math.floor((t[0][k] + t[1][k] + t[2][k]) / 3 / TILE)) for k in (0, 2))
            tiles.setdefault((bool(pictures[n][3]), at), {}).setdefault(n, []).append(t)
    pad = lambda b: b + bytes(-len(b) % 32)
    order = sorted(tiles)                               # the see-through ones after the others
    listed, models = b'', b''
    at = len(pad(bytes(64 + 16 * len(order))))
    for key in order:
        m, s = model([(number[n], tiles[key][n]) for n in sorted(tiles[key])], CLEAR if key[0] else GROUND)
        listed += struct.pack('<I2fI', at + len(models), s[0], s[2], len(tiles[key]))
        models += pad(m)
    table_at = at + len(models)
    spots_at = table_at + len(pad(bytes(16 * len(names))))
    data_at = spots_at + len(pad(bytes(12 * len(spots))))
    table, data = b'', b''
    for n in names:
        d, size, mip, _ = pictures[n]
        table += textures.entry(size, base + data_at + len(data), mip)
        data += pad(d)
    head = struct.pack('<4s8I', b'CRSE', len(names), 64, table_at, FIRST, len(order), sum(1 for k in order if not k[0]), spots_at, len(spots))
    return pad(head.ljust(64, b'\0') + listed) + models + pad(table) + pad(b''.join(struct.pack('<3f', *p) for p in spots)) + data


# ---- The collision

def inside(s, x, z):
    """GetCollision2DHeight's tests: is (x, z) inside the surface?"""
    e = struct.unpack_from('<19f', s)
    dx, dz = [e[5 + 3 * k] - x for k in range(4)], [e[7 + 3 * k] - z for k in range(4)]
    return (dx[0] * dz[1] - dz[0] * dx[1] >= 0 and dx[1] * dz[2] - dz[1] * dx[2] >= 0
            and dz[3] * dx[2] - dx[3] * dz[2] >= 0 and dz[0] * dx[3] - dx[0] * dz[3] >= 0)


def surface(tri, kind=0):
    """A ground triangle's 76 bytes: the plane (a, b, c, d: y = -(a x + c z + d) / b), a radius the first corner must be within, four corners
    (the last two the same), the kind (0 plain ground, 14 water) and the shape. Wound so the game's own test finds what is inside it."""
    a, b, c = tri
    u, v = [b[i] - a[i] for i in range(3)], [c[i] - a[i] for i in range(3)]
    n = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]]
    size = math.sqrt(n[0] * n[0] + n[1] * n[1] + n[2] * n[2])
    if abs(n[1]) < 1e-6 * (size or 1.0) or not size:
        raise SystemExit('[ERROR] an upright or empty ground triangle: %r' % (tri,))
    if n[1] < 0:
        size = -size
    n = [t / size for t in n]
    d = -(n[0] * a[0] + n[1] * a[1] + n[2] * a[2])
    for corners in ((a, b, c, c), (a, c, b, b)):
        far = max((p[0] - a[0]) * (p[0] - a[0]) + (p[2] - a[2]) * (p[2] - a[2]) for p in corners)
        s = struct.pack('<5f12f2i', *n, d, math.sqrt(far) + 1.0, *[t for p in corners for t in p], kind, 4)
        if inside(s, (a[0] + b[0] + c[0]) / 3, (a[2] + b[2] + c[2]) / 3):
            return s
    raise SystemExit('[ERROR] a ground triangle fails the game\'s own test: %r' % (tri,))


def wall(p, q, top=FAR, bottom=-FAR):
    """A wall from p to q, (x, z) each, that holds what is on its normal's side: (dz, -dx). CheckColliWallSegment's eight floats: the
    normal a, b, the end point, d (a x + b z + d: the distance, positive in front), the top, the bottom, the length; then p and q."""
    dx, dz = q[0] - p[0], q[1] - p[1]
    n = math.sqrt(dx * dx + dz * dz)
    a, b = dz / n, -dx / n
    return (a, b, p[0], p[1], -(a * p[0] + b * p[1]), top, bottom, n), (p[0], p[1], q[0], q[1])


def wall_face(w):
    """A wall as two upright surfaces, one a side: what the camera and the swept moves meet (kind 6)."""
    (a, b, x, z, _, top, bottom, _), (_, _, x1, z1) = w
    corners = ((x, top, z), (x, bottom, z), (x1, bottom, z1), (x1, top, z1))
    far = (x1 - x) * (x1 - x) + (z1 - z) * (z1 - z) + (top - bottom) * (top - bottom)
    return [struct.pack('<5f12f2i', s * a, 0.0, s * b, -(s * a * x + s * b * z), math.sqrt(far) + 1.0, *[t for c in corners for t in c], 6, 4)
            for s in (1.0, -1.0)]


def put_walls(out, grid, array, at, walls, poles=()):
    """The walls, the poles (x, z, radius, top, bottom) and their cells from `at` on; a wall is in every cell within one of its line. Returns
    where they end."""
    x0, z0, cols, rows, size = grid
    where, cells = [], {}
    for floats, _ in walls:
        struct.pack_into('<8f', out, at, *floats)
        where.append(LOAD + at)
        at += 32
    for x, z, r, top, bottom in poles:
        struct.pack_into('<2I5fI', out, at, 0, 0, x, z, r, top, bottom, 0)
        where.append(LOAD + at)
        at += 32
    boxes = [(0, min(s[0], s[2]) - size, max(s[0], s[2]) + size, min(s[1], s[3]) - size, max(s[1], s[3]) + size) for _, s in walls]
    boxes += [(1, x - r, x + r, z - r, z + r) for x, z, r, _, _ in poles]
    for k, (kind, ax, bx, az, bz) in enumerate(boxes):
        for cz in range(max(z0, int(math.floor(az / size))), min(z0 + rows - 1, int(math.floor(bz / size))) + 1):
            for cx in range(max(x0, int(math.floor(ax / size))), min(x0 + cols - 1, int(math.floor(bx / size))) + 1):
                cells.setdefault((cx, cz), ([], []))[kind].append(where[k])
    for (cx, cz), (ws, ps) in sorted(cells.items()):
        struct.pack_into('<2H%dI' % len(ws + ps), out, at, len(ws), len(ps), *ws, *ps)
        struct.pack_into('<I', out, array + 4 * ((cz - z0) * cols + cx - x0), LOAD + at)
        at += 4 + 4 * len(ws + ps)
    return at


# ---- The file

class City:
    def __init__(self, decomp, gdi, city):
        sys.path.insert(0, os.path.join(decomp, 'tools', '1-2-baseline'))
        import gdi_read
        disc = gdi_read.Disc(gdi)

        def read(name):
            lba, size = [(l, z) for l, z, p in disc.files() if p.upper() == '/' + name][0]
            return disc.read(lba, size)
        self.name, ground, walls, g_array, w_array = CITIES[city]
        self.data, exe = read(self.name), read('1ST_READ.BIN')
        pick = lambda at: (lambda h: (h[0], h[1], h[4], h[5], h[7]))(struct.unpack_from('<4i3if', exe, at - EXE))
        self.ground, self.walls = pick(ground), pick(walls)          # x0, z0, columns, rows, a cell's side
        self.ground_array, self.wall_array = g_array - LOAD, w_array - LOAD
        x0, z0, cols, rows, size = self.ground
        self.middle = (x0 + cols // 2) * size, (z0 + rows // 2) * size
        self.reach = (min(cols, rows) // 2 - 2) * size  # how far from the middle a course may go


def write(city, faces, pictures, ground, walls, start, out_path, header, poles=(), spots=(), area=None):
    """The collision file and the header. faces and pictures: block()'s; ground: [(triangle, kind)]; walls: wall()'s; start: (x, z, heading in
    degrees: 0 faces +z, 90 +x)."""
    x0, z0, cols, rows, size = city.ground
    out, cells = bytearray(city.data), {}
    records = [(surface(t, kind), t, True) for t, kind in ground]
    for w in walls:
        if w[0][5] < FAR:
            s = w[1]
            records += [(r, ((s[0], 0, s[1]), (s[2], 0, s[3])), False) for r in wall_face(w)]
    for n, (_, pts, floor) in enumerate(records):
        xs, zs = [p[0] for p in pts], [p[2] for p in pts]
        for cz in range(int(math.floor(min(zs) / size)), int(math.floor(max(zs) / size)) + 1):
            for cx in range(int(math.floor(min(xs) / size)), int(math.floor(max(xs) / size)) + 1):
                if not (x0 <= cx < x0 + cols and z0 <= cz < z0 + rows):
                    raise SystemExit('[ERROR] the course leaves the city\'s grid, %.0f m from its middle' % (city.reach / UNITS))
                cells.setdefault((cz, cx), ([], []))[0 if floor else 1].append(n)
    page = lambda n: (n + PAGE - 1) // PAGE * PAGE
    at = 0x100
    model_at = page(at + 76 * len(records) + sum(12 + 4 * len(a + b) for a, b in cells.values()))
    made = block(faces, pictures, LOAD + model_at, spots)
    walls_at, limit = page(model_at + len(made)), city.ground_array
    out[:limit + 4 * cols * rows] = bytes(limit + 4 * cols * rows)           # nothing of the city is left to point at
    n = 4 * city.walls[2] * city.walls[3]
    out[city.wall_array:city.wall_array + n] = bytes(n)
    room = bytearray(len(out) + 32 * len(walls) * 64)
    end = put_walls(room, city.walls, city.wall_array, walls_at, walls, poles)
    if end > limit:
        raise SystemExit('[ERROR] it takes %d bytes (ground %d, model %d, walls %d) and the free part of %s holds %d'
                         % (end, model_at, len(made), end - walls_at, city.name, limit))
    out[walls_at:end] = room[walls_at:end]
    out[city.wall_array:city.wall_array + n] = room[city.wall_array:city.wall_array + n]
    where = []
    for r, _, _ in records:
        out[at:at + 76] = r
        where.append(LOAD + at)
        at += 76
    for (cz, cx), (floor, upright) in sorted(cells.items()):                # the count of all, for the sweeps, and of the ground's, which come first
        every = [where[k] for k in floor + upright]
        struct.pack_into('<2f2H%dI' % len(every), out, at, cx * size, cz * size, len(every), len(floor), *every)
        struct.pack_into('<I', out, city.ground_array + 4 * ((cz - z0) * cols + cx - x0), LOAD + at)
        at += 12 + 4 * len(every)
    out[model_at:model_at + len(made)] = made
    if len(out) != len(city.data):
        raise SystemExit('[ERROR] %s changed its length' % city.name)

    sx, sz, heading = start
    under = [s for s, _, floor in records if floor and inside(s, sx, sz)]
    if not under:
        raise SystemExit('[ERROR] no ground under the start (%.0f, %.0f)' % (sx, sz))
    planes = [struct.unpack_from('<4f', s) for s in under]
    a, b, c, d = max(planes, key=lambda p: -(p[0] * sx + p[2] * sz + p[3]) / p[1])
    way = math.radians(heading)
    slope = (a * math.sin(way) + c * math.cos(way)) / b                     # how fast the ground falls ahead: nose down is positive
    xs, zs = [p[0] for t, _ in ground for p in t], [p[2] for t, _ in ground for p in t]
    x_0, x_1, z_0, z_1 = area or (min(xs), max(xs), min(zs), max(zs))
    open(out_path, 'wb').write(out)
    with open(header, 'w') as f:
        f.write('/* Written by course.py. */\n#define COURSE_MODEL 0x%08X\n' % (LOAD + model_at))
        for name, v in (('START_X', sx), ('START_Y', -(a * sx + c * sz + d) / b + 0.0), ('START_Z', sz), ('X0', x_0), ('X1', x_1), ('Z0', z_0), ('Z1', z_1)):
            f.write('#define COURSE_%s %.1ff\n' % (name, v))
        f.write('#define COURSE_START_YAW 0x%04X\n' % (int(round(heading * 65536 / 360.0)) & 0xFFFF))
        f.write('#define COURSE_START_PITCH 0x%04X\n' % (int(round(math.atan(slope) * 65536 / (2 * math.pi))) & 0xFFFF))
    print('%s: %d ground triangles, %d walls, %d poles, %d drawn triangles in %d textures, %d spots; %d of %d bytes'
          % (os.path.basename(out_path), len(ground), len(walls), len(poles), sum(len(t) for t in faces.values()), len(faces), len(spots), end, limit))


def picture(spec):
    """(data, size, mip, clear) of "<picture.png>:<size>[:alpha]"."""
    clear = spec.endswith(':alpha')
    path, _, size = (spec[:-6] if clear else spec).rpartition(':')
    return textures.texture(textures.read_png(path), int(size), True, clear), int(size), True, clear


def from_heights(city, path, ground_picture, across, high, step=4, repeat=16.0, start=None, heading=0.0):
    """write()'s arguments for a height picture."""
    w, h, rows = textures.read_png(path, 65535)
    unit = across * UNITS / (w - 1)
    if max(w - 1, h - 1) * unit / 2 > city.reach:
        raise SystemExit('[ERROR] %.0f x %.0f m and the city\'s grid holds %.0f a side' % (across, (h - 1) * unit / UNITS, 2 * city.reach / UNITS))
    ox, oz = city.middle[0] - (w - 1) * unit / 2, city.middle[1] - (h - 1) * unit / 2
    up = lambda c, r: rows[r][c][0] * high * UNITS / 65535.0

    def corner(c, r):
        c0, c1, r0, r1 = max(c - 1, 0), min(c + 1, w - 1), max(r - 1, 0), min(r + 1, h - 1)
        nx, nz = -(up(c1, r) - up(c0, r)) / ((c1 - c0) * unit), -(up(c, r1) - up(c, r0)) / ((r1 - r0) * unit)
        size = math.sqrt(nx * nx + 1.0 + nz * nz)
        return (ox + c * unit, up(c, r), oz + r * unit, nx / size, 1.0 / size, nz / size, c * unit / (repeat * UNITS), r * unit / (repeat * UNITS))
    cs, rs = list(range(0, w - 1, step)) + [w - 1], list(range(0, h - 1, step)) + [h - 1]
    v = [[corner(c, r) for c in cs] for r in rs]
    tris = []
    for j in range(len(rs) - 1):
        for i in range(len(cs) - 1):
            a, b, c, d = v[j][i], v[j][i + 1], v[j + 1][i], v[j + 1][i + 1]
            tris += [(a, c, b), (b, c, d)]
    x0, x1, z0, z1 = ox + unit, ox + (w - 2) * unit, oz + unit, oz + (h - 2) * unit
    ring = [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]                         # each wall's normal, (dz, -dx), points in when it goes round this way
    walls = [wall(ring[(k + 1) % 4], ring[k]) for k in range(4)]
    px, pz = start or ((w - 1) / 2.0, (h - 1) / 2.0)
    return dict(faces={'ground': tris}, pictures={'ground': picture(ground_picture)}, ground=[(tuple(p[:3] for p in t), 0) for t in tris],
                walls=walls, start=(ox + px * unit, oz + pz * unit, heading), area=(x0, x1, z0, z1))


def from_design(city, model_obj, ground_obj, pictures, start, heading=0.0, walls_obj=None, spots_path=None):
    """write()'s arguments for OBJ files."""
    mx, mz = city.middle
    put = lambda p: (p[0] + mx, p[1], p[2] + mz)

    def corners(path):
        verts, _, tris, _ = mesh.read_obj(path)
        return [tuple(put(verts[i]) for i in t) for t in tris]
    verts, uvs, tris, tags = mesh.read_obj(model_obj)
    faces = {}
    for t in tris:
        p = [put(verts[i]) for i in t]
        n = _normal(p)
        if n is None:
            continue
        if tags[t[0]] not in pictures:
            raise SystemExit('[ERROR] no --texture for the material %r' % tags[t[0]])
        faces.setdefault(tags[t[0]], []).append(tuple(q + n + uvs[i] for q, i in zip(p, t)))
    ground = [(t, 0) for t in corners(ground_obj) if _normal(t)]
    walls = {}
    for t in corners(walls_obj) if walls_obj else ():
        n = _normal(t)
        if n is None:
            continue
        if abs(n[1]) > 0.1:
            raise SystemExit('[ERROR] a face of the walls that is not upright: %r' % (t,))
        size = math.sqrt(n[0] * n[0] + n[2] * n[2])
        way = -n[2] / size, n[0] / size                 # along the wall: its normal is (dz, -dx)
        ends = sorted(t, key=lambda p: p[0] * way[0] + p[2] * way[1])
        key = tuple(round(x, 2) for x in (ends[0][0], ends[0][2], ends[2][0], ends[2][2]))
        hi, lo = max(p[1] for p in t), min(p[1] for p in t)
        if key in walls:                                # a quad's two triangles are one wall
            hi, lo = max(hi, walls[key][2]), min(lo, walls[key][3])
        walls[key] = (ends[0][0], ends[0][2]), (ends[2][0], ends[2][2]), hi, lo
    spots = []
    for line in open(spots_path) if spots_path else ():
        if line.split():
            x, z = (float(v) for v in line.split()[:2])
            spots.append((x + mx, 0.0, z + mz))
    return dict(faces=faces, pictures={n: pictures[n] for n in faces}, ground=ground, walls=[wall(*w) for w in walls.values()],
                start=(start[0] + mx, start[1] + mz, heading), spots=spots)


def _normal(t):
    a, b, c = t
    u, v = [b[k] - a[k] for k in range(3)], [c[k] - a[k] for k in range(3)]
    n = u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]
    size = math.sqrt(n[0] * n[0] + n[1] * n[1] + n[2] * n[2])
    return tuple(x / size for x in n) if size > 1e-9 else None


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    opts = [(a[2:].split('=', 1) + [''])[:2] for a in sys.argv[1:] if a.startswith('--')]
    one = {k: v for k, v in opts if k != 'texture'}
    known = {'height': {'across', 'high', 'step', 'repeat', 'start', 'heading', 'original'},
             'design': {'start', 'heading', 'walls', 'spots', 'original'}}
    if len(args) != 7 or args[0] not in known or set(one) - known[args[0]] or not set(one) >= ({'across', 'high'} if args[0] == 'height' else {'start'}):
        sys.exit(__doc__)
    city = City(args[1], args[2], 'original' if 'original' in one else 'arcade')
    start = tuple(float(v) for v in one['start'].split(',')) if 'start' in one else None
    heading = float(one.get('heading', 0))
    if args[0] == 'height':
        made = from_heights(city, args[3], args[4], float(one['across']), float(one['high']), int(one.get('step', 4)), float(one.get('repeat', 16)),
                            start, heading)
    else:
        pictures = {}
        for k, v in opts:
            if k == 'texture':
                name, _, spec = v.partition('=')
                pictures[name] = picture(spec)
        made = from_design(city, args[3], args[4], pictures, start, heading, one.get('walls'), one.get('spots'))
    write(city, out_path=args[5], header=args[6], **made)


if __name__ == '__main__':
    main()
