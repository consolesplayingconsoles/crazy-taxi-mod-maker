# Building and releasing

From a mod of the decomp to an in-place build and a release patch. Why both builds exist, and when to use each, is in
[SKILL.md](../SKILL.md#the-general-path).

## Problems

| Problem | Description | Status | Difficulty | Use | Section |
|---|---|---|---|---|---|
| Building the decomp untouched | The starting point: the game from the decomp's C, unchanged | solved | easy | [decomp](https://github.com/consolesplayingconsoles/crazy-taxi-decomp) | [The decomp's build](#the-decomps-build) |
| A mod as layers over the decomp | A mod as small patches applied in order | solved | easy | [hello-world](../hello-world/README.md) | [Layers](#layers) |
| Adding the mod's own C files to the build | The mod's code in its own files, built with the game's | solved | easy | [mod-sources](../layers/mod-sources/README.md) | [The mod's own files](#the-mods-own-files) |
| Editing a layer as a source tree | Changing a layer in files, not in its patch | solved | easy | [hello-world](../hello-world/README.md) | [Editing a layer](#editing-a-layer) |
| An in-place build of the original program | The original game, changed only where the mod needs | solved | medium | [inplace](../tools/inplace/README.md) | [The in-place build](#the-in-place-build) |
| A change the in-place build cannot read from the C | What has to be done by hand for an in-place build | known path | hard | [inplace](../tools/inplace/README.md) | [What the in-place build cannot read](#what-the-in-place-build-cannot-read) |
| A release patch (BPS) and what it may hold | Shipping the mod as a patch of the user's own disc | solved | medium | [patch](../tools/patch/README.md) | [The release patch](#the-release-patch) |
| The same patch from every machine | Builds that give the same bytes everywhere | solved | medium | [patch](../tools/patch/README.md) | [Reproducible builds](#reproducible-builds) |
| A native build, to test without an emulator | The game as a PC program, for quick tests | solved | medium | [decomp](https://github.com/consolesplayingconsoles/crazy-taxi-decomp) | [Native port](#native-port) |

## The decomp's build

**Use:** [decomp](https://github.com/consolesplayingconsoles/crazy-taxi-decomp). Apply it; this section only explains it.

The decomp's README says how to build it ([Build and run](https://github.com/consolesplayingconsoles/crazy-taxi-decomp/blob/main/README.md#build-and-run)): your own disc as a `.gdi`, Python 3, Docker and Hitachi's compiler, assembler and linker.
[get_compilers.py](../scripts/get_compilers.py) fetches them, so no SDK is needed; the Katana SDK R10.1 is the fallback.
`make setup` reads the disc once, `make` checks the split rebuilds the original byte for byte, and `make disc` builds the game from the C into a copy of your disc. Do this untouched before any mod: a mod starts from a
build that works.

## Layers

**Use:** [hello-world](../hello-world/README.md). Apply it; this section only explains it.

A mod is the decomp plus a stack of **layers**: each one a patch over the decomp's source, applied in order to a copy of the
decomp (never to the decomp itself), which the decomp's own build then builds. A layer holds one idea (no attract demo, fares on a
course, the player on foot), so mods share the layers they have in common and differ only in their own.

A mod lists the layers it stands on, in order, and adds its own on top. The building blocks to fork are in
[layers/](../layers/README.md).

A patch does not apply when the code it was made against changed: after the decomp renames a function ([Names](https://github.com/consolesplayingconsoles/crazy-taxi-decomp/blob/main/README.md#names)), or after a layer under it
changed. Re-apply every layer after either, and make again the ones that fail.

## The mod's own files

**Use:** [mod-sources](../layers/mod-sources/README.md). Apply it; this section only explains it.

New code goes in its own files, not into the game's C: the build compiles the files a `mod-sources.txt` lists into the game,
beside the game's code. The game's C changes only where it must call the mod. The layer that adds this mechanism is in
[layers/](../layers/README.md).

## Editing a layer

**Use:** [hello-world](../hello-world/README.md), step 4. Apply it; this section only explains it.

A patch is hard to edit by hand. Edit the mod as normal source files instead: `layer.sh edit` makes a copy of the decomp in
`build/edit`, with the layers and the mod applied, and `layer.sh save` stores the changes made in that copy back as
`layer.patch`. The decomp itself is only read, never edited.

## The in-place build

**Use:** [inplace](../tools/inplace/README.md). Apply it; this section only explains it.

The original `1ST_READ.BIN` is kept. The mod's code is compiled with the same tools against the game's own names and linked into
the executable's filler, the free space at `0C014000`-`0C020000` (48 KB). The game reaches it through the few words the layers
change: a call's pool word made the mod's function, a global's address made the mod's global, a constant made the mod's. No game
code is rebuilt.

The tool reads what the layers change in each game function of the C, finds it in the original machine code, and writes those
words. A change is carried this way only when it is every use of that name or number in the function and its pool word is read by
that function alone: otherwise it is listed by hand (below). Check every function a layer changes is either carried or listed:
one in neither must stop the build, not be dropped.

## What the in-place build cannot read

**Use:** [inplace](../tools/inplace/README.md). Apply it; this section only explains it.

A removed call, a new `if`, new data, a constant loaded once into a register that other code shares: these cannot be carried by
swapping a word. List them by hand, as byte patches, words made a mod symbol, or code the mod switches on and off. When a function
changes too much for that, compile the layer's own C of it into the mod and point its callers at that copy. Working this out is
reading SH-4 assembly: the hardest part of a release, and the reason to keep the mod's changes to the game's C small.

## The release patch

**Use:** [patch](../tools/patch/README.md). Apply it; this section only explains it.

The release is a BPS patch over the sectors of the disc the build changed, applied by each player to their own disc (a browser
patcher can do it without installing anything). What it may contain, and why, is in
[SKILL.md](../SKILL.md#what-a-release-may-contain): when the mod uses another game's data, the patcher makes those files from the
player's own copy of that game, and the patch only copies from them: check no run of their bytes is in the patch itself.

## Reproducible builds

**Use:** [patch](../tools/patch/README.md). Apply it; this section only explains it.

A tool that does floating-point maths (a mesh, a heightmap, a texture) can give different bytes on another machine or in a
browser: library maths differs. Write such maths plainly, with no library that may change the result, so every machine builds
the same patch, and the patch applies to every player's build of the generated files.

## Native port

**Use:** [decomp](https://github.com/consolesplayingconsoles/crazy-taxi-decomp). Apply it; this section only explains it.

The decomp also builds as a native x86-64 Linux game: its [port/README.md](https://github.com/consolesplayingconsoles/crazy-taxi-decomp/blob/main/port/README.md#to-bring-up-a-game) says how. A mod runs there without an emulator, and a native debugger sees the C.
