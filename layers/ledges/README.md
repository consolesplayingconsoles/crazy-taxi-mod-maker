# ledges

Grindable ledges from the city's walls and fences.

Each city's rails are a file on the disc. The layer has none set, and there's nothing to grind until a mod adds one:

1. Make the file from your disc with [rails.py](rails.py).
2. Add it to the disc: `"XRAILS1.BIN=<your file>"` in `FILES` in the mod's `build.sh`.
3. Put its name in `RAIL_FILES` (`src/mod_ledges.h`).

Needs: mod-sources, car-view, pad, on-foot, mod-heap, moves. Explained in [level-edits.md](../../references/level-edits.md).
