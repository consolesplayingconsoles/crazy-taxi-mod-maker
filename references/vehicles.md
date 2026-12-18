# Vehicles

The game's cars, cable cars and trains, and taking them. It stands on [player.md](player.md): the player car, the ghost taxi
and the camera fit. The
game's traffic is described in the decomp's
[engine notes](https://github.com/consolesplayingconsoles/crazy-taxi-decomp/blob/main/docs/engine.md), "Traffic".

## Problems

| Problem | Description | Status | Difficulty | Use | Section |
|---|---|---|---|---|---|
| Taking any traffic car | The player drives a car from the traffic | solved | medium | [on-foot](../layers/on-foot/README.md) | [Taking cars](#taking-cars) |
| Car boxes (collision) | Each car's size for hits | solved | easy | [on-foot](../layers/on-foot/README.md) | [Car boxes](#car-boxes) |
| Traffic around the player on foot, stopping for them | Traffic that keeps near the player on foot and stops for them | solved | easy | [on-foot](../layers/on-foot/README.md) | [Traffic around the player](#traffic-around-the-player) |
| Flipped traffic cars blocking a road | Removing traffic cars that land on their roof | solved | easy | [on-foot](../layers/on-foot/README.md) | [Traffic around the player](#traffic-around-the-player) |
| Cable cars and the turntable | Riding the city's cable cars | solved | hard | [on-foot](../layers/on-foot/README.md) | [Cable cars](#cable-cars) |
| Driving the trains | The player drives a train | solved | medium | [on-foot](../layers/on-foot/README.md) | [Trains and trams](#trains-and-trams) |
| Trams on their rail | Trams kept on their track | solved | medium | [on-foot](../layers/on-foot/README.md) | [Trains and trams](#trains-and-trams) |

## Taking cars

**Use:** [on-foot](../layers/on-foot/README.md). Apply it; this section only explains it.

The game has one drivable car, the player's. Traffic cars are events, each run by its own executor, and each adds itself every
frame to a list of live cars (`carEntry`) that `entryCarPut` draws and then empties. Taking a traffic car does not drive it: the
player car takes its look, place, heading and tilt, and the traffic car is ended as its executor would end it (`pcarEnd`:
`KillColliObj`, `nlCloseEvent`, one car fewer; for the convoy, type 11, its trailer too). The car left behind becomes a parked car
of its type (`ParkingCarInit`; the cab is type 14). Keep the last eight, and remove one left about 60 m behind.

What can be taken: types 0 to 10 (not the convoy), the parked taxi (taking it gives the player's own cab back), the cable cars and
the trains' lead cars. Not a car on its side or roof (past about 65 degrees), nor a road car faster than the player can run. A road car
only from beside its door, where the player steps out of their own. A cable car or a train from anywhere near its box.

Placing it:

- **At rest, on the ground, with the traffic car's tilt** (traffic leans up to 23 degrees).
- **The tyre records reset.** Each wheel keeps where it was last frame, and its ground check sweeps from there. Seed them at the
  new place as `init_CarMain` does.
- **Cars touching it go.** Two traffic cars may stand touching.
- **The look:** the body from the car type's table entry, drawn after the traffic, where the traffic's colour tint applies (the
  player car is drawn in a lighting state that ignores it); the wheels drawn at its axles, as `putCarModel` draws them. The
  physics keeps the cab's wheel positions. The model set has 16 entries, not 8: `putPlayerCarByView` reads up to index 13 when
  the car is seen head-on.
- **The driver's seat** moves to the same distance behind the front axle as in the cab. The
  camera fits the new size ([player.md](player.md#camera-fit)).
- **A car may be ended twice.** The list is taken before the executors run; a car its executor ended that frame is still on it.
  Check the car is still on the event list before ending it.

## Car boxes

**Use:** [on-foot](../layers/on-foot/README.md). Apply it; this section only explains it.

The game's box table (ColliObjBoxSimpleTbl, 15 entries: half-width, height, front, back) goes by a car type's collision kind,
read from the type's table entry (`+0xA0`), not by type. The
cable cars and the trains have no entry: give the cable cars a box of their own (13 wide each side, 40 high, 45 each way)
and a train its axles' reach plus a margin.

The boxes answer three questions: pushing a player on foot out of a car (out of the nearest side or end), finding the car beside
the player's door, and whether a place is free (a hailed cab, a taken car).

## Traffic around the player

**Use:** [on-foot](../layers/on-foot/README.md). Apply it; this section only explains it.

`trafficControl` places traffic around a point it keeps ahead of the player car, and every frame `calcCheck` ends the cars
farther than the traffic radius (plus 30) from that point. The mod moves that point to the player right after `trafficControl` rebuilds it. With the
[ghost taxi](player.md#the-ghost-taxi) the car is already under the player.

Traffic stops for what is on its road: `entryCarPut` rebuilds the course occupancy grid every frame, and a moving car brakes at a
taken point ahead (`pcarDrive`), and honks after standing a while. The mod adds the player's point on the road
(`courseStatusEntry`), so cars stop for them as for a car.

A flipped traffic car (on its side or roof: `carBalanceRoll`'s flag, or the body's roll) blocks its road for good, and the cars
behind it jam and honk. End one once it is about 40 m from the player.

## Cable cars

**Use:** [on-foot](../layers/on-foot/README.md). Apply it; this section only explains it.

The cable cars (type 15) run in the Arcade city: `CableControlInit` puts two on each of courses 288 and 289, with a control event
(`cableControlExec`) that runs the turntables at the ends of the line. A cable car is a physical car (`cableCarExec`) that follows
its course (`cableCarDrive`): it slows near the end, stops three points before it, and waits for the control to turn the table
before it moves onto the linked course, back the other way.

The control keeps a state per line (course 289 is line 0, 288 line 1): 0 waiting, 1 turning to the arriving rail, 2 turned and
waiting, 3 to 6 busy with a tram. The game turns a table when its occupancy grid shows a tram coming; it does not know the one the
player drives, so the mod makes the same change: within 16 points of the end, from state 0 to 1, half a turn on, aimed at the
arriving rail's last segment. The player's tram waits 10 points short until the line reads 2.

The turntable by hand: stopped wholly on the table, the player swirls the stick to turn it. The mod sets the line busy (3), and the
game leaves the angle alone. The spin carries on, a rail within about 10 degrees pulls the table in, and lined up it snaps: the
tram goes on that rail from the table's centre. A rail's first point is 64 to 83 units short of the centre. Stepping out mid-turn gives the table back: state 2 if it is turned to the arriving rail, else 0.

## Trains and trams

**Use:** [on-foot](../layers/on-foot/README.md). Apply it; this section only explains it.

**Trains.** The Original city has them: `trainControlInit` puts lead cars of type 16 on courses 315 and 316 and of type 19 on 317
and 318 (`TrainCarInit`), and `TrainInit` adds the carriages behind, of the next types. Only the lead cars can be boarded. The
train stays the game's: `trainCarExec` runs its physics, steering along its course and sounds, and the carriages follow
(`trainExec`). Only its gas and brake become the player's: one call after `trainCarDrive`, which sets them from the stations and
signals, replaces them from R and L, in the same range. While the player rides, the player car is gone (no collision: the train
would hit it) and copies the lead car's place, velocity and speed, so the camera, the gear box and the dive out read the train.
Stepping out leaves the train to the game. The game reuses its records: check the lead car is still a live train every frame.

**Trams.** Here a cable car the player drives is called a tram. The player car takes its look and runs along the rail by the mod's
own movement, not the game's physics, so it never leaves the rail, even with the player beside it.
The rail is a course: a list of points (x, y, z) and a count, in the game's course table. The tram's place is a
point and a share of the way to the next.

- R is the gas, L the brake, A reverse and B drive, as the cab's gears; the gear box shows the tram's gear.
- It stops two points before either end of its rail (the game's own stop is the third from the end).
- Its tilt follows the rail's slope, eased (the game's pitch is minus the slope).
- It is held behind another tram on its rail, and before a table not yet turned to it.
- The chase camera sits low and far back, to show the tram's rear, not only its roof.
- Stepping out, it stops dead on its rail. Its height above the rail is not a car's rest height: do not sample it as one.
