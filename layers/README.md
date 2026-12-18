# Layers

Small building blocks to fork, as patches over the public decomp: one idea each, comprehensible on its own.

**Needs, in order** is the full list, in the order to put them in `config.json`'s `"layers"`, before the layer itself.

| Layer | What it does | Needs, in order | Reference |
|---|---|---|---|
| [mod-sources](mod-sources/README.md) | The mod's own C files compiled into the game | the decomp | [building.md](../references/building.md) |
| [car-view](car-view/README.md) | The game's reads of the taxi's block go through carView, so they can point at a stand-in | mod-sources | [player.md](../references/player.md) |
| [on-foot](on-foot/README.md) | The player on foot, with the taxi kept as a ghost: out and back in, walking, running, jumping, feet on slopes, the follow camera, a riding fare walking along, hailing the cab; the people and the traffic around them; taking traffic cars, trains, trams and cable cars; the chase camera fitted to each vehicle and to steep slopes | mod-sources, car-view, pad | [walking.md](../references/walking.md), [crowd.md](../references/crowd.md), [vehicles.md](../references/vehicles.md) |
| [fares](fares/README.md) | Customers placed, random places, destinations, the maximum, other things as fares | mod-sources | [fares.md](../references/fares.md) |
| [menus](menus/README.md) | Main menu items and submenus, pause menu items | mod-sources | [menus.md](../references/menus.md) |
| [hud](hud/README.md) | Hiding HUD parts, printing text | mod-sources | [hud.md](../references/hud.md) |
| [no-pickup-nag](no-pickup-nag/README.md) | No "pick someone up" message, in text or voice | the decomp | [hud.md](../references/hud.md) |
| [no-wrong-way](no-wrong-way/README.md) | No wrong-way warning, in text or voice | the decomp | [hud.md](../references/hud.md) |
| [voices](voices/README.md) | Voices off, music volume | mod-sources, menus | [audio.md](../references/audio.md) |
| [course-setup](course-setup/README.md) | Start position and incline, sky replacement, camera scale | mod-sources | [course-setup.md](../references/course-setup.md) |
| [location](location/README.md) | Start at a chosen place of the city | mod-sources, menus | [rules.md](../references/rules.md) |
| [new-mode](new-mode/README.md) | A mode of the mod's own in the menu, in place of one of the game's | mod-sources, menus | [rules.md](../references/rules.md) |
| [ledges](ledges/README.md) | Grindable ledges from the city's walls and fences | mod-sources, car-view, pad, on-foot, mod-heap, moves | [level-edits.md](../references/level-edits.md) |
| [mod-heap](mod-heap/README.md) | A heap on free RAM for the mod | mod-sources | [game.md](../references/game.md) |
| [joint-band](joint-band/README.md) | Fills the gap triangles at a character's joints | mod-sources | [models.md](../references/models.md) |
| [top-down](top-down/README.md) | A top-down camera | mod-sources | [player.md](../references/player.md) |
| [teleport](teleport/README.md) | The player moved to another place at once | mod-sources | [player.md](../references/player.md) |
| [moves](moves/README.md) | Another game's moves on the player: skating, boarding, grinds (the method, with skating as its case) | mod-sources, car-view, pad, on-foot, mod-heap | [borrowed-mechanics.md](../references/borrowed-mechanics.md) |
| [pad](pad/README.md) | The pad's buttons, stick and triggers named for a mod's code | mod-sources | [controls.md](../references/controls.md) |
| [no-demo](no-demo/README.md) | No attract demo | the decomp | [course-setup.md](../references/course-setup.md) |
| [no-sea](no-sea/README.md) | No sea | the decomp | [course-setup.md](../references/course-setup.md) |
| [empty-city](empty-city/README.md) | An empty city: no traffic, no crowd | the decomp | [course-setup.md](../references/course-setup.md) |
| [no-route](no-route/README.md) | No city route | the decomp | [course-setup.md](../references/course-setup.md) |
| [time-picker](time-picker/README.md) | No time limit: a fifth rule on the rules screen | mod-sources, menus | [rules.md](../references/rules.md) |
