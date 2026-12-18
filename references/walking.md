# Walking

Getting out of the cab and moving on foot, with the game's own moves. It stands on [player.md](player.md): the ghost taxi, the
follow camera and the feet on slopes.

## Problems

| Problem | Description | Status | Difficulty | Use | Section |
|---|---|---|---|---|---|
| Getting out and back in | The player leaves the cab and returns to it | solved | medium | [on-foot](../layers/on-foot/README.md) | [Out of the cab and back in](#out-of-the-cab-and-back-in) |
| Walking and running with the feet planted | Moving on foot without sliding | solved | medium | [on-foot](../layers/on-foot/README.md) | [Walking and running](#walking-and-running) |
| Jumping | Jumping on foot | solved | easy | [on-foot](../layers/on-foot/README.md) | [Jumping](#jumping) |
| Jumping off the car | Jumping out of the moving cab | solved | easy | [on-foot](../layers/on-foot/README.md) | [Jumping off the car](#jumping-off-the-car) |
| The game's cabbie and customer moves on the player | The game's own motions for the player on foot | solved | medium | [on-foot](../layers/on-foot/README.md) | [The game's moves on the player](#the-games-moves-on-the-player) |
| The arm up: hailing the cab | Calling the cab back | solved | easy | [on-foot](../layers/on-foot/README.md) | [Hailing](#hailing) |
| The cab pulls up in front, with retries | The cab comes to the player and stops beside them | solved | medium | [on-foot](../layers/on-foot/README.md) | [Hailing](#hailing) |
| The fare following on foot | A customer walking with the player | solved | medium | [on-foot](../layers/on-foot/README.md) | [The fare on foot](#the-fare-on-foot) |
| Alleys, stairs, marina on foot | Places on foot the city's collision does not allow | open | hard |  | [Where the player cannot go](#where-the-player-cannot-go) |

## The game's moves on the player

**Use:** [on-foot](../layers/on-foot/README.md). Apply it; this section only explains it.

The game has no player on foot, but it has people: the customers and the crowd, drawn from motion clips (the game's
`humanDraw` draws a clip's frame on a character). The player on foot is the chosen cabbie's character playing those clips:

- **walking and running:** a customer's jog clip, played in place, as moving customers do; the mod moves the player;
- **standing:** the clip's first pose, as a customer waits;
- **the arm up:** a customer holding a hand up for a cab;
- **jumping off the car:** the game's own Jump Left, from the cabbies' motions;
- **the crowd's dodges:** the jumps people make out of a car's way.

Every move below is one of these. A new move starts by looking for a clip the game already has (in Shuriken Explorer,
checked by the user by eye), before bringing one from another game ([borrowed-mechanics.md](borrowed-mechanics.md)).

## Out of the cab and back in

**Use:** [on-foot](../layers/on-foot/README.md). Apply it; this section only explains it.

Out by the driver's door (the cab's left side), and only onto ground near below it: never in the air or over water. Back in only
by the door, within reach of it on the ground (a kerb between the player and the door is no reason to stay out). On the way out the
on-foot camera takes over where the chase camera was; on the way back the chase camera starts where the on-foot camera was, and
eases to its place ([player.md](player.md#the-camera-on-another-entity)). The car gets no input while the player is out.

## Walking and running

**Use:** [on-foot](../layers/on-foot/README.md). Apply it; this section only explains it.

The stick points where to go on screen; the player turns toward it and walks, or runs with a button held. They move exactly as far as the
clip's root does each frame (root motion), so the feet stay planted at any speed. Letting go plays the clip's halt. The ground
keeps them on it, their feet follow its slope ([player.md](player.md#slopes)), and walls, cars and people push them, standing or
walking.

## Jumping

**Use:** [on-foot](../layers/on-foot/README.md). Apply it; this section only explains it.

The game has no jump motion for people. A jump is a height and a speed under gravity, with the run's stride carrying on in the
air; from standing, the player runs in the air. About a metre high. Level in the air (no slope tilt).

## Jumping off the car

**Use:** [on-foot](../layers/on-foot/README.md). Apply it; this section only explains it.

Out by the door at any speed: the game's Jump Left, moving as far as its root does, plus what is left of the car's speed, with
walls, cars and people in the way as when walking. No control until the player is up.

## Hailing

**Use:** [on-foot](../layers/on-foot/README.md). Apply it; this section only explains it.

One press: the player stands still with the arm up (the customers' hail) for a while, and a cab comes at once. It pulls up in front of them
(away from the camera, on the ground), unless one is already near: the cab the player left, or the last one hailed. Where a vehicle
already stands, it pulls up further out, a few tries; then none comes.

The hailed cab is a parked taxi drawn as the player's own cab (the game's own routine for the player car), kept alive until taken, on
screen or not. With the ghost taxi ([player.md](player.md#the-ghost-taxi)), taking it brings the player's own cab back.

## The fare on foot

**Use:** [on-foot](../layers/on-foot/README.md). Apply it; this section only explains it.

A riding customer (the customer task in its riding phase) gets out with the player and jogs behind them, in the customer's own character and the player's
gait; the seated passenger is hidden meanwhile. The drop-off zone still shows on foot ([player.md](player.md#the-camera-on-another-entity)).

## Where the player cannot go

Alleys, stairs and the marina on foot: an idea, not started.
