#!/usr/bin/env python3
"""Another game's motion on Crazy Taxi's people (moves layer): the source's skeleton, posed frame by frame, made clips of the game's own
motion format, at build time. The part that reads the source game's files is the mod's own; it uses this one:

    import retarget
    game = retarget.standing(decomp, gdi)               the game's standing pose
    fit = retarget.Fit(game, stand, NODES, LIMBS, PELVIS, ANKLES)
    retarget.write_clip('stride.clip', [fit.record(frame) for frame in stride])
    print(fit.scale, fit.lift)                          pack_moves.py's --scale and --lift

A frame is {node: At(rotation, place)}: each of the source's joints in its world, in the game's axes: y up, his right at +x, his front at
-z (turn the source's frames first if its character faces another way). `stand` is the frame where he stands upright, the one that
calibrates the rest. At() chains as a skeleton does: parent.move(offset).turn(rz(a)).turn(ry(b)).

Crazy Taxi's bones, and what each map gives:
    15 the pelvis, 8 the torso, 1 the head, 14 13 12 the right thigh, shin and foot, 11 10 9 the left's, 7 6 5 the right upper arm, forearm
    and hand, 4 3 2 the left's
    NODES   {bone: the source's node whose rotation it follows}, every bone above
    LIMBS   {bone: (node, node)}: the two joints its direction runs between: every bone but the pelvis, the head, the hands and the feet
    PELVIS  the source's pelvis node
    ANKLES  its two ankle nodes

How: each bone points along the source's limb, joint to joint, and takes its twist from the source's rotation, calibrated on `stand` against
the game's standing pose. The game's bone lengths stay. The pelvis height keeps his lower ankle as far off the ground as the source's, so he
takes off and lands when the source does, and lifts him until no joint is nearer the ground than a limb is thick (lying after a
fall). The game bends over one joint from hips to neck: a source that bends over two folds him at the waist in a deep crouch, and
`upright` (0 to 1) eases the torso back toward vertical. The clips play in place: the layer moves him.

A clip file is its frames, 396 bytes each: the root's place, then two axes (+x and +y, in the parent's axes) a bone."""
import math
import os
import struct
import sys

MOTIONS = 0x0C880000                                    # where the game reads MOTDC.BIN
STANDING = 0x0CAE3244                                   # its standing motion
PELVIS_HIGH, ANKLE_HIGH = 10.58, 1.25                   # in that pose, over the ground
CLEAR = 1.0                                             # no joint nearer the ground than this: about half a limb's thickness
# The game's skeleton (humanDraw): each bone's parent and its place in the parent's axes.
PARENT = {0: None, 8: 0, 1: 8, 4: 8, 3: 4, 2: 3, 7: 8, 6: 7, 5: 6, 15: 0, 11: 15, 10: 11, 9: 10, 14: 15, 13: 14, 12: 13}
PLACE = {1: (4.4849, 0, 0), 4: (3.6611, 0.056, -1.7876), 3: (2.508, 0, 0), 2: (2.5145, 0, 0),
         7: (3.6611, 0.056, 1.7876), 6: (2.508, 0, 0), 5: (2.5145, 0, 0),
         11: (1.1603, 0.1486, -1.1764), 10: (4.051, 0, 0), 9: (4.2466, 0, 0),
         14: (1.1603, 0.1486, 1.1764), 13: (4.051, 0, 0), 12: (4.2466, 0, 0)}
ORDER = [0, 8, 1, 4, 3, 2, 7, 6, 5, 15, 11, 10, 9, 14, 13, 12]
SAME = [[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]]


# Rotations are 3 x 3, a list of rows. The sums are written out, in one order, so every machine gives the same bits.
def mul(a, b):
    return [[r[0] * b[0][j] + r[1] * b[1][j] + r[2] * b[2][j] for j in range(3)] for r in a]


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def along(a, v):
    """v turned by a."""
    return [dot(r, v) for r in a]


def rx(t):
    c, s = math.cos(t), math.sin(t)
    return [[1.0, 0.0, 0.0], [0.0, c, -s], [0.0, s, c]]


def ry(t):
    c, s = math.cos(t), math.sin(t)
    return [[c, 0.0, s], [0.0, 1.0, 0.0], [-s, 0.0, c]]


def rz(t):
    c, s = math.cos(t), math.sin(t)
    return [[c, -s, 0.0], [s, c, 0.0], [0.0, 0.0, 1.0]]


def flip(a):
    """Rows for columns: the turn back."""
    return [list(x) for x in zip(*a)]


def less(a, b):
    return [a[i] - b[i] for i in range(3)]


def unit(v):
    n = math.sqrt(dot(v, v)) or 1.0
    return [x / n for x in v]


def cross(a, b):
    return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]


class At:
    """A joint: its rotation and its place in the world."""

    def __init__(self, turn=None, place=None):
        self.R, self.t = turn or SAME, place or [0.0, 0.0, 0.0]

    def move(self, v):
        d = along(self.R, v)
        return At(self.R, [self.t[i] + d[i] for i in range(3)])

    def turn(self, r):
        return At(mul(self.R, r), self.t)

    def axes(self, m):
        """The joint in other axes: m takes the source's to the game's."""
        return At(mul(mul(m, self.R), flip(m)), along(m, self.t))


def pose(record):
    """The game's bones for a record, the root at the origin."""
    out = {}
    for b in ORDER:
        x, y = record[1 + 2 * b], record[2 + 2 * b]
        r = flip([x, y, cross(x, y)])
        out[b] = At(r) if PARENT[b] is None else out[PARENT[b]].move(PLACE.get(b, (0.0, 0.0, 0.0))).turn(r)
    return out


def standing(decomp, gdi):
    """The game's standing pose, from the user's disc."""
    sys.path.insert(0, os.path.join(decomp, 'tools', '1-2-baseline'))
    import gdi_read
    disc = gdi_read.Disc(gdi)
    lba, size = [(l, z) for l, z, p in disc.files() if p.upper() == '/MOTDC.BIN'][0]
    d = disc.read(lba, size)
    at = struct.unpack_from('<I', d, STANDING - MOTIONS + 8)[0] - MOTIONS + 396
    return pose([list(struct.unpack_from('<3f', d, at + 12 * v)) for v in range(33)])


class Fit:
    def __init__(self, game, stand, nodes, limbs, pelvis, ankles, upright=0.0):
        self.nodes, self.limbs, self.ankles, self.upright = nodes, limbs, ankles, upright
        self.scale = PELVIS_HIGH / stand[pelvis].t[1]   # the game's size to the source's one
        self.ankle = self.low(stand)
        self.lift = self.ankle - ANKLE_HIGH             # how much higher the source's ankles stand: its gear under them
        self.set = {b: mul(flip(stand[n].R), game[b].R) for b, n in nodes.items()}

    def low(self, frame):
        return min(frame[n].t[1] for n in self.ankles) * self.scale

    def record(self, frame):
        """One frame of a clip: 33 vectors."""
        world = {0: SAME}
        rec = [[0.0, 0.0, 0.0] for _ in range(33)]
        rec[1], rec[2] = [1.0, 0.0, 0.0], [0.0, 1.0, 0.0]        # the root: no turn of its own
        for b in ORDER[1:]:
            w = mul(frame[self.nodes[b]].R, self.set[b])
            if b in self.limbs:
                a, c = self.limbs[b]
                x = unit(less(frame[c].t, frame[a].t))
                if b == 8 and self.upright:
                    u = self.upright
                    x = unit([x[0] * (1 - u), x[1] * (1 - u) + u, x[2] * (1 - u)])
                y = [w[i][1] for i in range(3)]
                d = dot(y, x)
                y = unit([y[i] - d * x[i] for i in range(3)])
                w = flip([x, y, cross(x, y)])
            local = mul(flip(world[PARENT[b]]), w)
            world[b] = w
            rec[1 + 2 * b] = [local[i][0] for i in range(3)]
            rec[2 + 2 * b] = [local[i][1] for i in range(3)]
        at = pose(rec)
        rec[0][1] = max(ANKLE_HIGH + self.low(frame) - self.ankle - min(at[9].t[1], at[12].t[1]), CLEAR - min(at[b].t[1] for b in ORDER[1:]))
        return rec


def write_clip(path, records):
    open(path, 'wb').write(b''.join(struct.pack('<3f', *v) for rec in records for v in rec))
