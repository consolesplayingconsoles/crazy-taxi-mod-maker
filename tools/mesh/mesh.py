#!/usr/bin/env python3
"""A triangle mesh with fewer triangles: edge collapse by quadric error (Garland and Heckbert), plain Python.

    mesh.py <mesh.obj> <triangles> <out.obj>

Used from another tool:
    verts, uvs, tris, tags = reduce(verts, uvs, tris, target, tags)
    verts, uvs, tris, tags = read_obj(path)     a vertex's tag is its material

An edge collapse keeps one of the edge's two vertices where it is (the one that costs less), so every vertex that stays keeps its own
texture coordinates and its place on the surface. Vertices are welded by position and texture coordinates first (a strip repeats
them); a collapse that would turn a triangle over is refused, and so is one that moves a vertex off the mesh's border, which carries the
silhouette and the seams between textures. The cost of a vertex is the squared distance to the planes of its triangles; a border edge adds a
plane across it, so the border does not shrink."""
import heapq
import math
import sys


def _plane(a, b, c):
    u = [b[k] - a[k] for k in range(3)]
    v = [c[k] - a[k] for k in range(3)]
    n = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]]
    area = math.sqrt(n[0] * n[0] + n[1] * n[1] + n[2] * n[2])
    if area < 1e-12:
        return None, 0.0
    n = [x / area for x in n]
    return (n[0], n[1], n[2], -(n[0] * a[0] + n[1] * a[1] + n[2] * a[2])), area / 2.0


def _quadric(p, w):
    a, b, c, d = p
    return [w * a * a, w * a * b, w * a * c, w * a * d, w * b * b, w * b * c, w * b * d, w * c * c, w * c * d, w * d * d]


def _add(q, r):
    return [x + y for x, y in zip(q, r)]


def _err(q, v):
    x, y, z = v
    return (q[0] * x * x + 2 * q[1] * x * y + 2 * q[2] * x * z + 2 * q[3] * x + q[4] * y * y + 2 * q[5] * y * z + 2 * q[6] * y
            + q[7] * z * z + 2 * q[8] * z + q[9])


def _normal(p, a, b, c):
    u = [p[b][k] - p[a][k] for k in range(3)]
    v = [p[c][k] - p[a][k] for k in range(3)]
    n = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]]
    l = math.sqrt(n[0] * n[0] + n[1] * n[1] + n[2] * n[2])
    return [x / l for x in n] if l > 1e-12 else None


def reduce(verts, uvs, tris, target, tags=None):
    """Returns (positions, texture coordinates, triangles, tags): `tags` is one value per vertex (the texture it uses); it is
    welded on and kept, so a vertex of one tag is never merged into another's."""
    tags = tags or [0] * len(verts)
    key, remap, pos, uv, tg = {}, [], [], [], []
    for p, t, g in zip(verts, uvs, tags):
        k = (round(p[0], 4), round(p[1], 4), round(p[2], 4), round(t[0], 4), round(t[1], 4), g)
        if k not in key:
            key[k] = len(pos)
            pos.append(tuple(p))
            uv.append(tuple(t))
            tg.append(g)
        remap.append(key[k])
    faces = {}
    seen = set()
    for a, b, c in tris:
        a, b, c = remap[a], remap[b], remap[c]
        if a == b or b == c or a == c:
            continue
        k = tuple(sorted((a, b, c)))
        if k in seen:
            continue
        seen.add(k)
        faces[len(faces)] = (a, b, c)
    if len(faces) <= target:
        return pos, uv, list(faces.values()), tg
    adj = [set() for _ in pos]
    edges = {}
    for f, (a, b, c) in faces.items():
        for v in (a, b, c):
            adj[v].add(f)
        for e in ((a, b), (b, c), (c, a)):
            k = (min(e), max(e))
            edges[k] = edges.get(k, 0) + 1
    border = set(k for k, n in edges.items() if n == 1)
    bverts = set(v for k in border for v in k)
    Q = [[0.0] * 10 for _ in pos]
    for f, (a, b, c) in faces.items():
        pl, area = _plane(pos[a], pos[b], pos[c])
        if pl:
            q = _quadric(pl, area)
            for v in (a, b, c):
                Q[v] = _add(Q[v], q)
    for (a, b) in sorted(border):                       # in order: a vertex's quadrics are summed the same way everywhere
        for f in adj[a] & adj[b]:
            fa, fb, fc = faces[f]
            n = _normal(pos, fa, fb, fc)
            if not n:
                continue
            e = [pos[b][k] - pos[a][k] for k in range(3)]
            m = [e[1] * n[2] - e[2] * n[1], e[2] * n[0] - e[0] * n[2], e[0] * n[1] - e[1] * n[0]]
            l = math.sqrt(m[0] * m[0] + m[1] * m[1] + m[2] * m[2])
            if l < 1e-12:
                continue
            m = [x / l for x in m]
            q = _quadric((m[0], m[1], m[2], -(m[0] * pos[a][0] + m[1] * pos[a][1] + m[2] * pos[a][2])), 4.0 * l)
            Q[a] = _add(Q[a], q)
            Q[b] = _add(Q[b], q)
    alive = [True] * len(pos)
    stamp = [0] * len(pos)
    heap = []

    def push(a, b):
        q = _add(Q[a], Q[b])
        heapq.heappush(heap, (_err(q, pos[b]), a, b, stamp[a], stamp[b]))      # a goes into b (b stays)
        heapq.heappush(heap, (_err(q, pos[a]), b, a, stamp[a], stamp[b]))

    for k in edges:
        push(*k)
    count = len(faces)
    while count > target and heap:
        cost, r, s, sr, ss = heapq.heappop(heap)
        if not (alive[r] and alive[s]) or stamp[r] != sr or stamp[s] != ss:
            continue
        if r in bverts and not ((min(r, s), max(r, s)) in border):
            continue
        ok = True
        for f in adj[r]:
            a, b, c = faces[f]
            if s in (a, b, c):
                continue
            old = _normal(pos, a, b, c)
            new = _normal(pos, *[s if v == r else v for v in (a, b, c)])
            if old is None or new is None or old[0] * new[0] + old[1] * new[1] + old[2] * new[2] < 0.2:
                ok = False
                break
        if not ok:
            continue
        for f in list(adj[r]):
            a, b, c = faces[f]
            if s in (a, b, c):
                for v in (a, b, c):
                    adj[v].discard(f)
                del faces[f]
                count -= 1
            else:
                faces[f] = tuple(s if v == r else v for v in (a, b, c))
                adj[s].add(f)
        adj[r] = set()
        alive[r] = False
        Q[s] = _add(Q[s], Q[r])
        stamp[s] += 1
        if r in bverts:
            bverts.add(s)
        nb = set()
        for f in adj[s]:
            nb.update(faces[f])
        nb.discard(s)
        for n in nb:
            push(s, n)
    used = sorted(set(v for f in faces.values() for v in f))
    idx = dict((v, i) for i, v in enumerate(used))
    return [pos[v] for v in used], [uv[v] for v in used], [tuple(idx[v] for v in f) for f in faces.values()], [tg[v] for v in used]


def read_obj(path):
    """(positions, texture coordinates, triangles, tags) of an OBJ file: a vertex for each corner written differently, v counted down from the
    picture's top as the game does, and its material (usemtl) as its tag."""
    pos, tex, verts, uvs, tags, tris, known, material = [], [], [], [], [], [], {}, ''
    for line in open(path):
        t = line.split()
        if not t:
            continue
        if t[0] == 'v':
            pos.append(tuple(float(x) for x in t[1:4]))
        elif t[0] == 'vt':
            tex.append((float(t[1]), 1.0 - float(t[2])))
        elif t[0] == 'usemtl':
            material = ' '.join(t[1:])
        elif t[0] == 'f':
            face = []
            for corner in t[1:]:
                n = (corner.split('/') + [''])[:2]
                p = int(n[0])
                k = (p - 1 if p > 0 else len(pos) + p, (int(n[1]) - 1 if int(n[1]) > 0 else len(tex) + int(n[1])) if n[1] else None, material)
                if k not in known:
                    known[k] = len(verts)
                    verts.append(pos[k[0]])
                    uvs.append(tex[k[1]] if k[1] is not None else (0.0, 0.0))
                    tags.append(material)
                face.append(known[k])
            tris += [(face[0], face[i], face[i + 1]) for i in range(1, len(face) - 1)]
    return verts, uvs, tris, tags


def write_obj(path, verts, uvs, tris, tags):
    with open(path, 'w') as f:
        for p in verts:
            f.write('v %.6f %.6f %.6f\n' % tuple(p))
        for u, v in uvs:
            f.write('vt %.6f %.6f\n' % (u, 1.0 - v))
        last = None
        for t in sorted(tris, key=lambda t: tags[t[0]]):
            if tags[t[0]] != last:
                last = tags[t[0]]
                f.write('usemtl %s\n' % last)
            f.write('f %s\n' % ' '.join('%d/%d' % (i + 1, i + 1) for i in t))


def main():
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    mesh = read_obj(sys.argv[1])
    less = reduce(mesh[0], mesh[1], mesh[2], int(sys.argv[2]), mesh[3])
    write_obj(sys.argv[3], *less)
    print('%d triangles made %d, %d vertices' % (len(mesh[2]), len(less[2]), len(less[0])))


if __name__ == '__main__':
    main()
