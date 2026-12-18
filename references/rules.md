# Rules

Time, start and modes.

## Problems

| Problem | Description | Status | Difficulty | Use | Section |
|---|---|---|---|---|---|
| No time limit | A run that does not end on the clock | solved | easy | [time-picker](../layers/time-picker/README.md) | [Time](#time) |
| Start location | A run that starts at a chosen place of the city | solved | easy | [location](../layers/location/README.md) | [Start location](#start-location) |
| A new game mode | A mode of the mod's own in the menu, in place of one of the game's | solved | medium | [new-mode](../layers/new-mode/README.md) | [New modes](#new-modes) |

## Time

**Use:** [time-picker](../layers/time-picker/README.md). Apply it; this section only explains it.

The clock is a count at `0C1EE788` +0x0C, which `GS_GameMain` takes one from every frame of a run. With no time limit, nothing is
taken from it, and the clock's sprites aren't drawn (`Put_Remain_Time`). The money meter keeps counting, because `hudDrawTime`
still runs. The layer adds a fifth rule, NO TIME LIMIT, to the rules screen through copies of the game's rules node (`0C09DE18`)
and label table (`0C09E36C`), which have no room for it. `menuSetMode` turns it into Arcade's rules with the clock frozen.

## Start location

**Use:** [location](../layers/location/README.md). Apply it; this section only explains it.

The car starts at a drop-off area's centre (`GetStopPosCenter`, static data, so known before the car is placed). It's moved onto
the nearest course point (as `getNearLineIndexAll` finds it) and lifted 20 units, as the Arcade start is. The car faces along
that course, the way its traffic drives, level, and `init_CarMain` then sets the position and heading as it does for its own
start. The city pieces loaded first are the ones around that place. The names come from the game's own table at `0C0ED3B4`, by
city. The layer adds a LOCATION screen after the rules, with the city's own start first, and `menuSetMode` keeps the pick.

## New modes

**Use:** [new-mode](../layers/new-mode/README.md). Apply it; this section only explains it.

The layer puts the mode's item in `menuTop` (the [menus](../layers/menus/README.md) layer's table) in CRAZY BOX's place, with its
own number, 7. It opens the same rules screen as ARCADE. When the player picks a rule, `menuSetMode` calls `newModePick`, which
sets the game mode it runs on: Arcade's, or Original's with `NEW_MODE_CITY`. `newMode()` is 1 during a run of the mode, and the
mod's code checks it. To start without a rules screen, give the item the node `0C09DE08` as its child.
