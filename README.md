# crazy-taxi-mod-maker

An AI agent skill for modding **Crazy Taxi** on the Dreamcast, from the idea to the release patch. Describe your mod in your own
    words, and the skill plans it and builds it with you.

See what can be made: [Crazy Taxi mods by cpc](https://consolesplayingconsoles.com/news/crazy-taxi-mods/).

## Goals

- **No expertise needed:** bring your idea. You don't need to know the game's code.
- **Knows where to look:** it breaks your idea into parts and matches them to the game's features.
- **Solved once:** what worked in past mods, and what didn't, is written down here.
- **Building blocks:** each piece does one thing, so you can change it or combine it with others.

## What's inside

| | |
|---|---|
| [references/](references/) | How each part of the game works and how to change it: the player, walking, cars, fares, maps, menus, HUD, models, textures, sound... The [index](references/index.md) lists every known problem, its status and its difficulty. |
| [layers/](layers/README.md) | Small patches with working code to start from: getting out of the cab, a new game mode, no time limit, text on the HUD... |
| [tools/](tools/README.md) | Scripts for textures, models, maps and building the release patch. |
| [hello-world/](hello-world/README.md) | An empty mod, ready to rename and build. |

## Getting started

**You need:** a coding agent, such as Claude Code, running on your own computer with access to your files, your own Crazy Taxi disc (the European release) as a `.gdi`, and Python 3.

1. Get the skill:

   ```
   git clone https://github.com/consolesplayingconsoles/crazy-taxi-mod-maker
   ```

   For Claude Code, clone it into `~/.claude/skills/`. For any other agent, tell it to read `SKILL.md` in that folder.

2. Describe your mod.

**Mods built from the decomp** also need a full development environment, with Docker and Hitachi's compiler programs, which the setup fetches
from [decomp.me's compiler archive](https://github.com/decompme/compilers) (Sega's Katana SDK R10.1 if that fails). Your agent sets it
up with you, once.

**Mods made in place**, directly on the original game, skip that setup, but every change is written in assembly instead of C, so they
take longer to make.

## Related projects

- [crazy-taxi-decomp](https://github.com/consolesplayingconsoles/crazy-taxi-decomp): the game's code, which the mods are built on.
- [crazy-taxi-naomi-decomp](https://github.com/consolesplayingconsoles/crazy-taxi-naomi-decomp): the arcade version. This skill
  covers the Dreamcast game only.
- [dc-decomp-kickoff](https://github.com/consolesplayingconsoles/dc-decomp-kickoff): the tools the decomps were made with, to start one
  for another Dreamcast game.
- [Shuriken Explorer](https://consolesplayingconsoles.github.io/dc-shuriken-explorer/): see the game's models, textures and sounds
  in your browser.

## Contributing

Fixes, layers, tools and new knowledge are welcome: see [CONTRIBUTING.md](CONTRIBUTING.md).

Turn on the pre-commit hook once in your clone. It takes seconds and checks the Python, the shell scripts, the links, and that the
layers you change still apply and pass a syntax check (`clang`). It finds the decomp through `CT_DECOMP` in `hello-world/.env`.

```
git config core.hooksPath .githooks
```

`python3 scripts/check.py` runs every check at any time.

## License

© 2026 consolesplayingconsoles.

- **Layers, `hello-world` and the code the tools add to your mod:** [MIT](LICENSE).
- **The skill, references, tools and scripts:** free to use for any mod. Please send changes as pull requests instead of
  publishing your own version.
- **Your mods:** yours.

## About the author

📸 **Instagram:** [@consolesplayingconsoles](https://www.instagram.com/consolesplayingconsoles/)

🔗 **Everything else:** [consolesplayingconsoles.com](https://consolesplayingconsoles.com)

☕ **buymeacoffee:** [@consolesplayingconsoles](https://buymeacoffee.com/consolesplayingconsoles)
