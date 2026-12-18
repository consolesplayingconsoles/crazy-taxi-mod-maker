# Crowd

People and objects around the player.

## Problems

| Problem | Description | Status | Difficulty | Use | Section |
|---|---|---|---|---|---|
| People hit by a car fly | A hit sends people off: the base for weapons | solved | medium | [on-foot](../layers/on-foot/README.md) | [Flyers](#flyers) |
| Dodging | People jump out of the way of the player on foot | solved | medium | [on-foot](../layers/on-foot/README.md) | [Dodging](#dodging) |
| Customers storming off | A waiting customer the player walks into gives up | solved | easy | [on-foot](../layers/on-foot/README.md) | [Dodging](#dodging) |
| Set objects pushed | The player on foot pushes the city's objects | solved | medium | [on-foot](../layers/on-foot/README.md) | [Set objects](#set-objects) |
| Proper flying animations | People flying with their own motion, not the game's | open | hard |  | [Flyers](#flyers) |

## Flyers

**Use:** [on-foot](../layers/on-foot/README.md). Apply it; this section only explains it.

People hit fly off. This is the base for weapons and for more violent play: whatever hits a person, a shot, a ball or a car,
sends them off the same way: a [reaction](borrowed-mechanics.md#reactions).

A comical placeholder for a game's own damage reactions. People fly as the game's set objects do (`SetObjFly`): a velocity,
gravity, bounces. A car pushing standing people out of its box launches them along the push, at about the car's speed, and up by
the push; a push shallower than 0.5 units in a frame only moves them. Each frame they move by the velocity, and gravity takes
0.17 from the upward speed (the set objects' 1/6). On the ground (`getCollision2D`), half the speed along the ground is kept and
0.3 of the fall turns into a bounce up. A bounce lower than 0.5 settles them, standing again. They don't bounce off walls: people
who meet higher ground are put on top of it, and can end up stuck on high places. People over no ground stop where they are. Up
to 8 fly at once, and customers fly the same way, moved before their task runs. These distances and speeds are constants a mod can
change; the values here are stable for the current uses.

## Dodging

**Use:** [on-foot](../layers/on-foot/README.md). Apply it; this section only explains it.

People ahead of the player on foot jump aside, as they do from the car (`pedDodgeCheck`'s start). Someone reacts when they're
within 20 units of the player's path, and closer ahead than 10 plus 5 times the speed squared (26 at a walk). They jump away from
the path, or the other way when that jump wouldn't land on ground, and scream as they do. Waiting customers within 12 units give
up and storm off, the game's own way out of waiting (`psgSetState` state 6: they walk away, or run when the cab is near). Below a
speed of 0.3, the player neither scares nor annoys anyone. These distances and speeds are constants a mod can change; the values
here are stable for the current uses.

## Set objects

**Use:** [on-foot](../layers/on-foot/README.md). Apply it; this section only explains it.

The player on foot pushes the city's set objects (postboxes, signs, crates) the way the car does (`colliBoxSphere`'s push and
kick). An object within the player's radius (5 units) plus its own radius is pushed out of the way. When the player moves into
it, it gets a kick: the player's speed into it, times 1.8 and a walk factor (4), shared by mass. The player weighs 80 against the
cab's 2,500, so light objects fly and heavy ones barely move. The kick comes from the player's middle (5 units up), so a player in
the air passes over objects. The object is flagged as hit by the player car, and `SetObjFly` flies it and plays its hit sound.
These distances and speeds are constants a mod can change; the values here are stable for the current uses.
