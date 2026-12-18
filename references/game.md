# The game

Crazy Taxi's memory, modes and disc, as a mod meets them.

## Problems

| Problem | Description | Status | Difficulty | Use | Section |
|---|---|---|---|---|---|
| Where a mod's code and data can live (memory and disc pockets) | The free room in RAM and on the disc | solved | medium |  | [Memory map](#memory-map) |
| Arcade, Original and Crazy Box: what differs in RAM | What each mode loads, and where | known path | medium |  | [Modes: Arcade, Original, Crazy Box](#modes-arcade-original-crazy-box) |
| Swapping data from the disc | Data never needed together shares one place in memory; the rest waits on the disc | known path | hard |  | [Swapping from the disc](#swapping-from-the-disc) |
| The mod's own game state | Everything a run keeps for the player and others, seen or not | open | medium |  | [Game state](#game-state) |
| A mod heap on free RAM | Memory the mod can allocate | solved | easy | [mod-heap](../layers/mod-heap/README.md) | [A mod heap](#a-mod-heap) |

## Memory map

Motions brought from other games need compressing to fit ([models.md](models.md#compressing-motions)), and data never
needed together can share memory ([Swapping from the disc](#swapping-from-the-disc)).

The decomp's RAM map (`docs/engine.md`, "RAM map") gives every range and what owns it, and is kept up to date. Read it there; what
follows is a snapshot.

Free in Arcade and Original, for a mod's own data:

- `0CE5E800-0CE90000`, 202,752 bytes (in Arcade it starts at `0CE4F000`)
- `0C5D0000-0C5E0000`, 65,536 bytes
- `0CB39000-0CB40000`, 28,672 bytes
- `0C014000-0C020000`, 49,152 bytes, the executable's filler outside the boot copy

Not free, though nothing static is there: `0C2FD460-0C30C000`, past the end of the BSS. It holds data at the menu, and data loaded
there crashed a run.

In Crazy Box, the RAM after `COLDC3.BIN` is free: `0CCFD000-0CE90000`, 1,650,688 bytes.

## Modes: Arcade, Original, Crazy Box

- **Which mode:** `Game_No` (`0C1EE210`) is the city loaded: 0 Arcade, 1 Original, 2 Crazy Box. `CourseMode` (`0C1EE20C`) is the
  mode chosen in the menu, and `MiniGame_No` (`0C1EE214`) is the Crazy Box game. `menuSetMode` sets all three.
- **Files:** each mode reads its own `SPLDCn`, `POLDCn` and `COLDCn` (n = 1 Arcade, 2 Original, 3 Crazy Box) to the same
  addresses. A shorter file leaves the rest of its room free ([Memory map](#memory-map)).
- **Crazy Box:** its code runs behind `Game_No == 2` and `CourseMode == 2`: `Init_DCmini` at the set-up, `execDCmini` every frame.
  It has no crowd. Its last game gives `CourseMode` 0, so it runs as Arcade, on Arcade's course file.

## Disc pockets

A mod's files go on the disc in three ways. A replaced file is written in place, sector by sector, padded with zeros when it is
smaller. A bigger file moves into free sectors, which GD-ROMs have plenty of in a filler track, and its directory entry is
repointed. A new file goes into free sectors with a new record in the root directory. A file's own unused space is a pocket too:
a course model goes in the collision file's free space, so the disc gains no file.

## Swapping from the disc

Data that is never needed at the same time can share one place in memory: one set is in memory, the others stay on the disc
until they are needed. Motions, sounds, the rooms of an indoor level or the parts of a big map, whole characters, another mode's data during a run:
the pattern is the same. Loading from the disc takes time: a set loaded at the moment it is needed shows as lag. The mod has to load it before
it is needed, at a moment where the wait does not show.

A set is read with the disc library: `ADXF_Open` on the file, `ADXF_Seek` to its first sector, then `ADXF_ReadNw32` for its
sectors into the shared place. The read runs by itself while the game goes on, until `ADXF_GetStat` returns 3 (done) or 4
(error), then `ADXF_Close`. Never start it while one of the game's own reads is under way. A good moment to start it is when the
mode is chosen, so it reads while the game shows what comes first.

## Game state

Everything a mod keeps for a run, seen or not: values of the player, of other characters and of the run itself. One place for it, read by every
feature that uses it; what the player should see of it is drawn by the HUD ([hud.md](hud.md#the-mods-own-state)).

A mod keeps its state in variables of its own, and starts them over at every run's start, from `gameState0` after `init_CarMain`
and the camera. The game's own state lives in its blocks: the car's (`Car_Data`, `0C1790CC`) and the run's (`Game_No`,
`CourseMode`).

## A mod heap

The mod's heap runs the game's own allocator on RAM of the mod's own: `0CE5F000`, 0x31000 bytes, past Original's collision data,
up to `OBJDCn.BIN` at `0CE90000`. Each block keeps its size, negative while in use, and the free blocks are linked in a list.
