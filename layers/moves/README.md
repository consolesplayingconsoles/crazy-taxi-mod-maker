# moves

Another game's moves on the player: skating, boarding, grinds (the method, with skating as its case).

Each gear (skates, a board) has a file on the disc with its clips and its model. The layer has none set, and X puts nothing on until a
mod adds one:

1. Make the file with [pack_moves.py](pack_moves.py).
2. Add it to the disc: `"XSKATES.BIN=<your file>"` in `FILES` in the mod's `build.sh`.
3. Put its name in `GEAR_FILES` (`src/mod_moves_config.h`), and the gear X starts with in `GEAR_FIRST`.

Needs: mod-sources, car-view, pad, on-foot, mod-heap. Explained in [borrowed-mechanics.md](../../references/borrowed-mechanics.md).
