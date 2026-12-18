---
name: crazy-taxi-mod-maker
description: "Plan, build and release mods of Crazy Taxi for the Sega Dreamcast, built on the public Crazy Taxi decomp. Use when someone wants to change the game: a new player character or vehicle, walking, maps from other games or from scratch, fares, menus, HUD, models, textures or sounds. It breaks the idea into parts, matches each part to what is already known about the game, proposes a plan with what is solved and how hard the rest is, and points to the references, layers and tools for each part: first as a mod of the decomp, then as an in-place build for a release patch."
---

# Making a Crazy Taxi mod

This skill is a map of Crazy Taxi's features and of what has been learned about changing them: what works, what took effort and
what failed, with the references, layers and tools for each. It is not a recipe. Mods differ a lot, so there is no fixed list
of steps: start from the user's idea and use what fits it.

The layers and tools here are bare-bones versions of the
[Crazy Taxi mods by cpc](https://consolesplayingconsoles.com/news/crazy-taxi-mods/), stripped of what was specific to one mod so
they stay simple and reusable. They are a starting place for the user's own implementation, not a finished mod: start from
them and build on them, instead of writing the same thing again from nothing.

Know the task: Crazy Taxi is a closed console game, made to ship once and never change. Every layer is a hack into it. The
layers are made to stack, but not every combination is tested, and some do not make sense together. When a plan
combines layers, read what each one changes, find where they meet, and write the corrections and the glue in the mod's own
`layer.patch`. Plan that work, and tell the user it is part of the mod. A layer is a starting point, not a fixed part: when
the mod's requirements differ, its `layer.patch` changes or removes any part of a layer.

Everything here is about the Dreamcast game. NAOMI is mentioned at the end.

## Start here: the idea, the parts, the plan

1. **Ask for the idea.** What the mod should be, in the user's words: "a character from another game walking around the city",
   "a map from another game, with fares". Ask until you could describe it back.
2. **Break it into parts.** For example the player, the camera, the controls, the map, fares, menus, the HUD, models, textures
   and sounds. Most ideas need only a few of them. Then break each feature down to the game's actions it is made of: a sport or a
   gun is motions, a prop, aim and projectiles, reactions. The references give each action once, and every feature that uses it
   points there.
3. **Match each part** in [references/index.md](references/index.md). Every known problem is listed there with its status:
   - **solved:** a layer or tool in this skill, or the decomp itself, does it. Start from it; never write it again from nothing;
   - **known path:** it has been done before, with effort: the reference says how;
   - **open:** never done, or it failed. The reference says why: tell the user before they start on it.
4. **Propose a plan:** the parts in order, which are solved, how hard each remaining one is, and which need the user's eyes (see
   below). Agree on it with the user before changing anything.

## Setting up

Do the setup for the user, asking only for what is missing:

1. **The decomp.** Use their clone of the [Crazy Taxi decomp](https://github.com/consolesplayingconsoles/crazy-taxi-decomp), or
   offer to clone it beside the current folder.
2. **Set it up.** Follow only these parts of its README:
   [Tools](https://github.com/consolesplayingconsoles/crazy-taxi-decomp#tools), then
   [On the Dreamcast](https://github.com/consolesplayingconsoles/crazy-taxi-decomp#on-the-dreamcast), steps 1 to 4. Stop when `make`
   ends with `MATCH`: the mod's own build does the rest. Ask for the path to their own disc (the European `.gdi`): never look for it
   online. For the compiler, run `python3 scripts/get_compilers.py <folder> <decomp>`: it fetches the four programs the build
   needs from decomp.me's compiler archive and writes `SDK_PATH`. Only if it fails, ask for their Katana SDK R10.1, and never
   look for one online. If Docker isn't installed, help them install it.
3. **The mod.** Copy [hello-world/](hello-world/README.md) beside itself under the mod's name, and fill in its `.env` and
   `config.json`.

A mod made in place needs only the decomp's clone, to read, and the disc.

As it is, hello-world puts "Hello World" under the title screen's logo: the mod's name goes there, up to 22 characters: capitals,
digits, spaces and `! & ' , - . : ?`. Its `.env` (from its `.env.sample`) holds:

- `CT_DECOMP`: the user's clone of the decomp;
- `CT_IMAGE`: the user's own Crazy Taxi disc image.

There are two builds, each with its own `build.sh`:

- **The decomp's**, in its own clone: `make`, once, during the setup. It only checks that the original game is rebuilt byte for byte.
- **The mod's**, in the mod's folder: `bash build.sh`, every time the mod changes. It copies the decomp, applies the layers and the
  mod to the copy, and writes a copy of the disc with the modded game. The decomp's clone is never changed.

The mod's build needs `bash`, `rsync`, `git`, `make`,
Python 3 and the decomp's own build tools; on a system without them, find a way to provide them first. The first build takes
several minutes: run it in the background with its output in a log file.

## The general path

A mod can be built two ways, and both are in [references/building.md](references/building.md):

- **a mod of the decomp:** small patches (layers) over the decomp's C, built by the decomp's own build;
- **an in-place build:** the original program, changed only where it must be, with the mod's code beside it.

The proven way uses both, at different times:

- **Short term:** the decomp build is slower to start, because it needs its setup first. An in-place change costs nothing to
  start.
- **Mid term, most of the development:** the decomp is much, much faster. Its C carries the context, is natural to work in, and
  can be discussed with the user with ease. Working in place means working in SH-4 assembly: an agent knows C far better than
  SH-4, so it reads, writes and reasons about the C more reliably, and makes fewer mistakes there that only show at run time.
- **Long term:** if the mod is for the user alone, stay on the decomp. If it is to be published, consider the license risks of
  shipping the decomp's built code, and make the release as an in-place build: a small patch that changes only what the mod
  needs (see [What a release may contain](#what-a-release-may-contain)).

## Entry points

| I want to ... | Start with |
|---|---|
| change the controls, or give the mod its own buttons | [controls.md](references/controls.md) |
| get out of the cab and walk | [walking.md](references/walking.md), [player.md](references/player.md) |
| replace the cab or the cabbie with another character or vehicle | [player.md](references/player.md), [models.md](references/models.md) |
| bring a model, texture or sound from another game | [assets-on-disc.md](references/assets-on-disc.md), then [models.md](references/models.md), [textures.md](references/textures.md), [audio.md](references/audio.md) |
| bring another game's mechanics (moves, a ball, weapons) | [borrowed-mechanics.md](references/borrowed-mechanics.md) |
| put a new map in place of the city | [maps.md](references/maps.md), [course-setup.md](references/course-setup.md) |
| change the city itself (ledges, walls, objects) | [level-edits.md](references/level-edits.md) |
| change the fares | [fares.md](references/fares.md) |
| drive other vehicles: traffic, cable cars, trains | [vehicles.md](references/vehicles.md) |
| make people react around the player | [crowd.md](references/crowd.md) |
| change the rules: time, start place, a new mode | [rules.md](references/rules.md) |
| edit the menus or the title screen | [menus.md](references/menus.md) |
| hide or add things on the HUD | [hud.md](references/hud.md) |
| change voices, music or sounds | [audio.md](references/audio.md) |
| add a second player | [multiplayer.md](references/multiplayer.md) |
| find why the game stopped | [debugging.md](references/debugging.md) |
| release it | [building.md](references/building.md) |

The game functions mods hook or call are in [references/hooks.md](references/hooks.md); the game's memory, modes and disc in
[references/game.md](references/game.md).

## Where the user's eyes are needed

Agents are poor at anatomy and joints, at mapping textures onto a model and at picking the right sound. Do not guess these. Ask
the user to open [Shuriken Explorer](https://consolesplayingconsoles.github.io/dc-shuriken-explorer/) with their own disc and their
own clone of the decomp (the folder in `CT_DECOMP`), find what they mean, and copy its ids to you: the model, the bone, the
texture, the sound. Shuriken also reads other Dreamcast games, for assets to bring in.

Every item in Shuriken shows its id beside its title, with a copy button:

| What | Id | Example |
|---|---|---|
| Model | file, then its offset in hex | `POLDC1.BIN:0` |
| Whole character, assembled from its parts | `asm:`, group, then character | `asm:Characters\|0x00` |
| Skeleton | `rig:`, then its name | `rig:human` |
| Motion | file, then its offset in hex | `MOTDC.BIN:17cab4` |
| Model texture | texture file, then its number | `TEXDC1.BIN:1` |
| Image | file, then its offset in hex, with `0x` | `0GDTEX.PVR:0x0` |
| Sound | file, then its number | `SONG01.AFS:0` |
| Function | its address | `0C03F89A` |

- A motion's copy button is beside the motion list, on the skeleton's page.
- A bone has no id to copy: the user gives the name and number shown in the bone list.
- Numbers are decimal, counted from 0. Offsets are in hex even without `0x`: `POLDC1.BIN:10` is byte 16.

Look the id up in the user's clone of the decomp:

- `models.txt`: what people have worked out and named, such as characters, body parts, motions and songs. A motion copied as
  `MOTDC.BIN:17cab4` is there as `motion MOTDC.BIN 17cab4 Select Axel`.
- `model-map/game.dcgs`: the full list, made from the user's disc by the decomp's setup: every model, texture, image and sound,
  with its file, offset and size, and the characters' bones.

The same ids work the other way: give the user one from these files, and they can find that item in Shuriken to check it by eye.

For anything brought in (a model, a texture, a motion, a map), the user checks the result by eye, from samples and from the
intermediate steps of the conversion.

## What a release may contain

A mod shared in public ships no data from Crazy Taxi or from any other game: its release is a patch the player applies to their
own disc, and anything taken from another game is made at patch time from the player's own copy of that game. The games' data
belongs to their owners; a patch of your own changes is yours to share. A mod kept private has no such limit. Tell the user this
when a plan brings in another game's assets, so they can choose early.

## Contributing

What a modder learns can go back to three places:

| You have | It goes to | How |
|---|---|---|
| A fix, layer, tool or reference for Crazy Taxi mods | crazy-taxi-mod-maker (this skill) | [CONTRIBUTING.md](CONTRIBUTING.md) |
| A name for a model, sound or picture | The [Crazy Taxi decomp](https://github.com/consolesplayingconsoles/crazy-taxi-decomp) | [CONTRIBUTING.md](CONTRIBUTING.md) |
| A name for a game function | The Crazy Taxi decomp | [CONTRIBUTING.md](CONTRIBUTING.md) |
| An optimisation of Crazy Taxi | The Crazy Taxi decomp | Beside its C, never replacing it |
| A tool for every decomp: optimisations, high-level mod features, translation | [dc-decomp-kickoff](https://github.com/consolesplayingconsoles/dc-decomp-kickoff) | Its CONTRIBUTING.md |

## References

- [references/index.md](references/index.md): every known problem, its status and its file.
- [references/](references/): one file per Crazy Taxi feature, each with its problem table.
- [tools/README.md](tools/README.md): tools to borrow, by group.
- [layers/README.md](layers/README.md): small patches over the decomp to fork, one idea each.
- [CONTRIBUTING.md](CONTRIBUTING.md): where fixes and new knowledge go.

## Outside links

- [Crazy Taxi decomp](https://github.com/consolesplayingconsoles/crazy-taxi-decomp).
- [Shuriken Explorer](https://consolesplayingconsoles.github.io/dc-shuriken-explorer/): browse a Dreamcast game's assets.
- [dc-decomp-kickoff](https://github.com/consolesplayingconsoles/dc-decomp-kickoff): the tooling the decomp is built with.
- [flycast-debug](https://github.com/consolesplayingconsoles/flycast-debug): Flycast with extra debug functions.

## NAOMI

Crazy Taxi also has an arcade (NAOMI) decomp. It is not in this skill's scope: [references/naomi.md](references/naomi.md) says how
it differs and where to look. Go on with it only if the user chooses to.
