# on-foot

One setup, with parts in several areas, all needed to make Crazy Taxi a third-person walking game:

- **Out of the cab:** the taxi kept as a ghost (not drawn, no collision, silent, under the player); out by the door, or jumping
  out of the moving car; back in at the driver's door; hailing the cab, which pulls up in front, with retries.
- **On foot:** walking, running, jumping, feet on slopes, the game's moves on the player.
- **The camera:** the follow camera; the chase camera fitted to each vehicle, and looking up a steep slope.
- **The people:** people hit by a car or by the player are thrown; they dodge and push; customers storm off away from the
  cabbie; street furniture is pushed; a riding fare walks along.
- **The traffic:** cars stop for the player and block them; flipped cars are removed.
- **Vehicles:** taking any traffic car (each car's box), the trains, the trams on their rail, the cable cars and the turntable.

Its code is in several files, one per area, to make it easier to read. A mod can change any part for its needs; a change means
testing the setup again.

Needs: mod-sources, car-view, pad. Explained in [walking.md](../../references/walking.md), [crowd.md](../../references/crowd.md),
[vehicles.md](../../references/vehicles.md).
