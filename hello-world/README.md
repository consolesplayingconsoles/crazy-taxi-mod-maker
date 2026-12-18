# Hello World

A workspace for your Crazy Taxi mod. Start here; moved out of the skill's folder, it needs `LAYERS` and `TOOLS` in `.env`
(see `.env.sample`). As it is, it builds the game from the decomp's C with "Hello World" under the title screen's logo: your
mod's name goes there.

1. Rename this folder, and set your mod's name in `config.json`: it is also the text under the logo.
2. Copy `.env.sample` to `.env` and fill in your decomp clone and your disc image.
3. Build it untouched once:

   ```bash
   bash build.sh
   ```

   It needs a shell with `bash`, `rsync`, `git` and `make`, Python 3, and what the decomp's own build needs (its README: Docker,
   or `wibo` on Linux). On a system without them, find a way to provide them before the first build.

   The first build takes several minutes: it builds the decomp and checks it against the disc, then builds the C. Run it in
   the background with its output in a log file. Later builds only rebuild what changed. A warning from Docker about
   `--platform` comes from the decomp's build image.

   The result is in `build/`: a full copy of your disc, in `Crazy Taxi [name]/`, with the game built from the decomp's C, beside
   the decomp's tree and build files (about 2 GB in all). Open its `.gdi` in a Dreamcast emulator, or put it on the loader your
   console uses. The name under the logo is up to 22 characters: capitals, digits, spaces and `! & ' , - . : ?` (lowercase is
   drawn as capitals).

4. Add the building blocks your mod stands on to `config.json`'s `"layers"`, by name, in order (see
   [../layers/README.md](../layers/README.md)), and make your own changes in `layer.patch`.

   `layer.patch` is a diff over the decomp with those layers applied: it can change the game's files and the layers' own, as the
   places a layer leaves for the mod (`hudMod` in the `hud` layer's `src/mod_hud.c`). To edit it as normal source files:

   ```bash
   bash layer.sh edit
   ```

   This puts the decomp, with the layers and your mod applied, in `build/edit`. Change or add files there, then store them back in
   `layer.patch`, and build:

   ```bash
   bash layer.sh save
   ```

   The mod's new files are named `src/mod_*.c` and `src/mod_*.h` (the `mod-sources` layer builds them).

Replace this README with your mod's own.
