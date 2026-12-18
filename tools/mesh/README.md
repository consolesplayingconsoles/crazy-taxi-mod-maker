# mesh

Reduces a mesh to a triangle budget at build time, by edge collapse with quadric error. Every vertex that stays keeps its place and
its texture coordinates, no triangle is turned over, and the border stays where it is, so the seams between textures hold.
Explained in [maps.md](../../references/maps.md) and [models.md](../../references/models.md).
