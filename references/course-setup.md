# Course setup

Emptying the game for a new course.

## Problems

| Problem | Description | Status | Difficulty | Use | Section |
|---|---|---|---|---|---|
| No attract demo | The title screen waits for START, no demo drive | solved | easy | [no-demo](../layers/no-demo/README.md) | [What to switch off](#what-to-switch-off) |
| No sea | Nothing counts as under the sea, however low | solved | easy | [no-sea](../layers/no-sea/README.md) | [What to switch off](#what-to-switch-off) |
| An empty city | No traffic, parked cars or set objects in Arcade | solved | easy | [empty-city](../layers/empty-city/README.md) | [What to switch off](#what-to-switch-off) |
| No city route | The arrow points straight at the destination | solved | easy | [no-route](../layers/no-route/README.md) | [What to switch off](#what-to-switch-off) |
| Start position and incline | Where the run starts, facing which way, on which slope | solved | easy | [course-setup](../layers/course-setup/README.md) | [Start position](#start-position) |
| Sky replacement | The mod's own sky in place of the city's | solved | medium | [course-setup](../layers/course-setup/README.md) | [Sky](#sky) |
| Camera scale for small rooms | The chase camera closer to the car | solved | easy | [course-setup](../layers/course-setup/README.md) | [Camera scale](#camera-scale) |

## What to switch off

**Use:** [no-demo](../layers/no-demo/README.md), [no-sea](../layers/no-sea/README.md),
[empty-city](../layers/empty-city/README.md), [no-route](../layers/no-route/README.md). Apply them; this section only explains them.

A new course still runs the city's systems. Each layer switches one off, and each is independent of the others:

- **the attract demo:** the title screen times out into a replay of a drive through the city. `no-demo` makes it wait for START.
- **the sea:** the sea is drawn and tested at a fixed level, y -1237. `no-sea` moves it to -1e9, so nothing is ever under it.
- **the city's people and cars:** in Arcade, `empty-city` stops the traffic, the parked cars and the set objects. The roads and
  parking places stay in the game's records, under the new course.
- **the route:** Original's areas and routes (`getAreaFromPos`, `navi_GetRouteDataB`, `navi_GetRouteDataC`, `navi_GetRouteYa`)
  are the city's. `no-route` skips them: the arrow takes the direct bearing, and a route's length stays the one the request gives
  ([fares.md](fares.md#destinations)).

## Start position

**Use:** [course-setup](../layers/course-setup/README.md). Apply it; this section only explains it.

`init_CarMain` puts the cab at the start the mode gives (Original's from `getReplayPoint`). The layer writes the mod's start over
it when `courseStartSet` is set: the place (`0C179144`), the heading (`0C179152`, the car moves along (sin yaw, cos yaw)), and
later the pitch (`0C179150`). The cab's centre rides about 3 units over the ground: the layer adds 4 to the ground's height, so the
cab is put on it, not dropped. A level cab put on a slope tips over as it lands: the pitch is the ground's incline at the start.

## Sky

**Use:** [course-setup](../layers/course-setup/README.md). Apply it; this section only explains it.

`PutCourse` draws the city's sky dome first (`PutCourse_Sky`, a model of the town and the sea, moved to the camera's position at
`0C179840`). With `courseSky` set, the layer calls it there instead. Draw the sky at the camera's position, so it never comes
nearer. The dome's code leaves the model scale factor at 2, and everything drawn after it is drawn with that: the layer sets it
back to 2 after the mod's sky.

## Camera scale

**Use:** [course-setup](../layers/course-setup/README.md). Apply it; this section only explains it.

The chase camera (`camUpdate`) puts its eye about 15 above and 60 behind the cab. In small rooms that eye sits
in the walls, and the cab is shown small. The layer multiplies both offsets by `courseCamScale` when it is set.
