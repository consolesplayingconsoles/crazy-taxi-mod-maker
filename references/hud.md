# HUD

What is drawn over the game.

## Problems

| Problem | Description | Status | Difficulty | Use | Section |
|---|---|---|---|---|---|
| Hiding HUD parts (clock, gear box) | Taking parts of the HUD off screen | solved | easy | [hud](../layers/hud/README.md) | [Hiding parts](#hiding-parts) |
| Showing the mod's own state | Lives, health or a level drawn as the HUD draws its own | open | medium |  | [The mod's own state](#the-mods-own-state) |
| Printing your own text (a name, a mode) | The mod's own words on screen | solved | easy | [hud](../layers/hud/README.md) | [Printing text](#printing-text) |
| No pick-up nag | The game doesn't tell the player to pick someone up, in text or voice | solved | easy | [no-pickup-nag](../layers/no-pickup-nag/README.md) | [Nags](#nags) |
| No wrong-way warning | No text or voice when the cab faces away from the route | solved | easy | [no-wrong-way](../layers/no-wrong-way/README.md) | [Nags](#nags) |
| Pictures on the HUD | The mod's own pictures drawn over the HUD | open | medium |  | [Pictures](#pictures) |

## How the game draws it

`hudDraw` draws the HUD at the end of each driving frame (`gameStateDrive`). It checks one bit of the word at `0C2A75E0` per part:
the time, the time bonus and the rest. The gear box is drawn apart, by `Put_GearBox`, from `Put_Default_Sprite` and
`Put_Default2_Sprite`.

## Hiding parts

**Use:** [hud](../layers/hud/README.md). Apply it; this section only explains it.

A part is hidden at its call: `hudHideGear` skips both `Put_GearBox` calls. The clock is hidden by the
[time-picker](../layers/time-picker/README.md) layer, at its sprites in `Put_Remain_Time`. `hudDrawTime` is not the clock: it
runs the fare box and the fare's state machine, and skipping it leaves the money meter at 0. The word at `0C2A75E0` is the game's own state: read it: `0x10000000` is set when the time is up.

## Nags

**Use:** [no-pickup-nag](../layers/no-pickup-nag/README.md), [no-wrong-way](../layers/no-wrong-way/README.md). Apply them; this section only explains them.

Each message starts its text (a bit of the word at `0C2A75E0`) and its voice in one function, so leaving that out removes both.

- **Pick someone up:** `GS_GameMain` calls `hudShowPickUpNag` every 10 seconds with an empty cab, and the driver's line follows from
  its text. `Act_Execute` has the driver say it again with 600 and 300 frames left on the clock.
- **Wrong way:** `kyakuTaskExec` counts the frames the cab faces away from the route with a customer in it. At 150, and every 360
  after, it calls `Start_ReverseDriving` or `Start_OverArea`.

## Printing text

**Use:** [hud](../layers/hud/README.md). Apply it; this section only explains it.

The layer's `hudFrame` takes the frame's `hudDraw` call: the HUD, then the mod's `hudMod`, every driving frame. Text goes through
the game's own font calls, as the HUD's: `pfSetFont(0)`, `pfSize`, `pfSetZ`, `pfColor` (four ARGB corners), then `pfTextPut`, or
`pfTextCenterPut` centred on x. The layer's `hudText` makes them one call. The screen is 640x480.

## The mod's own state

What the player should see of the mod's state ([game.md](game.md#game-state)), drawn over the HUD each frame from `hudMod`.

`hudMod` reads the state's variables and draws them each frame with `hudText`.

## Pictures

A sprite is drawn by its texture's number. A picture is loaded as a texture into a free slot ([textures.md](textures.md#slots)).
