# hud

Switches for the HUD's parts, and the mod's own drawing over the HUD, in `src/mod_hud.c`.

- `hudHideGear`: set to 1, the gear box (`Put_GearBox`) is not drawn. Set it from the mod's code at any time; for it to be on
  from the first frame, give it 1 where `src/mod_hud.c` defines it (`int hudHideGear = 1;`). `hudMod` runs after the HUD, so a
  switch set there takes effect from the next frame.
- `hudMod`: called every driving frame after the HUD (`hudDraw`): the mod's own drawing goes there.
- `hudText(x, y, colour, text, centre)`: text in the HUD's font.

Needs: mod-sources. Explained in [hud.md](../../references/hud.md).
