# Controls

The pad: reading it, which buttons do what in each mode, and giving the mod its own.

## Problems

| Problem | Description | Status | Difficulty | Use | Section |
|---|---|---|---|---|---|
| Reading buttons, stick and triggers (held, pressed this frame) | The pad's state in the mod's code | solved | easy | [pad](../layers/pad/README.md) | [Reading the pad](#reading-the-pad) |
| A trigger as a button | Pressing a trigger past a point counts as a press | solved | easy | [pad](../layers/pad/README.md) | [Triggers](#triggers) |
| The stick also sets the d-pad's bits | Why the stick moves what the d-pad does | solved | easy | [pad](../layers/pad/README.md) | [Stick and d-pad](#stick-and-d-pad) |
| Other controls on foot than in the car | A button doing one thing driving and another walking | solved | medium | [on-foot](../layers/on-foot/README.md) | [On foot and driving](#on-foot-and-driving) |
| A game button taken for the mod (its press cleared) | A button the game uses, given to the mod | known path | easy |  | [Free buttons](#free-buttons) |
| Free buttons for the mod's own actions | Which buttons the game leaves unused | known path | easy |  | [Free buttons](#free-buttons) |
| Vibration (Puru Puru) | Rumble from the mod | open | medium |  | [Vibration](#vibration) |

## Reading the pad

**Use:** [pad](../layers/pad/README.md). Apply it; this section only explains it.

Every frame `MainLoop` calls `getSwitch`, then `CheckSoftReset`. `getSwitch` reads port A (`padReadSlot`, the library's
`pdGetPeripheral`), `ConvertSwitch` turns it into the game's pad record, TaxiSW (0C1EE24C, 0x34 bytes per player), and
`padToAnalog` turns that into the three floats the taxi drives on: steering (-1 to 1), gas and brake (0 to 1).

The record, as the layer names it:

- **buttons:** `+0x00` held (the mod's `PAD_HELD`; these names are the [pad](../layers/pad/README.md) layer's), `+0x04` pressed this frame (`PAD_PRESSED`), `+0x08` released, `+0x0C`
  last frame's held. The bits are the library's own: A `0x0004`, B `0x0002`, X `0x0400`, Y `0x0200`, Start `0x0008`, the d-pad
  up `0x0010`, left `0x0040`, right `0x0080`;
- **the stick:** `+0x10` x and `+0x16` y, each (value + 128) * 256; up is below 128. Mods take `(PAD_STICK_X >> 8) - 128`,
  -128 to 127, and ignore 16 around the centre;
- **the triggers:** bytes `+0x19` right (`PAD_R`) and `+0x1A` left (`PAD_L`), 0 to 255;
- **the steering byte** `+0x18`: not the stick. `ConvertSwitch` eases it 35% a frame toward the stick, or to full lock while the
  d-pad's left or right is held. `padToAnalog` steers by it. A mod moving something by the stick reads `+0x10`, not this;
- **the game's button flags:** bytes `+0x1B` to `+0x1E` set from the buttons, with "pressed" (`+0x1F` on) and "released" (`+0x23`
  on) bytes after them. `exec_CarMain` reads `+0x1B` and `+0x1C` (the gears); `+0x22` is the horn's press.

The mod reads the pad after `getSwitch`. For a player on foot, swap `MainLoop`'s `CheckSoftReset` call for its own (every frame, in
every mode, then call `CheckSoftReset` itself), and `camUpdate`'s call in the driving frame (after the pad is read, before the taxi
moves) for the mod's `modCamera` ([on-foot](../layers/on-foot/README.md) layer).

A saved option byte (0C28A4EE) switches the layout: A and B then ease the trigger bytes to full while held, and the gears come
from two other bits. Code that reads the trigger bytes follows the player's set-up; code that reads `PAD_HELD` does not.

## Triggers

**Use:** [pad](../layers/pad/README.md). Apply it; this section only explains it.

The triggers are analog, 0 to 255, with no button bit in the held or pressed words. Mods read one as a button past half:
`PAD_L > 128` (looking around on foot), `PAD_R > 128` (a shot or a racket swing). "Pressed this frame" is the mod's
own: keep last frame's state and act on the change. A vehicle of the mod's own can use them as the game does: gas
`PAD_R / 255.0f`, brake `PAD_L / 255.0f` (a tram the player drives).

## Stick and d-pad

**Use:** [pad](../layers/pad/README.md). Apply it; this section only explains it.

Two ways round:

- **the d-pad steers:** `ConvertSwitch` sets the steering byte to full lock for the d-pad's left and right. A mod using left and
  right for something else in the car (a weapon pick) cancels it after `getSwitch` and before the car runs:
  steering floats 0, the stick x and the steering byte centred. Some pads move the stick with the d-pad too, and the driver's
  animation reads the stick itself, so all four are reset;
- **the stick sets the d-pad's bits:** the pad's library sets them for the stick too. A d-pad press is the d-pad's only while the
  stick is not pushed that way: a hail on the d-pad's up ignores up while the stick is pushed up, and keeps
  its own last-frame state for the press.

## On foot and driving

**Use:** [on-foot](../layers/on-foot/README.md). Apply it; this section only explains it.

Driving is the game's own: right trigger gas, left trigger brake, the stick or d-pad steers, A and B the gears
(`carGearbox`: A reverse, B drive), Y the horn. Start skips the result screen (`Result_Skip`); A+B+X+Y+Start is the soft reset
(`CheckSoftReset`).

An example set on foot, all in one config file:

| Button | On foot |
|---|---|
| stick | where to go on screen |
| Y | step out; at the driver's door step in; beside a car take it |
| A | jump |
| X | hail a cab |
| B held | run |
| left trigger past half | look around |

The same buttons still reach the car. While the player is out, after the game's camera, the mod's `modCamera` zeroes the
steering, gas and brake floats, the gear flags `+0x1B`/`+0x1C` and the horn's press: the taxi gets no input. The same is done
while the pad drives a vehicle of the mod's own (the tram).

## Free buttons

In the car the driving controls are the triggers, the stick, the d-pad's left and right, A, B and Y. They leave X (its flags are
read only by a menu helper) and the d-pad's up (the game does not read it while driving; it can put the taxi back
on good ground). On foot, with that set, the right trigger and the d-pad are free: for example a shot or
swing, weapons and a hail.

A button the game also reads can be taken: clear its byte after `getSwitch`. For example, Y stepping
through camera views: clear the horn's press (`+0x22`), only while a run is played, so the menus keep Y. Taking Y sacrifices
the horn: it no longer sounds during a run.

## Vibration

Never used by a mod. The game has its own: `ndPuru2Start(port, mask, value)` asks for an effect (the port is TaxiSW `+0x2C`;
nothing outside main mode 1 or 3 in sub mode 1, or with vibration off in the options), and `MainLoop` runs them every frame
(`nd_Exec_Puru2`). Crashes
(`PutCollisionEffect`) and the car (`carRumble`) ask for theirs. A mod would call `ndPuru2Start` the same way; how its masks and
values feel is not known yet.
