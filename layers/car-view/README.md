# car-view

The game's reads of the taxi's block (`Car_Data`, 0C1790CC) go through `carView`, in `src/mod_carview.c`, so a mod can point
them at a stand-in. `carView` starts as the taxi: with nothing else, the game plays as it did.

The reads it changes, each where the game means "where the player is", not "the car itself":

- the course pieces loaded around the player (`PutCourse_CheckPiece`, the grid in `course_b.c`);
- the people: where they spawn, walk, dodge and test the subway (`crowdSpawn`, `crowdTask`, `pedUpdate`, `pedDodgeCheck`,
  `pedGetSubwayFlag`, `pedCarNotInSubway`);
- the passengers: their seat, the side they get out, facing the taxi (`psgFrameState4`, `psgSeatMatrix`, `psgPickExitSide`,
  `psgFaceTaxi`).

Needs: mod-sources. Explained in [player.md](../../references/player.md#the-player-car-and-carview).
