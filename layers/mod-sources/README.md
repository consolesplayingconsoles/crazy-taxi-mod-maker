# mod-sources

The mod's own C files built into the game, beside the decomp's.

Adds `mod-sources.txt` to the decomp: every file under `src/` named `mod_*.c` or `mod_*.h` is built with the game's files by the
decomp's C build (`tools/8-build/cbuild.py`). Name the mod's files so, or add a line for other names.

Needs: the decomp. Explained in [building.md](../../references/building.md).
