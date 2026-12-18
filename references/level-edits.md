# Level edits

Changing a city or course in place.

## Problems

| Problem | Description | Status | Difficulty | Use | Section |
|---|---|---|---|---|---|
| Grindable ledges from the city's walls and fences | The city's edges as rails for tricks | solved | hard | [ledges](../layers/ledges/README.md) | [Ledges](#ledges) |

## Ledges

**Use:** [ledges](../layers/ledges/README.md). Apply it; this section only explains it.

The collision file's walls (eight floats each, `CheckColliWallSegment`) don't say what they are: a fence, a house front and the
edge of a block are the same record. The rails come from the drawn city (`BINC1.AFS`, `BINC2.AFS`) at build time. A wall is a rail
when a see-through fence runs along it over at least half its length, or when what is drawn along it ends low: a kerb, a ledge, a
guard rail, a handrail. A house front goes higher, so it is none, and grass and bushes don't count. The rail's top is a line
through the highest points along it; on a slope, the heights come from the ground. A railing that stands free of any wall becomes
a new wall record with its rail. The rails file holds, for each rail, its wall, its top at both ends, and its distance from the
wall's line.

## Walls

A wall record doesn't say what it is: a fence, a house front and the edge of a block are the same. Most of the city's walls reach
the sky and never end. Anything a mod does with the walls (a jump, a climb) meets the same.
