# Maps

A course in place of the city.

## Problems

| Problem | Description | Status | Difficulty | Use | Section |
|---|---|---|---|---|---|
| A map from another game | Another game's level as the course | known path | hard |  | [From other games](#from-other-games) |
| A map from a heightmap | A terrain from a height image | solved | medium | [course](../tools/course/README.md) | [Heightmaps](#heightmaps) |
| A map built at build time (open data) | A course made from public map data | known path | hard |  | [Real-world maps](#real-world-maps) |
| A level from scratch | A course of the mod's own design | solved | hard | [course](../tools/course/README.md) | [From scratch](#from-scratch) |
| Indoors | Rooms with ceilings | known path | hard |  | [Indoors](#indoors) |
| Cliffs on a brought map | Steep ground that traps the car, and getting it out | known path | hard |  | [Cliffs](#cliffs) |
| Walls on a brought map | Walls that hold the car and the camera, indoors as well as out | known path | hard |  | [Walls](#walls) |
| Doors on a brought map | Its doors replaced by their frames, so the way stays open | known path | medium |  | [Doors](#doors) |
| Portals that stream in areas | Portal lines that move the player between areas | open | hard |  | [What failed](#what-failed) |

## From other games

A brought map replaces the city in a mode's collision file (`COLDC*.BIN`), written at build time in the game's own layout: read
at 0CB40000, absolute pointers, the grids' arrays at their fixed places, and the file keeping its length. It holds:

- **The ground:** the surfaces and their grid cells.
- **The walls:** what holds the car.
- **The model** the layer draws: tiles of one record per texture. The tiles near the camera are drawn, the sky is drawn at the
  camera, and translucent tiles go through the translucent call.
- **A header for the C:** where the model is, where the cab starts, the player's area and the customers.

## Heightmaps

The ground is the height image's surface, as triangles, in the collision file. The terrain is drawn in tiles, one model per tile,
and the model goes in the collision file's free space, so the disc gains no file.

## Real-world maps

The place's map data is fetched once and laid out around a centre point, at 10 units per metre: flat ground, the buildings'
footprints as walls, and the roads the cab can reach as the places where customers wait.

## From scratch

A level of the mod's own design is written with the course tool, the same way as a brought map: for the model, vertices, strips,
twiddled and VQ textures; for the collision, the ground surfaces, the inside test and the walls.

## Indoors

Indoor levels work within the limits of a game built for an outdoor city: the camera and the collisions with the walls.
Going past those limits means changing the game's own code.

## Cliffs

Steep ground of a brought map can trap the car, where the city's own does not. Moving the car with the d-pad gets it out. Any
other solution has to be built for the mod.

## Walls

Outdoors, a brought map's walls hold the car as the city's do. Indoors, the camera and the collisions are the hard part: see
[Camera risks](#camera-risks).

## Doors

A brought map's doors are replaced by their frames: the way stays open. The conversion leaves out the doors' moving
parts.

## Camera risks

The chase camera pulls its eye in front of the course's triangles (`GetCollision` in `camUpdate`), but it knows nothing of a
brought map's walls, so the eye goes through them. The fix is to test the line from the look-at point to the eye against the
map's wall segments, below the walls' top, and bring the eye in a margin short of the first one it crosses.

## What failed

Portal lines that move the player between areas, streaming areas in.

Crossing a portal lags: the move to the other area is not smooth. Making portals work needs a redesign, such as a loading
screen, an effect that covers the move, or a small map that loads fast.
