"""Rebuild references/index.md from the problem tables of the references, in the order below. Standard library only.

    collect_problems.py <references folder>
"""
import os, re, sys
R = sys.argv[1]
order = ['game','building','player','walking','controls','fares','vehicles','menus','hud','audio','textures','models','assets-on-disc',
         'maps','course-setup','level-edits','rules','multiplayer','crowd','borrowed-mechanics','debugging']
rows = []
for k in order:
    t = open(os.path.join(R, k + '.md')).read()
    m = re.search(r'## Problems\n\n\| Problem.*?\n\|---.*?\n((?:\|.*\n)+)', t)
    for line in m.group(1).splitlines():
        c = [x.strip() for x in line.strip('|').split('|')]
        rows.append('| %s | %s | %s | %s | %s | [%s.md](%s.md) |' % (c[0], c[1], c[2], c[3], c[4], k, k))
p = os.path.join(R, 'index.md'); s = open(p).read()
head, rest = s.split('|---|---|---|---|---|---|\n', 1)
tail = rest[rest.index('\n\nStatus:'):]
open(p, 'w').write(head + '|---|---|---|---|---|---|\n' + '\n'.join(rows) + tail)
print(len(rows), 'rows')
