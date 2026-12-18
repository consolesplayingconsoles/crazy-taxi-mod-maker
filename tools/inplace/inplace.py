#!/usr/bin/env python3
"""The in-place build of a mod written as layers over the Crazy Taxi decomp: the original 1ST_READ.BIN kept, the mod's own code
in the executable's filler, and the game's code reaching it through the words its layers change.

    inplace.py sites <decomp> <out dir> <hand list> <mod source>... -- <layer.patch>...
    inplace.py patch <decomp> <out dir> <patched 1ST_READ.BIN>

`sites` reads what the layers change in each game function and finds it in the original machine code:
  - a call swapped for a mod function: the call's pool word now holds the mod function;
  - an address swapped for a mod global: the pool word holds the global;
  - a read of the car swapped for `carView` (the car-view layer's): inplaceSync() writes carView into the pool word;
  - a number swapped for another number: the pool word holds the new one; for a mod global: inplaceSync() writes it.
Every swapped name or number must be every use of it in the function, and every pool word found must be read by that function alone
(or by others whose same read is swapped the same way): otherwise the function goes in the hand list. A change it cannot read (a
removed call, a new `if`, new data) must be in the hand list, as `hand <function>` with the entries that do it; one that is in
neither stops the build. It writes <out dir>/inplace.c (inplaceSync, and inplaceSwitch for the hand list's switches), <out dir>/
defines.sub (the game's names for the mod's link) and <out dir>/sites.json. `patch` then writes the executable: the bytes, the words (the
mod's symbols from mod.map) and the mod (mod.elf) in the filler, each checked first.

Between the two, the mod is built in <out dir>: the mod's sources and inplace.c, each compiled with the Katana SDK R10.1's shc.exe as the decomp
compiles its C, its sections named P, C, D and B; then the Katana SDK R10.1's lnk.exe with `-subcommand=mod.sub`, a file of these lines:
  elf
  start P,C,D,B(0C014000)
  output mod.elf
  print mod.map
  (the lines of defines.sub)
  input <each>.obj
  exit
An undefined name is only a warning there: look for UNDEFINED in what it prints, and stop.

The mod calls inplaceSync() each time carView or one of its numbers has changed, before the game reads them, and inplaceSwitch() each time a
switch's flag has.

Hand list entries (# starts a comment; the rest of an entry's line is what it is for):
  hand <function or file>              its changes are all done by the entries below
  patch <address> <old hex> <new hex>  bytes
  word <address> <old word> <symbol>[+-offset]   a word made the address of a mod symbol
  car <address> <offset>               a pool word holding the car (+offset) that inplaceSync points at carView (+offset)
  switch <address> <old hex> <new hex> <flag>   code inplaceSwitch() makes <new> while the mod's int <flag> is set
"""
import difflib
import json
import os
import re
import struct
import sys

BASE = 0x0C010000
TAXI, TAXI_SIZE = 0x0C1790CC, 0x1A0                  # Car_Data, the player's car; carView is it or the stand-in (same size)
CAVE = (0x0C014000, 0x0C020000, bytes.fromhex('fdfffdfffdfffdff'))   # the executable's filler, nothing uses it in play
ICI = 'syCacheICI_P2_'                               # the SDK's instruction cache invalidate, run from its uncached address
DEF = re.compile(r'^[A-Za-z_][\w \t\*]*?\b(\w+)\s*\(([^;{]*)\)\s*$')
KEYWORDS = {'if', 'while', 'for', 'switch', 'return', 'sizeof', 'else', 'do', 'goto'}
TOKEN = re.compile(r'\d+\.\d*(?:e[+-]?\d+)?f|\d+e[+-]?\d+f|0x[0-9A-Fa-f]+|\w+|\S')


def die(msg):
    sys.exit('[ERROR] ' + msg)


def strip_comments(s):
    return re.sub(r'/\*.*?\*/', lambda m: '\n' * m.group(0).count('\n') or ' ', s, flags=re.S)


class Line(str):
    """A removed line and its line number in the file the patch was made against."""
    def __new__(cls, text, no):
        o = str.__new__(cls, text)
        o.no = no
        return o


def fval(tok):
    return struct.unpack('<f', struct.pack('<f', float(tok.rstrip('f'))))[0]


def is_float(tok):
    return re.match(r'^(\d+\.\d*(e[+-]?\d+)?|\d+e[+-]?\d+)f$', tok) is not None


def is_hex(tok):
    return re.match(r'^0x[0-9A-Fa-f]+$', tok) is not None


class Game:
    def __init__(self, decomp):
        self.exe = open(os.path.join(decomp, '1ST_READ.BIN'), 'rb').read()
        self.funcs, self.names = {}, {}
        for path, a_col, n_col in (('functions.txt', 1, 3), ('globals.txt', 0, 1), ('symbols.txt', 0, 1)):
            for line in open(os.path.join(decomp, path), errors='replace'):
                p = line.split()
                if line.startswith('#') or len(p) <= n_col or (path == 'functions.txt' and p[0] != 'F'):
                    continue
                try:
                    a = int(p[a_col], 16)
                except ValueError:
                    continue
                if not re.match(r'^[A-Za-z_]\w*$', p[n_col]):
                    continue
                self.names.setdefault(p[n_col], a)
                if path == 'functions.txt':
                    self.funcs.setdefault(p[n_col], (a, int(p[2])))
        self.loads_by_fn, self.readers = {}, {}
        for fn, (a, n) in self.funcs.items():
            loads = self.scan(a, n)
            self.loads_by_fn[fn] = loads
            for t in loads:
                self.readers.setdefault(t, set()).add(fn)

    def u16(self, a):
        return struct.unpack_from('<H', self.exe, a - BASE)[0]

    def u32(self, a):
        return struct.unpack_from('<I', self.exe, a - BASE)[0]

    def bytes_at(self, a, n):
        return self.exe[a - BASE:a - BASE + n]

    def scan(self, a, n):
        """{pool address: [pc, ...]}: the words the function loads pc-relative (mov.l, mova)."""
        out = {}
        for pc in range(a, a + n, 2):
            if not BASE <= pc < BASE + len(self.exe) - 1:
                continue
            w = self.u16(pc)
            if w >> 12 == 0xD or w >> 8 == 0xC7:
                t = (pc & ~3) + 4 + (w & 0xFF) * 4
                if BASE <= t < BASE + len(self.exe) - 3:
                    out.setdefault(t, []).append(pc)
        return out

    def bsr_to(self, fn, target):
        a, n = self.funcs[fn]
        hits = []
        for pc in range(a, a + n, 2):
            w = self.u16(pc)
            if w >> 12 == 0xB:
                d = w & 0xFFF
                d = d - 0x1000 if d & 0x800 else d
                if pc + 4 + 2 * d == target:
                    hits.append(pc)
        return hits


def mod_names(paths):
    """The names the mod's sources define at top level (functions and globals), which the game's changed C may name."""
    out = set()
    for p in paths:
        t = strip_comments(open(p, errors='replace').read())
        depth = 0
        for line in t.split('\n'):
            if depth == 0:
                m = DEF.match(line)
                if m and m.group(1) not in KEYWORDS:
                    out.add(m.group(1))
                m = re.match(r'^(?!extern\b|typedef\b|static\b|#)(?:const\s+)?(?:unsigned\s+|signed\s+)?\w+[\s\*]+(\w+)\s*(?:\[[^\]]*\])*\s*(?:=|;|,)', line)
                if m:
                    out.add(m.group(1))
                    out.update(re.findall(r',\s*\**\s*(\w+)\s*(?:\[[^\]]*\])*\s*=', line))
            depth += line.count('{') - line.count('}')
    return out


def hunks(patch):
    """(file, [(new line, removed lines, added lines), ...]) for each changed (not new) file of a patch: each run of removed and
    added lines, with its first line's number in the file as the patch leaves it."""
    text = open(patch, errors='replace').read()
    for part in re.split(r'^diff --git ', text, flags=re.M)[1:]:
        name = part.split()[0][2:]
        head = part.split('\n@@', 1)[0]
        if 'new file mode' in head or 'deleted file mode' in head:
            continue
        blocks = []
        for h in re.split(r'^(?=@@ )', part, flags=re.M)[1:]:
            lines = h.split('\n')
            m = re.match(r'^@@ -(\d+)(?:,\d+)? \+(\d+)', lines[0])
            old, new = int(m.group(1)), int(m.group(2))
            rem, add, at = [], [], None
            for l in lines[1:]:
                if l.startswith('\\'):
                    continue
                tag, body = (l[:1], l[1:]) if l else (' ', '')
                if tag == ' ':
                    if rem or add:
                        blocks.append((at, rem, add))
                        rem, add, at = [], [], None
                    old += 1
                    new += 1
                    continue
                if at is None:
                    at = new
                if tag == '-':
                    rem.append(Line(body, old))
                    old += 1
                elif tag == '+':
                    add.append(body)
                    new += 1
            if rem or add:
                blocks.append((at, rem, add))
        yield name, blocks


def spans(text):
    """[(first line, last line, name)] of the functions defined in a C file (1-based lines)."""
    lines = strip_comments(text).split('\n')
    out = []
    i = 0
    while i < len(lines):
        d = DEF.match(lines[i])
        if d and d.group(1) not in KEYWORDS:
            k = i
            while k < len(lines) and '{' not in lines[k]:
                if ';' in lines[k]:
                    break
                k += 1
            if k < len(lines) and '{' in lines[k] and ';' not in lines[k].split('{')[0]:
                depth = 0
                for e in range(k, len(lines)):
                    depth += lines[e].count('{') - lines[e].count('}')
                    if depth == 0:
                        break
                out.append((i + 1, e + 1, d.group(1)))
                i = e
        i += 1
    return out


def function_at(spans_, line):
    for a, b, n in spans_:
        if a <= line <= b:
            return n
    return None


def declaration_only(lines):
    for l in lines:
        s = strip_comments(l).strip()
        proto = re.match(r'^(?:\w+[\s\*]+)+(\w+)\s*\([^;{]*\)\s*;$', s)     # a type, then the name: a call is not one
        if s and not (s.startswith('extern ') or (proto and s.split()[0] not in KEYWORDS)):
            return False
    return True


def norm(s):
    """A line's tokens to compare: comments, int casts and the parentheses around one name gone; a read through a
    constant address is DEREF_<address>, through carView + offset DEREFCAR_<offset>."""
    s = strip_comments(s)
    s = re.sub(r'\*\s*\(\s*(?:unsigned\s+)?\w+\s*\*\s*\)\s*\(\s*\(\s*int\s*\)\s*carView\s*\+\s*(0x[0-9A-Fa-f]+)\s*\)', r'DEREFCAR_\1', s)
    s = re.sub(r'\*\s*\(\s*(?:unsigned\s+)?\w+\s*\*\s*\)\s*(0x[0-9A-Fa-f]+)', r'DEREF_\1', s)
    s = re.sub(r'\(\s*(?:unsigned\s+)?int\s*\)\s*', '', s)
    return [t for t in TOKEN.findall(s) if t not in ('(', ')')]


def explain(rem, add, mods, game):
    """[(kind, a, b)] that turn the removed line into the added one, or None when it is something else."""
    r, a = norm(rem), norm(add)
    out = []
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, r, a, autojunk=False).get_opcodes():
        if op == 'equal':
            continue
        rr, aa = r[i1:i2], a[j1:j2]
        if op != 'replace':
            return None
        if len(rr) == 1 and len(aa) == 1 and rr[0] in game.funcs and aa[0] in mods:
            out.append(('call', rr[0], aa[0]))
        elif len(rr) == 1 and is_hex(rr[0]) and aa and aa[0] == 'carView' and (len(aa) == 1 or (len(aa) == 3 and aa[1] == '+' and is_hex(aa[2]))):
            off = int(aa[2], 16) if len(aa) == 3 else 0
            c = int(rr[0], 16) | 0x0C000000
            if c - TAXI != off:
                return None
            out.append(('car', c, off))
        elif len(rr) == 1 and rr[0].startswith('DEREF_') and len(aa) == 1 and aa[0].startswith('DEREFCAR_'):
            off, c = int(aa[0][9:], 16), int(rr[0][6:], 16) | 0x0C000000
            if c - TAXI != off:
                return None
            out.append(('car', c, off))
        elif len(rr) == 1 and (is_hex(rr[0]) or rr[0].startswith('DEREF_')) and len(aa) == 1 and aa[0] in mods:
            out.append(('addr', int(rr[0].replace('DEREF_', ''), 16) | 0x0C000000, aa[0]))
        elif rr and is_float(rr[-1]) and rr[:-1] in ([], ['-']) and len(aa) == 1 and (aa[0] in mods or is_float(aa[0])):
            v = fval(rr[-1]) * (-1 if rr[:-1] else 1)
            if aa[0] in mods:
                out.append(('fvar', v, aa[0]))
            else:
                out.append(('fnum', v, fval(aa[0])))
        else:
            return None
    return out


def function_text(decomp_src, fn):
    """The function's C in the decomp (the original's): (file, body)."""
    for f in sorted(os.listdir(decomp_src)):
        if not f.endswith('.c'):
            continue
        t = strip_comments(open(os.path.join(decomp_src, f), errors='replace').read())
        for m in re.finditer(r'^[A-Za-z_][\w \t\*]*?\b%s\s*\([^;{]*\)\s*\{' % re.escape(fn), t, re.M):
            i, depth = m.end() - 1, 0
            for j in range(i, len(t)):
                depth += {'{': 1, '}': -1}.get(t[j], 0)
                if depth == 0:
                    return f, t[m.start():j + 1], t.count('\n', 0, m.start()) + 1
    return None, None, 0


def count_uses(body, kind, x):
    toks = norm(body)
    if kind == 'call':
        return sum(1 for i, t in enumerate(toks) if t == x)
    if kind in ('car', 'addr'):
        return sum(1 for t in toks if (is_hex(t) or t.startswith('DEREF_')) and int(t.replace('DEREF_', ''), 16) | 0x0C000000 == x)
    n = 0
    for i, t in enumerate(toks):
        if is_float(t):
            neg = i > 0 and toks[i - 1] == '-' and (i < 2 or toks[i - 2] in ('=', '+', '-', '*', '/', ',', 'return'))
            if (-fval(t) if neg else fval(t)) == x:
                n += 1
    return n


def taxi_literals(body):
    toks = norm(body)
    return [int(t.replace('DEREF_', ''), 16) | 0x0C000000 for t in toks if (is_hex(t) or t.startswith('DEREF_'))
            and TAXI <= int(t.replace('DEREF_', ''), 16) | 0x0C000000 < TAXI + TAXI_SIZE]


def blocks_of(fn, body, first, kind, x, removed, game):
    """(blocks of the swapped uses, blocks of the others, block of a pc): a block is the code from one of the generated C's
    L_C<address> labels to the next, so a use's pool word is the one loaded in its block."""
    lines = body.split('\n')
    labels = {}
    for i, l in enumerate(lines):
        m = re.match(r'^\s*L_(C[0-9A-Fa-f]{6}):;', l)
        if m:
            labels[i] = int(m.group(1), 16)
    if not labels:
        die('%s: only some uses of %r are swapped and its C has no labels to tell them apart (hand list)' % (fn, x))
    start = game.funcs[fn][0]
    starts = sorted(set(labels.values()) | {start})
    label_at = lambda i: labels[max(j for j in labels if j <= i)] if any(j <= i for j in labels) else start
    use = [i for i, l in enumerate(lines) if count_uses(l, kind, x)]
    taken = []
    for r in removed:
        s = strip_comments(r).strip()
        same = [i for i in use if i not in taken and strip_comments(lines[i]).strip() == s]
        i = min(same, key=lambda i: abs(first + i - r.no)) if same else None     # of equal lines, the one at the hunk's place
        if i is None:
            die('%s: the swapped line is not in its C: %s' % (fn, s))
        taken.append(i)
    mine = {label_at(i) for i in taken}
    others = {label_at(i) for i in use if i not in taken}
    if mine & others:
        die('%s: a block has a swapped and a kept use of %r (hand list)' % (fn, x))
    return mine, others, lambda pc: max(b for b in starts if b <= pc)


def pick(fn, loads, pools, some, x):
    """The pool words of the swapped uses: all of them when every use is swapped, else those loaded in the swapped uses' blocks
    alone (and every such block loads one)."""
    if some is None:
        return pools
    mine, others, block = some
    out, seen = [], set()
    for t in pools:
        bs = {block(pc) for pc in loads[t]}
        if bs <= mine:
            out.append(t)
            seen |= bs
        elif not bs <= others:
            die('%s: pool word %08X of %r is loaded for swapped and kept uses (hand list)' % (fn, t, x))
    if mine - seen:
        die('%s: no pool word of %r is loaded in block %s (hand list)' % (fn, x, ', '.join('%08X' % b for b in sorted(mine - seen))))
    return out


def read_hand(path):
    hand, entries = set(), []
    for n, line in enumerate(open(path), 1):
        s = line.split('#')[0].split()
        why = line.split('#', 1)[1].strip() if '#' in line else ''
        if not s:
            continue
        k = s[0]
        where = '%s:%d' % (os.path.basename(path), n)
        if k == 'hand' and len(s) == 2:
            hand.add(s[1])
        elif k == 'patch' and len(s) == 4:
            entries.append({'kind': 'bytes', 'at': int(s[1], 16), 'old': s[2], 'new': s[3], 'why': why or where})
        elif k == 'word' and len(s) == 4:
            m = re.match(r'^(\w+)([+-](?:0x[0-9A-Fa-f]+|\d+))?$', s[3]) or die('%s: bad symbol %s' % (where, s[3]))
            entries.append({'kind': 'word', 'at': int(s[1], 16), 'old': int(s[2], 16), 'sym': m.group(1),
                            'add': int(m.group(2), 0) if m.group(2) else 0, 'why': why or where})
        elif k == 'car' and len(s) == 3:
            entries.append({'kind': 'car', 'at': int(s[1], 16), 'off': int(s[2], 0), 'why': why or where})
        elif k == 'switch' and len(s) == 5:
            entries.append({'kind': 'switch', 'at': int(s[1], 16), 'old': s[2], 'new': s[3], 'flag': s[4], 'why': why or where})
        else:
            die('%s: not an entry: %s' % (where, line.strip()))
    return hand, entries


def sites(decomp, out, hand_path, sources, patches):
    game = Game(decomp)
    mods = mod_names(sources)
    hand, entries = read_hand(hand_path)
    mod_files = {os.path.basename(p) for p in sources}
    found = {}                                       # function -> [(kind, a, b)]
    problems = []
    import shutil
    import subprocess
    import tempfile
    work = tempfile.mkdtemp(prefix='inplace-')        # the game's src/ as each layer leaves it: where a change's function is
    shutil.copytree(os.path.join(decomp, 'src'), os.path.join(work, 'src'))
    for patch in patches:
        r = subprocess.run(['git', 'apply', '--whitespace=nowarn', '--include=src/*', os.path.abspath(patch)], cwd=work,
                           env=dict(os.environ, GIT_CEILING_DIRECTORIES=os.path.dirname(work)), capture_output=True, text=True)
        if r.returncode:
            shutil.rmtree(work)
            die('%s does not apply over the layers before it: %s' % (patch, r.stderr.strip()))
        for name, blocks in hunks(patch):
            if not (name.startswith('src/') and name.endswith('.c')) or os.path.basename(name) in mod_files:
                continue
            sp = spans(open(os.path.join(work, name), errors='replace').read())
            for at, rem, add in blocks:
                fn = function_at(sp, at)
                owner = fn or os.path.basename(name)
                if owner in hand or os.path.basename(name) in hand:
                    continue
                rem = [l for l in rem if strip_comments(l).strip()]
                add = [l for l in add if strip_comments(l).strip()]
                if not rem and declaration_only(add):
                    continue
                # `return X(...);` made `Y(...); return 0;`: the call swapped (the function's value is then Y's r0; the
                # layer's 0 is for C, which cannot return a void function's value)
                if (len(add) == len(rem) + 1 and rem and strip_comments(add[-1]).strip() == 'return 0;'
                        and strip_comments(rem[-1]).strip().startswith('return ')):
                    add = add[:-1]
                    rem = rem[:-1] + [Line(rem[-1].replace('return ', '', 1), rem[-1].no)]
                if len(rem) != len(add):
                    problems.append('%s (%s): lines removed or added' % (owner, name))
                    continue
                for r, a in zip(rem, add):
                    e = explain(r, a, mods, game)
                    if e is None:
                        problems.append('%s (%s): %s -> %s' % (owner, name, r.strip()[:80], strip_comments(a).strip()[:80]))
                    elif fn is None or fn not in game.funcs:
                        problems.append('%s (%s): not in a function of functions.txt' % (owner, name))
                    else:
                        found.setdefault(fn, []).extend(x + (r,) for x in e)
    shutil.rmtree(work)
    if problems:
        die('changes that are neither read here nor in %s:\n  ' % os.path.basename(hand_path) + '\n  '.join(problems))

    car_fns = {fn for fn, ch in found.items() if any(c[0] == 'car' for c in ch)}
    src = os.path.join(decomp, 'src')
    for fn in sorted(found):
        ch = found[fn]
        _, body, first = function_text(src, fn)
        if body is None:
            die('%s: no C for it in %s' % (fn, src))
        a, n = game.funcs[fn]
        loads = game.loads_by_fn[fn]
        swapped = {}
        for k, x, y, r in ch:
            swapped.setdefault((k, x), []).append((y, r))
        for (k, x), yrs in sorted(swapped.items(), key=str):
            if k == 'car':
                continue
            ys = [y for y, _ in yrs]
            if len(set(ys)) != 1:
                die('%s: %s %s made %s: one pool word cannot be all of them' % (fn, k, x, sorted(set(map(str, ys)))))
            kind = 'call' if k == 'call' else 'addr' if k == 'addr' else 'float'
            uses = count_uses(body, kind, x)
            some = None                              # the blocks of the swapped uses, when not every use is swapped
            if uses != len(ys):
                if k == 'call':
                    die('%s: %d of its %d calls of %s are swapped: the rest would change too (hand list)' % (fn, len(ys), uses, x))
                some = blocks_of(fn, body, first, kind, x, [r for _, r in yrs], game)
            y = ys[0]
            if k == 'call':
                target = game.funcs[x][0]
                pools = [t for t in loads if game.u32(t) == target]
                if game.bsr_to(fn, target) or not pools:
                    die('%s: its calls of %s are not all through a pool word (hand list)' % (fn, x))
                for t in pools:
                    entries.append({'kind': 'word', 'at': t, 'old': target, 'sym': y, 'add': 0, 'why': '%s: %s -> %s' % (fn, x, y)})
            elif k == 'addr':
                pools = pick(fn, loads, [t for t in loads if game.u32(t) == x], some, x)
                add = 0
                if not pools:
                    near = sorted((t for t in loads if 0 < x - game.u32(t) < 0x80), key=lambda t: x - game.u32(t))
                    if not near:
                        die('%s: no pool word for %08X' % (fn, x))
                    pools, add = near[:1], game.u32(near[0]) - x
                for t in pools:
                    entries.append({'kind': 'word', 'at': t, 'old': game.u32(t), 'sym': y, 'add': add,
                                    'why': '%s: %08X -> %s%s' % (fn, x, y, ' %+d' % add if add else '')})
            else:
                pools = pick(fn, loads, [t for t in loads if struct.unpack('<f', struct.pack('<I', game.u32(t)))[0] == x], some, x)
                if not pools:
                    die('%s: no pool word holds %r' % (fn, x))
                for t in pools:
                    if k == 'fvar':
                        entries.append({'kind': 'fvar', 'at': t, 'old': x, 'var': y, 'why': '%s: %r -> %s' % (fn, x, y)})
                    else:
                        entries.append({'kind': 'bytes', 'at': t, 'old': struct.pack('<f', x).hex(), 'new': struct.pack('<f', y).hex(),
                                        'why': '%s: %r -> %r' % (fn, x, y)})
        if fn in car_fns:
            lits = taxi_literals(body)
            done = [c[1] for c in ch if c[0] == 'car']
            if sorted(lits) != sorted(done):
                die('%s: its car reads %s are not all swapped for carView (%s are)' % (fn, ['%08X' % v for v in lits], ['%08X' % v for v in done]))
            pools = [t for t in loads if TAXI <= game.u32(t) < TAXI + TAXI_SIZE]
            if not pools:
                die('%s: no pool word holds the car' % fn)
            for t in pools:
                entries.append({'kind': 'car', 'at': t, 'off': game.u32(t) - TAXI, 'why': '%s: the car -> carView' % fn})

    # Every pool word changed is read by its own function alone, or by functions whose read of it is swapped the same way.
    by_at = {}
    for e in entries:
        by_at.setdefault(e['at'], []).append(e)
    for at, es in sorted(by_at.items()):
        kinds = {(e['kind'], e.get('sym'), e.get('add'), e.get('off'), e.get('var'), e.get('new')) for e in es}
        if len(kinds) != 1:
            die('%08X is changed in two ways: %s' % (at, '; '.join(e['why'] for e in es)))
        if es[0]['kind'] == 'switch':
            continue
        readers = game.readers.get(at, set())
        mine = {e['why'].split(':')[0] for e in es}
        if es[0]['kind'] == 'car':
            mine |= car_fns
        if es[0]['why'].split(':')[0] in game.funcs and readers - mine:
            die('%08X (%s) is read by %s too' % (at, es[0]['why'], ', '.join(sorted(readers - mine))))
    entries = [es[0] for _, es in sorted(by_at.items())]

    # The original's bytes are what each entry expects.
    for e in entries:
        at = e['at']
        if e['kind'] in ('bytes', 'switch'):
            if game.bytes_at(at, len(e['old']) // 2).hex() != e['old'].lower():
                die('%s: expected %s at %08X, found %s' % (e['why'], e['old'], at, game.bytes_at(at, len(e['old']) // 2).hex()))
            if len(e['new']) != len(e['old']):
                die('%s: %s and %s are not the same size' % (e['why'], e['old'], e['new']))
        elif e['kind'] == 'word':
            if game.u32(at) != e['old']:
                die('%s: expected %08X at %08X, found %08X' % (e['why'], e['old'], at, game.u32(at)))
        elif e['kind'] == 'car':
            if game.u32(at) != TAXI + e['off']:
                die('%s: expected the car +%#x at %08X, found %08X' % (e['why'], e['off'], at, game.u32(at)))

    os.makedirs(out, exist_ok=True)
    write_c(out, entries, game)
    with open(os.path.join(out, 'defines.sub'), 'w') as f:
        for n, a in sorted(game.names.items()):
            if n not in mods:
                f.write('define _%s(%08X)\n' % (n, a))
    json.dump(entries, open(os.path.join(out, 'sites.json'), 'w'), indent=1)
    counts = {}
    for e in entries:
        counts[e['kind']] = counts.get(e['kind'], 0) + 1
        print('%-6s %08X  %s' % (e['kind'], e['at'], e['why']))
    print('sites: %s' % ', '.join('%d %s' % (v, k) for k, v in sorted(counts.items())))


def write_c(out, entries, game):
    cars = [e for e in entries if e['kind'] == 'car']
    fvars = [e for e in entries if e['kind'] == 'fvar']
    switches = [e for e in entries if e['kind'] == 'switch']
    L = ['/* Written by inplace.py (sites.json): the pool words that follow the mod\'s values, and the code its switches set. */', '']
    if cars:
        L.append('extern unsigned char *carView;')
    for v in sorted({e['var'] for e in fvars}):
        L.append('extern float %s;' % v)
    for v in sorted({e['flag'] for e in switches}):
        L.append('extern int %s;' % v)
    L += ['', 'void inplaceSync(void)', '{']
    for e in cars:
        L.append('    *(unsigned int *)0x%08X = (unsigned int)carView + 0x%X;     /* %s */' % (e['at'], e['off'], e['why']))
    for e in fvars:
        L.append('    *(float *)0x%08X = %s;     /* %s */' % (e['at'], e['var'], e['why']))
    L += ['}', '']
    L += ['void inplaceSwitch(void)', '{']
    for flag in sorted({e['flag'] for e in switches}):
        L.append('    if (%s) {' % flag)
        for e in [e for e in switches if e['flag'] == flag]:
            L += ['        *(volatile unsigned short *)0x%08X = 0x%s;     /* %s */' % (0xA0000000 | (e['at'] + 2 * i) & 0x1FFFFFFF, h, e['why'])
                  for i, h in enumerate(halves(e['new']))]
        L.append('    } else {')
        for e in [e for e in switches if e['flag'] == flag]:
            L += ['        *(volatile unsigned short *)0x%08X = 0x%s;' % (0xA0000000 | (e['at'] + 2 * i) & 0x1FFFFFFF, h)
                  for i, h in enumerate(halves(e['old']))]
        L.append('    }')
    if switches:
        ici = game.funcs.get(ICI) or die('no %s in functions.txt' % ICI)
        L.append('    ((void (*)(void))0x%08X)();     /* %s, from its uncached address: the code above is fetched anew */'
                 % (0xA0000000 | ici[0] & 0x1FFFFFFF, ICI))
    L += ['}', '']
    open(os.path.join(out, 'inplace.c'), 'w').write('\n'.join(L))


def halves(h):
    b = bytes.fromhex(h)
    if len(b) % 2:
        die('switch bytes %s: not whole instructions' % h)
    return ['%04X' % struct.unpack_from('<H', b, i)[0] for i in range(0, len(b), 2)]


def segments(elf):
    phoff, = struct.unpack_from('<I', elf, 0x1C)
    phentsize, phnum = struct.unpack_from('<HH', elf, 0x2A)
    out = []
    for i in range(phnum):
        kind, off, vaddr, _, filesz, memsz = struct.unpack_from('<6I', elf, phoff + i * phentsize)
        if kind == 1 and memsz:
            out.append((vaddr, elf[off:off + filesz], memsz))
    return out


def patch(decomp, out, dest):
    data = bytearray(open(os.path.join(decomp, '1ST_READ.BIN'), 'rb').read())
    entries = json.load(open(os.path.join(out, 'sites.json')))
    names = open(os.path.join(out, 'mod.map'), errors='replace').read()

    def symbol(s):
        m = re.search(r'\b_%s\s+H\'([0-9A-Fa-f]{8})' % re.escape(s), names) or die('no _%s in mod.map' % s)
        return int(m.group(1), 16)

    at, end, start = CAVE
    if bytes(data[at - BASE:at - BASE + len(start)]) != start:
        die('%08X is not the filler' % at)
    data[at - BASE:end - BASE] = bytes(end - at)
    top = at
    for addr, blob, memsz in segments(open(os.path.join(out, 'mod.elf'), 'rb').read()):
        if not (at <= addr and addr + memsz <= end):
            die('mod bytes at %08X-%08X are outside the filler %08X-%08X' % (addr, addr + memsz, at, end))
        data[addr - BASE:addr - BASE + len(blob)] = blob
        top = max(top, addr + memsz)
    print('mod: %d bytes at %08X (%d of the filler left)' % (top - at, at, end - top))
    for e in entries:
        a = e['at'] - BASE
        if e['kind'] in ('bytes', 'switch'):
            old = bytes.fromhex(e['old'])
            if bytes(data[a:a + len(old)]) != old:
                die('%s: expected %s at %08X' % (e['why'], e['old'], e['at']))
            if e['kind'] == 'bytes':
                data[a:a + len(old)] = bytes.fromhex(e['new'])
        elif e['kind'] == 'word':
            if struct.unpack_from('<I', data, a)[0] != e['old']:
                die('%s: expected %08X at %08X' % (e['why'], e['old'], e['at']))
            struct.pack_into('<I', data, a, symbol(e['sym']) + e['add'])
    for v in {e['var'] for e in entries if e['kind'] == 'fvar'} | {e['flag'] for e in entries if e['kind'] == 'switch'} | {'inplaceSync', 'inplaceSwitch'} | ({'carView'} if any(e['kind'] == 'car' for e in entries) else set()):
        symbol(v)
    open(dest, 'wb').write(data)
    print('%s: %d bytes, %d sites' % (dest, len(data), len(entries)))


def main():
    a = sys.argv[1:]
    if a[:1] == ['sites'] and '--' in a and len(a) > 4:
        i = a.index('--')
        sites(a[1], a[2], a[3], a[4:i], a[i + 1:])
    elif a[:1] == ['patch'] and len(a) == 4:
        patch(a[1], a[2], a[3])
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main()
