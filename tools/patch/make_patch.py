#!/usr/bin/env python3
"""A mod's release patch: a BPS over the sectors of the disc's data track the build changed, and the facts a patcher needs.

    make_patch.py <original track> <built track> <out> [--reuse=<disc file>] ... [--made=<disc file>=<the build's file>=<game>] ...

The track is the disc's third, the data track of Crazy Taxi (Europe), raw sectors of 2352 bytes. The build must have changed a copy of it
in place. Writes <out>.bps and <out>.json. Standard library only; the tracks are only read.

--reuse: a file of the game's whose own data the changed ones use again (a rewritten collision file): its original sectors are read too, so
they are copied from the player's disc and not stored. 1ST_READ.BIN and SPRCOMM.BIN always are.
--made: a file the patcher makes at patch time from the player's copy of another game, and the name of that game. The patch only copies from it: no
run of GRAM bytes of it may be in the patch itself; that is checked here, and no patch is written otherwise.

The patch's source is the 2048 data bytes of the "read" sectors joined in order, then the made files in order; its target is the data of the
"write" sectors. The .json: the track's size and SHA-1, "start" (the first sector's number), "read" and "write" as [sector, count] runs, the made
files' sizes and SHA-1s, the patch's SHA-1, and the SHA-1s of the sectors written and of the whole built track. A patcher checks the player's track,
puts the source together, applies the BPS, writes the sectors back, with each one's error codes made again, and checks the result."""
import hashlib
import json
import os
import struct
import sys
import zlib

RAW, DATA, HEAD, START = 2352, 2048, 16, 45000
GRAM, STEP = 16, 8                      # the source is indexed every STEP bytes, GRAM at a time: any run of GRAM + STEP - 1 is found
OWN = ["1ST_READ.BIN", "SPRCOMM.BIN"]   # the files a mod rewrites: the program, the title's logo
SIZE, SHA1 = 1185760800, "373db745559ba9c267a480f076283b9aa7a6ffad"       # the untouched track


def sha1_file(path):
    h = hashlib.sha1()
    with open(path, "rb") as f:
        for part in iter(lambda: f.read(1 << 24), b""):
            h.update(part)
    return h.hexdigest()


def data_of(path, runs):
    out = bytearray()
    with open(path, "rb") as f:
        for at, n in runs:
            f.seek((at - START) * RAW)
            raw = f.read(n * RAW)
            for s in range(0, n * RAW, RAW):
                out += raw[s + HEAD:s + HEAD + DATA]
    return bytes(out)


def runs_of(sectors):
    runs = []
    for s in sorted(sectors):
        if runs and runs[-1][0] + runs[-1][1] == s:
            runs[-1][1] += 1
        else:
            runs.append([s, 1])
    return runs


def changed(a, b):
    out, at, n = [], START, 512
    with open(a, "rb") as fa, open(b, "rb") as fb:
        while True:
            x, y = fa.read(RAW * n), fb.read(RAW * n)
            if len(x) != len(y):
                sys.exit("[ERROR] the two tracks differ in size: the build must keep every file where it was")
            if not x:
                return out
            if x != y:
                out += [at + i for i in range(len(x) // RAW) if x[i * RAW:(i + 1) * RAW] != y[i * RAW:(i + 1) * RAW]]
            at += n


def extents(path, names):
    """The sectors of files of the disc's root directory."""
    pvd = data_of(path, [(START + 16, 1)])
    lba, size = struct.unpack_from("<I", pvd, 158)[0], struct.unpack_from("<I", pvd, 166)[0]
    root, at, found = data_of(path, [(lba, (size + DATA - 1) // DATA)]), 0, {}
    while at < size:
        n = root[at]
        if not n:
            at = (at // DATA + 1) * DATA
            continue
        name = root[at + 33:at + 33 + root[at + 32]].decode("latin-1").split(";")[0]
        found[name] = struct.unpack_from("<I", root, at + 2)[0], struct.unpack_from("<I", root, at + 10)[0]
        at += n
    for f in names:
        if f not in found:
            sys.exit("[ERROR] no %s in the disc's root directory" % f)
    return {s for f in names for s in range(found[f][0], found[f][0] + (found[f][1] + DATA - 1) // DATA)}


def vlq(n):
    out = bytearray()
    while True:
        x, n = n & 0x7F, n >> 7
        if not n:
            out.append(0x80 | x)
            return bytes(out)
        out.append(x)
        n -= 1


def same(a, i, b, j):
    """How many bytes a from i and b from j have alike."""
    most, n, step = min(len(a) - i, len(b) - j), 0, 64
    while n < most:
        step = min(step, most - n)
        if a[i + n:i + n + step] == b[j + n:j + n + step]:
            n, step = n + step, step * 2
        elif step == 1:
            break
        else:
            step = max(1, step // 4)
    return n


def bps(src, dst, home):
    """(the patch, its literal runs). home: the target sector's own place in the source, tried first."""
    index = {}
    for i in range(0, len(src) - GRAM + 1, STEP):
        index.setdefault(src[i:i + GRAM], i)
    out, lits, lit, rel, t = bytearray(b"BPS1") + vlq(len(src)) + vlq(len(dst)) + vlq(0), [], bytearray(), 0, 0

    def flush():
        if lit:
            out.extend(vlq(((len(lit) - 1) << 2) | 1) + lit)
            lits.append(bytes(lit))
            lit.clear()

    while t < len(dst):
        best, at = 0, 0
        for c in (home(t), rel, index.get(dst[t:t + GRAM])):
            if c is not None and 0 <= c < len(src):
                n = same(src, c, dst, t)
                if n > best:
                    best, at = n, c
        if best < 8:
            lit.append(dst[t])
            t += 1
            continue
        flush()
        out += vlq(((best - 1) << 2) | 2) + vlq(abs(at - rel) << 1 | (at < rel))
        rel, t = at + best, t + best
    flush()
    out += struct.pack("<2I", zlib.crc32(src), zlib.crc32(dst))
    return bytes(out + struct.pack("<I", zlib.crc32(out))), lits


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    opts = [a[2:].split("=") for a in sys.argv[1:] if a.startswith("--")]
    if len(args) != 3 or any((o[0], len(o)) not in (("reuse", 2), ("made", 4)) for o in opts):
        sys.exit(__doc__)
    disc, built, out = args
    if os.path.getsize(disc) != SIZE or sha1_file(disc) != SHA1:
        sys.exit("[ERROR] %s is not the untouched data track of Crazy Taxi (Europe)" % disc)
    write = changed(disc, built)
    if not write:
        sys.exit("[ERROR] the build changed nothing")
    read = runs_of(set(write) | extents(disc, OWN + [o[1] for o in opts if o[0] == "reuse"]))
    write = runs_of(write)
    made = [(o[1], open(o[2], "rb").read(), o[3]) for o in opts if o[0] == "made"]
    src, dst = data_of(disc, read) + b"".join(d for _, d, _ in made), data_of(built, write)
    place, at = {}, 0
    for s, n in read:
        for i in range(n):
            place[s + i] = at
            at += DATA
    order = [s + i for s, n in write for i in range(n)]
    patch, stored = bps(src, dst, lambda t: place[order[t // DATA]] + t % DATA)

    grams = {x[i:i + GRAM] for x in stored for i in range(len(x) - GRAM + 1)}
    for name, d, game in made:
        hit = [i for i in range(0, len(d) - GRAM + 1) if d[i:i + GRAM] in grams]
        if hit:
            sys.exit("[ERROR] the patch holds %d runs of %s's own bytes (made from %s), the first at 0x%X" % (len(hit), name, game, hit[0]))

    sha1 = lambda b: hashlib.sha1(b).hexdigest()
    facts = dict(track=dict(size=SIZE, sha1=SHA1), start=START, read=read, write=write,
                 made=[dict(name=n, size=len(d), sha1=sha1(d), game=g) for n, d, g in made],
                 patch=dict(name=os.path.basename(out) + ".bps", sha1=sha1(patch)),
                 result=dict(written=sha1(dst), sha1=sha1_file(built)))
    open(out + ".bps", "wb").write(patch)
    with open(out + ".json", "w") as f:
        json.dump(facts, f, indent=1)
    print("%s.bps: %d bytes (%d of them stored, the longest run %d), %d sectors written" % (
        os.path.basename(out), len(patch), sum(map(len, stored)), max(map(len, stored), default=0), len(order)))


if __name__ == "__main__":
    main()
