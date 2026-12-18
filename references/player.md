# Replacing the player

What any mod that changes the player meets, whatever replaces the cab: a character on foot, another vehicle, a model from another
game. These are Crazy Taxi problems: the game is built around one drivable car, and much of it reads that car.

## Problems

| Problem | Description | Status | Difficulty | Use | Section |
|---|---|---|---|---|---|
| The game reads one fixed car | The game's code reads the taxi's block, so another body needs it redirected | solved | medium | [car-view](../layers/car-view/README.md) | [The player car and carView](#the-player-car-and-carview) |
| The ghost taxi: kept alive, invisible and silent, following | The taxi kept running while the player is out of it | solved | medium | [on-foot](../layers/on-foot/README.md) | [The ghost taxi](#the-ghost-taxi) |
| Engine audio and effects off | No engine sound or exhaust when the player is not a car | solved | easy | [on-foot](../layers/on-foot/README.md) | [Engine audio and effects](#engine-audio-and-effects) |
| Camera on another entity | The camera follows something else than the taxi | solved | medium | [on-foot](../layers/on-foot/README.md) | [The camera on another entity](#the-camera-on-another-entity) |
| Camera fit to the vehicle's size | The camera's distance follows the vehicle's size | solved | medium | [on-foot](../layers/on-foot/README.md) | [Camera fit](#camera-fit) |
| Slope camera | The camera on steep ground | solved | easy | [on-foot](../layers/on-foot/README.md) | [Slopes](#slopes) |
| Feet angle on slopes | Feet that follow the ground | solved | easy | [on-foot](../layers/on-foot/README.md) | [Slopes](#slopes) |
| The camera inside a vehicle's body | Keeping the camera out of the body it follows | solved | medium | [on-foot](../layers/on-foot/README.md) | [The eye inside a body](#the-eye-inside-a-body) |
| Look-around camera | The player looks around with the stick | known path | easy |  | [Look-around](#look-around) |
| Aiming a weapon or tool, built on look-around | Aiming where the player looks | known path | medium |  | [Look-around](#look-around) |
| A top-down camera | The camera above the player, looking down | solved | medium | [top-down](../layers/top-down/README.md) | [Top-down](#top-down) |
| Teleporting | The player moved to another place at once | solved | easy | [teleport](../layers/teleport/README.md) | [Teleporting](#teleporting) |

## The player car and carView

**Use:** [car-view](../layers/car-view/README.md). Apply it; this section only explains it.

The game has one drivable car, the player's (its block, `Car_Data` at `0C1790CC`), and reads it by that fixed address in
many places. A mod that moves the player away from the car first makes those reads go through a pointer, the mod's `carView`,
which starts as the taxi so the game plays as it did, and points it at a stand-in (a record that holds the player's place) when
the player is not the car. The layer swaps the reads that mean "where the player is": the course pieces loaded around them, the
people (spawning, walking, dodging, the subway) and the passengers (the seat, getting out, facing the taxi); the list is in its
README. Every other read still means the car itself. A mod that needs more swaps reads each place the C uses the taxi's address
and asks whether it means "the car" or "the player".

## The ghost taxi

**Use:** [on-foot](../layers/on-foot/README.md). Apply it; this section only explains it.

The game reacts to the taxi. 41 of its functions read the taxi's block directly, and most of the world is built around where it
is:

- **the city:** the pieces around it are loaded and drawn (`exec_CarMain`'s map requests, `PutCourse_CheckPiece`);
- **traffic:** cars are placed and removed around it (`trafficControl`);
- **the crowd:** people and waiting customers appear around it (`crowdSpawn`, `crowdTask`), and dodge it (`pedDodgeCheck`,
  `pedUpdate`);
- **fares:** a customer's hail, boarding and ride are tested against it (`exec_KyakuMain`, `psgEnterState3`, `psgFrameState1`);
- **the arrow:** it points from it to the destination (`InitArrow`, `ExecArrow`, `Exec_Remain_Arrow`);
- **the camera:** every camera starts from it or follows it (`initCamera`, `camUpdate`, `ExecAdvCameraChase`);
- **the sea fog**, the effects and the replay read it too (`Exec_SeaFog`, `ExecEffect`, `replay`).

So the player car is never removed: left behind, it keeps loading, spawning and pointing around the wrong place. Bring it with
the player instead, and all of that follows the player for free. When the player leaves it far behind (or the mod replaces it
from the start) it becomes a **ghost**:

- not drawn (the player car's and the cabbies' draw calls skip it);
- no collision (its collision object is killed: the game's `KillColliObj`);
- silent (below);
- kept on the ground under the player, at rest, heading their way, every frame: what the game keeps around the car is then around
  the player.

The mod can bring it back as the cab (hailing it) by turning the ghost off where the player stands. See
[walking.md](walking.md#hailing).

## Engine audio and effects

**Use:** [on-foot](../layers/on-foot/README.md). Apply it; this section only explains it.

The car's engine has four voices (`init_CarSound`); a ghost's are turned down to nothing (`nlsndIcsControl(voice, 0x10A5, 0)`).
Its engine sound and effects (`exec_CarSound`, `ExecEffect`: skids, crashes, smoke; `ExecSpark`) are skipped while it is a ghost:
it stands where the player is, so the walls and cars around the player would count as its hits, and the skid and crash marks
`ExecEffect` reads are cleared unheard.

## The camera on another entity

**Use:** [on-foot](../layers/on-foot/README.md). Apply it; this section only explains it.

The game's chase camera (`camUpdate`) follows the player car. To follow something else, run the game's camera, then the mod's own
part (one call swapped for the mod's `modCamera`, in the [on-foot](../layers/on-foot/README.md) layer): when the player is not the car, the mod places the eye and the look-at itself
and the car gets no input. The follow camera that works keeps the game's own chase mechanics: the eye keeps its distance from the
target, dragged along from wherever it is (not spun around), and both points ease to their goals.

Moving from one camera to another (stepping into a car) eases too: start both points where the previous camera had them and let
the chase camera bring them to its own places. Cut only when the eye's way would pass through the car's body.

The customers' drop-off zone is drawn only in some camera modes (`kyakuTaskExec`'s test): a mod showing it on foot answers that
test as one of those modes.

## Camera fit

**Use:** [on-foot](../layers/on-foot/README.md). Apply it; this section only explains it.

The chase camera's eye sits at the same height and distance for every car (15 up, 60 behind the centre): right for the cab, inside
a bus's view. Its constants (`camUpdate`: eye up, eye back, aim up, aim ahead) are made the mod's values, set for each vehicle
from its box: as far above its top and behind its back as for the cab. A tall vehicle (the ice box) raises the aim too.

## Slopes

**Use:** [on-foot](../layers/on-foot/README.md). Apply it; this section only explains it.

- **The camera:** the game's target follows the car's pitch only as far as the car tilts, and a steep street hid the road ahead.
  On a steep slope the target rises (uphill) or sinks (downhill) with it past a threshold. The game's pitch is minus the slope
  (nose up is negative).
- **The feet:** a character stands along the ground under both feet: sample the ground a stride apart, ahead and behind, pitch to
  that slope, eased, and no steeper than 45 degrees. Level while jumping.

## The eye inside a body

**Use:** [on-foot](../layers/on-foot/README.md). Apply it; this section only explains it.

On foot, a vehicle between the player's head and the eye (a bus, a truck, a cable car beside the player) puts the eye inside its body.
On the console that can be more than the graphics chip takes: the picture freezes while the music goes on. Bring the eye in front
of the body, a step short of it, as for a wall. The same holds when stepping into a car: never start the eye inside its body.

## Look-around

Hold a button to look around: the stick turns the heading and tilts the view, over the player's shoulder and closer than the
follow camera. A wall between the head and the eye brings the eye in. Letting go eases back to the follow camera from where the
look left it.

Look-around is the base for aiming anything: a weapon, a tool, a thrown or swung object. While aiming, the view's line (from the
eye, along the view) is the aim: the target is where it meets the ground or a body, up to a range; a mark at the view's centre
shows it; the player stands and faces the view, in an aim pose. A thrown or hit object can follow the same line: with a
racket, a trigger past half swings, and the ball starts on the view's line beside the racket and arcs back onto it where it meets
the ground. Weapons and rackets are in [borrowed-mechanics.md](borrowed-mechanics.md).

## Top-down

**Use:** [top-down](../layers/top-down/README.md). Apply it; this section only explains it.

The game's own view mode 3 looks down from above. The layer tilts it, and a button steps through the views: the game's regular
camera, then the top view tilted, then steeper.

The top view is one of the game's own camera modes, left from development: with a pad in the third port, Start and then A, B, X
or Y switch the camera between them in the stock game. The game has 12 modes (0 to 11). Mode 3 (`camSetMode(3)`) looks 73
degrees down, from 600 units off a point 120 ahead of the cab, with a 60-degree field of view, turning with the cab. The layer
adapts it: `camUpdate` reads mode 3's pitch and distance from the layer's values (45 degrees and 1000 units for the tilted view),
and the player's own pad steps through the views on Y, read from the "pressed this frame" byte (`0C1EE26E`) and then cleared so
the horn does not sound. A mod can change it further, or use the game's other modes.

## Teleporting

**Use:** [teleport](../layers/teleport/README.md). Apply it; this section only explains it.

The player is moved to another place at once, with everything that follows them, when they cross a line or reach a place: for
example a tunnel that leaves one edge of a map and comes in at the other.

Move the car's position (`Car_Data` +0x78, `0C179144`) and the copy the game keeps beside it (`0C179158`) together, by the same
amount, and keep the speed. Moving both at once means nothing in the game sees the car cross the distance in one step.
