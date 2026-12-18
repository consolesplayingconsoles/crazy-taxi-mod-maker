# Finding assets on a disc

Where a game keeps its assets, and reading a format nobody has documented.

## Problems

| Problem | Description | Status | Difficulty | Use | Section |
|---|---|---|---|---|---|
| PS2 disc patterns | How PS2 games pack their files, as learned bringing characters from a PS2 game | known path | medium |  | [PS2](#ps2) |
| Analysing an unknown format | Working out a file format no tool reads yet | known path | hard |  | [Unknown formats](#unknown-formats) |

## PS2

These patterns come from a single PS2 game, and the PS2 falls outside the tooling's expertise.

- **Archives:** CRI AFS (`AFS\0`, a count, then offset and size pairs), possibly without a name table.
- **Bundles:** files inside an archive often bundle typed parts (a model, its textures, its motions), with an entry table of
  offset, size and type.
- **Models:** a node table (child, sibling, parent), each node with its quaternion, translation and scale and its mesh. The
  meshes are chunks of triangle lists or strips, three 16-byte quads a vertex: position, colour or normal, uv. They carry GS
  settings, the PS2 graphics chip's, ahead of them.
- **Textures:** linear pixels, 4-bit or 8-bit. A palette follows a 32-byte GS upload header, in RGBA with alpha 0x80 as opaque.
  An 8-bit palette is in the GS's order: entries 8-15 and 16-23 of every 32 swapped.

## Unknown formats

Crazy Taxi's own formats are read through its decomp: the reader code gives the layout, and its `models.txt` and `model-map/`
open in [Shuriken Explorer](https://consolesplayingconsoles.github.io/dc-shuriken-explorer/). A file from another game being brought in is worked out with the steps below.

To work out a format no tool reads yet, check these in order and use the ones that apply:

1. **A decomp of the game:** its reader code gives the layout. One made with dc-decomp-kickoff also has `models.txt` and
   `model-map/`, which open in Shuriken Explorer.
2. **Shuriken Explorer's list of games:** if the game is on it, its formats are already read. If it isn't, games on the list
   from the same developer and years are the place to start, since they often share formats.
3. **Unpacking:** some files are compressed (PRS, on Sega's games) and are unpacked before anything in them can be read.
4. **Known formats:** Sega's Dreamcast games share Ninja's node tree (0x34 bytes a node: flags, model, position, angles, scale,
   child, sibling), so a model or motion often reads as Ninja under the game's own wrapper.
5. **The game's own tables:** action and clip tables say which motion is which.
6. **Checking by eye:** what is read is shown to the user as samples, and as each step of the conversion.
