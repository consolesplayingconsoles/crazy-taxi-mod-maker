# Fares

Customers and destinations: where the game keeps them, how a fare goes from waiting to the drop-off, and putting fares on maps that
are not the city.

## Problems

| Problem | Description | Status | Difficulty | Use | Section |
|---|---|---|---|---|---|
| Placing customers | Where customers wait on the mod's course | solved | medium | [fares](../layers/fares/README.md) | [Placing](#placing) |
| Random placing | Customers and stops in random places each run | solved | easy | [fares](../layers/fares/README.md) | [Random places](#random-places) |
| Changing destinations | Where each customer wants to go | solved | easy | [fares](../layers/fares/README.md) | [Destinations](#destinations) |
| Hiding destination details off the original cities | No landmark card naming the city's places on another map | solved | easy | [fares](../layers/fares/README.md) | [Destination details](#destination-details) |
| The maximum number | How many customers a run has | solved | easy | [fares](../layers/fares/README.md) | [How many](#how-many) |
| Muting the voices (see audio.md, menus.md) | Customers silent | solved | easy | [voices](../layers/voices/README.md) | [Muting](#muting) |
| Other things as fares | Any game character as a customer | solved | medium | [fares](../layers/fares/README.md) | [Other things as fares](#other-things-as-fares) |

## How the game runs a fare

Two kinds of record make the fares:

- **the requests:** a table of customers, 0x28 bytes each, walked by count; a request whose `+0` is -1 is skipped. `+0` is the request's state, `+4` its character,
  `+8` the spot where it waits (x, y, z, in the city's coordinates), `+0x14` its course point (Arcade), `+0x18` three destination
  stop ids and `+0x1C` the route lengths to them. `exec_KyakuMain` picks the table by mode and `ReverseMode` (`0C17948C`): Arcade's 246 at
  `0C0DB008` (202 at `0C0DD678` when `ReverseMode` is 1), Original's 246 at `0C0DF608` (`0C0E1C78` reversed), a short one per Crazy
  Box game. The decomp names these tables `kyakuStops0`, `kyakuStops0Rev`, `kyakuStops1` and `kyakuStops1Rev`: they are the
  requests here, not the stops below;
- **the stops:** the places customers want to go, polygons in the executable (up to 33), one list per game and mini game. One
  table is the one the game tests (`0C0ED974`), another the one it draws the ring and curtain from (`0C0ED9C8`); the counts are at
  `0C0ED9D4`. `init_KyakuMain` reads them at a run's start (`kyakuInitStops`).

Every frame `exec_KyakuMain` walks the requests. A waiting one (state 0) starts its customer when the car is horizontally nearer
than the spawn distance (`kyakuSpawnDist`: 1100, or 700 in Original; set by `init_KyakuMain`). In Arcade the car must also be no
more than 8 course points past the request's own; Original tests half the list each frame, odd or even in turn. Starting is
`kyakuTaskStart`: a customer task (`kyakuTaskExec` as its event), its character from `kyakuCharaTbl`, set down on the spot.

The task's ride phase (`+0x174`) is the fare's life:

- **0 and 1, waiting and boarding:** the customer waits at the spot and reacts as the car nears. They board when the car is near
  the spot (under 500, under the despawn distance, and under a radius that shrinks for a long trip), nearly stopped (speed at most
  0.15) and at a height within 50 of the spot. Only the car's position counts.
- **2, riding:** the target of the bearing and the distance is the destination; arrival (`kyakuInDestArea`) needs the car inside
  the destination's drop radius, nearly stopped and not turning.
- **3:** out of time, the customer gets out on the way.
- **4 and on:** paid and dropped off: the get-out, the drop-off camera, then the task closes.

The customer itself is a `tagPASSENGER` at task `+0x1C`, with its own states and motions (`Psg_Init`, `Psg_Execute`). Its
layout and states are in the decomp's
[engine.md](https://github.com/consolesplayingconsoles/crazy-taxi-decomp/blob/main/docs/engine.md), "Passengers (customers)".

## Placing

**Use:** [fares](../layers/fares/README.md). Apply it; this section only explains it.

On a map that is not the city, both kinds of record are rewritten at a run's start, before `init_KyakuMain` reads them (from
`gameState0`, before `init_CarMain`):

- **the stops:** each one a regular polygon at a new place, written to both tables (the tested one and the drawn one). Each corner
  stands on the ground below it (`GetCollision2D`). This is the mod's `ctPlaceStop`, in the
  [fares](../layers/fares/README.md) layer.
- **the customers:** they are not the stops. Each request carries its own spot at `+8`, so each placed fare gets a spot on the
  ground there; the requests not used are sent a million units away, where no customer is ever started.

The game's own tests then have to fit the new ground. The [fares](../layers/fares/README.md) layer widens
the boarding and drop-off speed limit from 0.15 to 2.0 and the boarding height from 50 to 200. Every place must be one the cab can reach: a random point of a map can be in a pit, a sealed room or against a
wall. Take the places from a list written at build time: floor reachable from the start, clear of the walls.

## Random places

**Use:** [fares](../layers/fares/README.md). Apply it; this section only explains it.

Random placing is the mechanism of [Placing](#placing) with a random pick: each run, the request table's pick-up spots (and the
stops) are rewritten onto reachable ground before `init_KyakuMain` reads them. Which places are picked is a rule each mod tunes
for its own map and play.

The seed mixes in the SH-4's timer (TMU0's counter, `0xFFD8000C`), which keeps counting whatever the game does.

An example rule: for each fare, of 64 random reachable places, the one farthest from the fares already
placed; its destinations at least a least trip away ([Destinations](#destinations)). Its numbers are the knobs: how many tries,
how the spread is measured, the least trip, how many fares. Another rule uses every place once: the places list shuffled, the fares taking the first ones
and the stops the next; places near the cab's start are passed over. A fixed least distance between fares is another
criterion.

## Destinations

**Use:** [fares](../layers/fares/README.md). Apply it; this section only explains it.

A request names three destination stops. `kyakuTaskStart` takes one of them by the time (the customer frame counter over 600,
modulo 3) when the customer is started. The route length to it (`+0x1C`) sets how hard the boarding
is: the longer the trip, the smaller the radius the car must stop in.

A mod writes the three ids and lengths itself, among its stops at least a least trip away (the farthest ones, if fewer are): the
mod's `ctDestinations`, in the [fares](../layers/fares/README.md) layer. The lengths there are straight distances: the fare and the time follow them.

The ride needs one more change, in `kyakuTaskExec`. Once the customer is aboard, the game aims the bearing and the distance (the
arrow's colour, the drop-off test, the stop's area) along the city's roads: Arcade follows its road line three points ahead,
and the other paths go by the city's waypoints. On another map those are far away. The fares layer aims at the
destination itself, at the car's height, from the riding phase on; before that the target is the waiting customer, as the game
has it.

## Destination details

**Use:** [fares](../layers/fares/README.md). Apply it; this section only explains it.

The destination card (the picture, the name and the distance of a place of the city) is drawn by `PutLandmark` every frame from
`exec_KyakuMain`, and chosen by `SetLandmark` as the customer gets in (Original). Its ids name landmarks of the disc's archive:
on another map they are the wrong places. The fares layer drops both calls.

## How many

**Use:** [fares](../layers/fares/README.md). Apply it; this section only explains it.

The maximum is the request table's count: 246 in Arcade and Original, 202 in Arcade reversed (the Crazy Box's are a handful
each). A mod picks its count
and the rest are sent far away ([Placing](#placing)); keep it between 1 and 246. With fewer places than
fares, only as many are placed as there are places.

## Muting

**Use:** [voices](../layers/voices/README.md). Apply it; this section only explains it.

Voices go through `Voice_Request(voice, channel, ...)`. Channel 0 is the announcer's and the menu's; the cabbie's and the
customers' lines play on the channels after it. With cabbies that are not the game's, return early for any other channel: the
customers keep their motions and go quiet. Sounds and the menu option are in [audio.md](audio.md) and [menus.md](menus.md).

## Other things as fares

**Use:** [fares](../layers/fares/README.md). Apply it; this section only explains it.

A fare is drawn as its character: `kyakuTaskStart` passes the request's character to `Psg_Init`. Swap that argument and every
customer is something else, with the game's own waiting, boarding and riding. Putting another model on a customer's character works
as for the player's: [models.md](models.md#on-a-game-character).
