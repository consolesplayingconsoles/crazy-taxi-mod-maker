#!/usr/bin/env python3
"""A gear's file (moves layer): its clips, its model and its textures, as src/mod_moves.c reads it.

    pack_moves.py <mod_moves_config.h> <out> <clip>=<file> ... [options]

<clip>: a name of the config's clips without MOVE_ (STAND, STRIDE, TRICK_A ...); its file is retarget.py's. STAND must be there: a clip the
file does not have is shown as it. <out> goes on the disc under its gear's name in GEAR_FILES.

    --right=<model.obj> --left=<model.obj>      a model on each foot, in the foot bone's axes: +x on down the shin, +y the toes
    --deck=<model.obj>                          or one under both feet: +x its nose, +y up
    --texture=<material>=<picture.png>:<size>   for each material of the models (tools/textures)
    --scale=<n>     the model's size: what retarget.py's fit gives, when the model is the source's own (1)
    --lift=<n>      feet: how much higher he stands on it, the same fit's (0)
    --under=<n>     a deck: how far its wheels are under its origin, in the model's units (0)

The file is loaded whole into the mod heap (layers/mod-heap), with the city's rails when the ledges layer is there, and is read again at each
change of gear. Its layout, little-endian: "MOVE", the clip count, the model block's offset (0 none), the model's scale, the lift, the
deck's length, the wheels' depth, 0; then {frame count, offset} a clip, a clip being its frames with the first one twice; then the model block: "GEAR",
the right foot's model (or the deck's), the left's (0 for a deck), the texture count, the texture table's offset, the first texture's number, then
the models, the table and the textures, each on 32 bytes."""
import os
import re
import struct
import sys

TOOLS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tools')
sys.path[:0] = [os.path.join(TOOLS, t) for t in ('textures', 'course', 'mesh')]
import course                                           # noqa: E402  model(): the game's flat model format
import mesh                                             # noqa: E402  read_obj()
import textures                                         # noqa: E402

FRAME = 396
HEAP = 0x31000                                          # the mod heap's size (src/mod_heap.h)
FIRST = 1940                                            # the gear's first texture number: the game leaves 1938 to 1999 free


def clip_names(config):
    body = re.sub(r'/\*.*?\*/', '', open(config).read(), flags=re.S)
    names = re.search(r'enum\s*\{\s*(MOVE_STAND.*?)MOVES_COUNT', body, re.S).group(1)
    return re.findall(r'MOVE_(\w+)', names)


def pad(b):
    return b + bytes(-len(b) % 32)


def normals(verts, tris):
    """A normal a vertex: the sum of its triangles', by place, so a texture's seam does not show."""
    total = {}
    for t in tris:
        a, b, c = (verts[i] for i in t)
        u, v = [b[k] - a[k] for k in range(3)], [c[k] - a[k] for k in range(3)]
        n = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
        for p in (a, b, c):
            s = total.setdefault(p, [0.0, 0.0, 0.0])
            for k in range(3):
                s[k] += n[k]
    out = {}
    for p, n in total.items():
        size = (n[0] * n[0] + n[1] * n[1] + n[2] * n[2]) ** 0.5 or 1.0
        out[p] = tuple(x / size for x in n)
    return out


def gear_model(path, slots):
    """(the model's bytes, its length along x)"""
    verts, uvs, tris, tags = mesh.read_obj(path)
    n = normals(verts, tris)
    by = {}
    for t in tris:
        if tags[t[0]] not in slots:
            sys.exit('[ERROR] %s: no --texture for its material %r' % (path, tags[t[0]]))
        by.setdefault(slots[tags[t[0]]], []).append(tuple(verts[i] + n[verts[i]] + uvs[i] for i in t))
    xs = [v[0] for v in verts]
    return course.model([(FIRST + s, by[s]) for s in sorted(by)], course.PERSON)[0], max(xs) - min(xs)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    opts = [a[2:].split('=', 1) for a in sys.argv[1:] if a.startswith('--')]
    one = {o[0]: o[1] for o in opts if len(o) == 2 and o[0] != 'texture'}
    if len(args) < 3 or any(len(o) != 2 for o in opts) or set(one) - {'right', 'left', 'deck', 'scale', 'lift', 'under'}:
        sys.exit(__doc__)
    if ('right' in one) != ('left' in one) or ('deck' in one and 'right' in one):
        sys.exit('[ERROR] a gear is --right and --left, or --deck')
    names, clips = clip_names(args[0]), {}
    for a in args[2:]:
        name, _, path = a.partition('=')
        if name not in names:
            sys.exit('[ERROR] %s: the clips are %s' % (name, ', '.join(names)))
        clips[name] = open(path, 'rb').read()
        if not clips[name] or len(clips[name]) % FRAME:
            sys.exit('[ERROR] %s is not a clip: %d bytes' % (path, len(clips[name])))
    if 'STAND' not in clips:
        sys.exit('[ERROR] no STAND clip')

    at, table, body = 32 + 8 * len(names), b'', b''
    for name in names:
        c = clips.get(name, b'')
        table += struct.pack('<2I', len(c) // FRAME, at + len(body) if c else 0)
        body += c[:FRAME] + c
    out = pad(bytes(32) + table + body)

    block, length = 0, 0.0
    if 'deck' in one or 'right' in one:
        slots, pictures = {}, []
        for o in opts:
            if o[0] == 'texture':
                material, _, rest = o[1].partition('=')
                path, _, size = rest.rpartition(':')
                slots[material] = len(pictures)
                pictures.append((path, int(size)))
        block = len(out)
        first, length = gear_model(one.get('deck') or one['right'], slots)
        first = pad(first)
        second = pad(gear_model(one['left'], slots)[0]) if 'left' in one else b''
        table_at = 32 + len(first) + len(second)
        data_at = table_at + len(pad(bytes(16 * len(pictures))))
        table, data = b'', b''
        for path, size in pictures:
            table += textures.entry(size, data_at + len(data))
            data += pad(textures.texture(textures.read_png(path), size))
        out += pad(struct.pack('<6I', 0x52414547, 32, 32 + len(first) if second else 0, len(pictures), table_at, FIRST))
        out += first + second + pad(table) + data
    out = struct.pack('<3I4fI', 0x45564F4D, len(names), block, float(one.get('scale', 1)), float(one.get('lift', 0)), length,
                      float(one.get('under', 0)), 0) + out[32:]
    room = (len(out) + 2047) // 2048 * 2048 + 64         # read in whole sectors, to a 32-byte line, in a block of the heap's
    if room > HEAP:
        sys.exit('[ERROR] it takes %d bytes and the mod heap holds %d: shorter clips, fewer of them, or smaller textures' % (room, HEAP))
    open(args[1], 'wb').write(out)
    print('%s: %d clips of %d, %d frames, %d bytes of the mod heap\'s %d' % (
        os.path.basename(args[1]), len(clips), len(names), sum(len(c) // FRAME for c in clips.values()), room, HEAP))


if __name__ == '__main__':
    main()
