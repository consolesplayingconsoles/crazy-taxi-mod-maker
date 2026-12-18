#!/usr/bin/env python3
"""The quick checks of this repository, without Docker or the Katana SDK R10.1. The pre-commit hook (.githooks/pre-commit) runs it on
what is staged.

    check.py                    everything
    check.py <changed file> ... the same, but the C only of the layers those files change and of the layers that need them

Python: every script parses. Shell: every script parses. Links: every local link of the .md files leads to a file and a heading that exist.
Layers: each is applied, after the ones it needs (the table in layers/README.md), over src/ of the decomp's last commit; clang then reads
the C files they change, and an error the decomp's own file does not have fails the check, as does a call to a function nothing declares.

The decomp is CT_DECOMP: from the environment, hello-world/.env, or a clone beside this repository. It is only read. Standard library only;
the layers need git and clang. This is no build: the compiler and linker of the Katana SDK R10.1 have the last word.
"""
import ast
import io
import os
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLANG = ['clang', '-target', 'i386-unknown-none', '-std=gnu89', '-fsyntax-only', '-ferror-limit=0',
         '-Wno-everything', '-Werror=implicit-function-declaration', '-Werror=declaration-after-statement']
COURSE = 'tools/course/course_draw.h'


def files(end):
    for d, dirs, names in os.walk(ROOT):
        dirs[:] = sorted(x for x in dirs if x not in ('.git', 'build', 'dist', '__pycache__'))
        for n in sorted(names):
            if n.endswith(end):
                yield os.path.relpath(os.path.join(d, n), ROOT)


def read(path):
    with open(os.path.join(ROOT, path), encoding='utf-8') as f:
        return f.read()


def check_python():
    bad = []
    for p in files('.py'):
        try:
            ast.parse(read(p), p)
        except SyntaxError as e:
            bad.append(f'{p}:{e.lineno}: {e.msg}')
    return bad


def check_shell():
    bad = []
    for p in list(files('.sh')) + ['.githooks/pre-commit']:
        r = subprocess.run(['bash', '-n', p], cwd=ROOT, capture_output=True, text=True)
        if r.returncode:
            bad += r.stderr.strip().splitlines()
    return bad


def anchors(text):
    """The headings' anchors, as GitHub makes them."""
    out = {}
    for h in re.findall(r'^#+ +(.+?) *#*$', re.sub(r'^```.*?^```', '', text, flags=re.S | re.M), re.M):
        h = re.sub(r'\[([^\]]*)\]\([^)]*\)', r'\1', h).lower()
        a = re.sub(r'[^\w\- ]', '', h).replace(' ', '-')
        n = out[a] = out.get(a, -1) + 1
        if n:
            out[f'{a}-{n}'] = 0
    return out


def check_links():
    bad = []
    for p in files('.md'):
        text = re.sub(r'`[^`\n]*`', '', re.sub(r'^ *```.*?^ *```', '', read(p), flags=re.S | re.M))
        for link in re.findall(r'\]\(([^)\s]+)\)', text):
            if re.match(r'[a-z]+:', link):
                continue
            to, _, anchor = link.partition('#')
            target = os.path.normpath(os.path.join(os.path.dirname(p), to)) if to else p
            if not os.path.exists(os.path.join(ROOT, target)):
                bad.append(f'{p}: no file for the link {link}')
            elif anchor and target.endswith('.md') and anchor not in anchors(read(target)):
                bad.append(f'{p}: no heading for the link {link}')
    return bad


def needs():
    """{layer: the layers to apply, itself last}, from the table in layers/README.md."""
    table = {}
    for name, need in re.findall(r'^\| \[([\w-]+)\]\([^)]*\) \|[^|]*\| ([^|]*) \|', read('layers/README.md'), re.M):
        table[name] = [x.strip() for x in need.split(',') if x.strip() != 'the decomp'] + [name]
    return table


def decomp():
    path = os.environ.get('CT_DECOMP', '')
    env = os.path.join(ROOT, 'hello-world', '.env')
    if not path and os.path.exists(env):
        for line in open(env, encoding='utf-8'):
            if line.startswith('CT_DECOMP='):
                path = line.split('=', 1)[1].strip().strip('"\'')
    path = os.path.expanduser(os.path.expandvars(path)) if path else os.path.join(os.path.dirname(ROOT), 'crazy-taxi-decomp')
    return path if os.path.isdir(os.path.join(path, 'src')) else None


def clang(tree, path):
    """{a message without its line number: the message}"""
    r = subprocess.run(CLANG + [path], cwd=tree, capture_output=True, text=True)
    return {re.sub(r':\d+:\d+:', ':', m): m for m in r.stderr.splitlines() if 'error:' in m}


def check_layer(name, need, base, tmp):
    tree = os.path.join(tmp, name)
    shutil.copytree(base, tree)
    env = dict(os.environ, GIT_CEILING_DIRECTORIES=os.path.realpath(tmp))
    for v in ('GIT_DIR', 'GIT_WORK_TREE', 'GIT_INDEX_FILE', 'GIT_PREFIX'):      # git sets these for a hook
        env.pop(v, None)
    changed = set()
    for x in need:
        patch = os.path.join(ROOT, 'layers', x, 'layer.patch')
        if not os.path.exists(patch):
            return [f'{name}: no layers/{x}/layer.patch']
        r = subprocess.run(['git', 'apply', '--whitespace=nowarn', '--include=src/*', patch], cwd=tree, env=env, capture_output=True, text=True)
        if r.returncode:
            return [f'{name}: {x} does not apply: {r.stderr.strip()}']
        with open(patch, encoding='utf-8') as f:
            changed.update(re.findall(r'^\+\+\+ b/(src/\S+\.c)', f.read(), re.M))
    bad = []
    for p in sorted(changed):
        new = clang(tree, p)
        if new and os.path.exists(os.path.join(base, p)):
            new = {k: m for k, m in new.items() if k not in clang(base, p)}
        bad += [f'{name}: {m}' for m in new.values()]
    return bad


def check_layers(names, table):
    for tool in ('git', 'clang'):
        if not shutil.which(tool):
            return [f'{tool} is not installed']
    source = decomp()
    if not source:
        return ['no Crazy Taxi decomp: set CT_DECOMP to your clone']
    with tempfile.TemporaryDirectory() as tmp:
        base = os.path.join(tmp, 'decomp')
        env = {k: v for k, v in os.environ.items() if not k.startswith('GIT_')}
        r = subprocess.run(['git', '-C', source, 'archive', 'HEAD', 'src'], env=env, capture_output=True)
        if r.returncode:
            return [f'the decomp: {r.stderr.decode().strip()}']
        tarfile.open(fileobj=io.BytesIO(r.stdout)).extractall(base)
        with ThreadPoolExecutor(os.cpu_count() or 4) as pool:
            return [b for bad in pool.map(lambda n: check_layer(n, table[n], base, tmp), names) for b in bad]


def check_course():
    if not shutil.which('clang'):
        return ['clang is not installed']
    with tempfile.TemporaryDirectory() as tmp:
        with open(os.path.join(tmp, 'course.c'), 'w') as f:
            f.write(f'#define COURSE_MODEL 0x0CB50000\n#include "{os.path.join(ROOT, COURSE)}"\n')
        return list(clang(tmp, 'course.c').values())


def main():
    changed = sys.argv[1:]
    table = needs()
    missing = [f'layers/{x}: not in the table in layers/README.md' for x in sorted(os.listdir(os.path.join(ROOT, 'layers')))
               if x not in table and os.path.isdir(os.path.join(ROOT, 'layers', x))]
    hit = {p.split('/')[1] for p in changed if re.match(r'layers/[^/]+/layer\.patch$', p)}
    names = sorted(table) if not changed or 'layers/README.md' in changed else [n for n in sorted(table) if hit & set(table[n])]
    steps = [('Python', check_python), ('shell', check_shell), ('links', check_links)]
    if missing or names:
        steps.append((f'layers ({len(names)})', lambda: missing or check_layers(names, table)))
    if not changed or COURSE in changed:
        steps.append((COURSE, check_course))
    failed = False
    for what, step in steps:
        bad = step()
        print(f'{"FAILED" if bad else "ok":7}{what}', flush=True)
        for b in bad:
            print('       ' + b)
        failed |= bool(bad)
    return failed


if __name__ == '__main__':
    sys.exit(main())
