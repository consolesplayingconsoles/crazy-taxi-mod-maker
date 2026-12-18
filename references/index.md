# Index

Every known problem, with its file. The planning step searches this.

Names in the references: a name alone is the game's own function, as the decomp names it (see [hooks.md](hooks.md)). A name
of the mod's own always says so and links the layer it is in.

| Problem | Description | Status | Difficulty | Use | File |
|---|---|---|---|---|---|
| Where a mod's code and data can live (memory and disc pockets) | The free room in RAM and on the disc | solved | medium |  | [game.md](game.md) |
| Arcade, Original and Crazy Box: what differs in RAM | What each mode loads, and where | known path | medium |  | [game.md](game.md) |
| Swapping data from the disc | Data never needed together shares one place in memory; the rest waits on the disc | known path | hard |  | [game.md](game.md) |
| The mod's own game state | Everything a run keeps for the player and others, seen or not | open | medium |  | [game.md](game.md) |
| A mod heap on free RAM | Memory the mod can allocate | solved | easy | [mod-heap](../layers/mod-heap/README.md) | [game.md](game.md) |
| Building the decomp untouched | The starting point: the game from the decomp's C, unchanged | solved | easy | [decomp](https://github.com/consolesplayingconsoles/crazy-taxi-decomp) | [building.md](building.md) |
| A mod as layers over the decomp | A mod as small patches applied in order | solved | easy | [hello-world](../hello-world/README.md) | [building.md](building.md) |
| Adding the mod's own C files to the build | The mod's code in its own files, built with the game's | solved | easy | [mod-sources](../layers/mod-sources/README.md) | [building.md](building.md) |
| Editing a layer as a source tree | Changing a layer in files, not in its patch | solved | easy | [hello-world](../hello-world/README.md) | [building.md](building.md) |
| An in-place build of the original program | The original game, changed only where the mod needs | solved | medium | [inplace](../tools/inplace/README.md) | [building.md](building.md) |
| A change the in-place build cannot read from the C | What has to be done by hand for an in-place build | known path | hard | [inplace](../tools/inplace/README.md) | [building.md](building.md) |
| A release patch (BPS) and what it may hold | Shipping the mod as a patch of the user's own disc | solved | medium | [patch](../tools/patch/README.md) | [building.md](building.md) |
| The same patch from every machine | Builds that give the same bytes everywhere | solved | medium | [patch](../tools/patch/README.md) | [building.md](building.md) |
| A native build, to test without an emulator | The game as a PC program, for quick tests | solved | medium | [decomp](https://github.com/consolesplayingconsoles/crazy-taxi-decomp) | [building.md](building.md) |
| The game reads one fixed car | The game's code reads the taxi's block, so another body needs it redirected | solved | medium | [car-view](../layers/car-view/README.md) | [player.md](player.md) |
| The ghost taxi: kept alive, invisible and silent, following | The taxi kept running while the player is out of it | solved | medium | [on-foot](../layers/on-foot/README.md) | [player.md](player.md) |
| Engine audio and effects off | No engine sound or exhaust when the player is not a car | solved | easy | [on-foot](../layers/on-foot/README.md) | [player.md](player.md) |
| Camera on another entity | The camera follows something else than the taxi | solved | medium | [on-foot](../layers/on-foot/README.md) | [player.md](player.md) |
| Camera fit to the vehicle's size | The camera's distance follows the vehicle's size | solved | medium | [on-foot](../layers/on-foot/README.md) | [player.md](player.md) |
| Slope camera | The camera on steep ground | solved | easy | [on-foot](../layers/on-foot/README.md) | [player.md](player.md) |
| Feet angle on slopes | Feet that follow the ground | solved | easy | [on-foot](../layers/on-foot/README.md) | [player.md](player.md) |
| The camera inside a vehicle's body | Keeping the camera out of the body it follows | solved | medium | [on-foot](../layers/on-foot/README.md) | [player.md](player.md) |
| Look-around camera | The player looks around with the stick | known path | easy |  | [player.md](player.md) |
| Aiming a weapon or tool, built on look-around | Aiming where the player looks | known path | medium |  | [player.md](player.md) |
| A top-down camera | The camera above the player, looking down | solved | medium | [top-down](../layers/top-down/README.md) | [player.md](player.md) |
| Teleporting | The player moved to another place at once | solved | easy | [teleport](../layers/teleport/README.md) | [player.md](player.md) |
| Getting out and back in | The player leaves the cab and returns to it | solved | medium | [on-foot](../layers/on-foot/README.md) | [walking.md](walking.md) |
| Walking and running with the feet planted | Moving on foot without sliding | solved | medium | [on-foot](../layers/on-foot/README.md) | [walking.md](walking.md) |
| Jumping | Jumping on foot | solved | easy | [on-foot](../layers/on-foot/README.md) | [walking.md](walking.md) |
| Jumping off the car | Jumping out of the moving cab | solved | easy | [on-foot](../layers/on-foot/README.md) | [walking.md](walking.md) |
| The game's cabbie and customer moves on the player | The game's own motions for the player on foot | solved | medium | [on-foot](../layers/on-foot/README.md) | [walking.md](walking.md) |
| The arm up: hailing the cab | Calling the cab back | solved | easy | [on-foot](../layers/on-foot/README.md) | [walking.md](walking.md) |
| The cab pulls up in front, with retries | The cab comes to the player and stops beside them | solved | medium | [on-foot](../layers/on-foot/README.md) | [walking.md](walking.md) |
| The fare following on foot | A customer walking with the player | solved | medium | [on-foot](../layers/on-foot/README.md) | [walking.md](walking.md) |
| Alleys, stairs, marina on foot | Places on foot the city's collision does not allow | open | hard |  | [walking.md](walking.md) |
| Reading buttons, stick and triggers (held, pressed this frame) | The pad's state in the mod's code | solved | easy | [pad](../layers/pad/README.md) | [controls.md](controls.md) |
| A trigger as a button | Pressing a trigger past a point counts as a press | solved | easy | [pad](../layers/pad/README.md) | [controls.md](controls.md) |
| The stick also sets the d-pad's bits | Why the stick moves what the d-pad does | solved | easy | [pad](../layers/pad/README.md) | [controls.md](controls.md) |
| Other controls on foot than in the car | A button doing one thing driving and another walking | solved | medium | [on-foot](../layers/on-foot/README.md) | [controls.md](controls.md) |
| A game button taken for the mod (its press cleared) | A button the game uses, given to the mod | known path | easy |  | [controls.md](controls.md) |
| Free buttons for the mod's own actions | Which buttons the game leaves unused | known path | easy |  | [controls.md](controls.md) |
| Vibration (Puru Puru) | Rumble from the mod | open | medium |  | [controls.md](controls.md) |
| Placing customers | Where customers wait on the mod's course | solved | medium | [fares](../layers/fares/README.md) | [fares.md](fares.md) |
| Random placing | Customers and stops in random places each run | solved | easy | [fares](../layers/fares/README.md) | [fares.md](fares.md) |
| Changing destinations | Where each customer wants to go | solved | easy | [fares](../layers/fares/README.md) | [fares.md](fares.md) |
| Hiding destination details off the original cities | No landmark card naming the city's places on another map | solved | easy | [fares](../layers/fares/README.md) | [fares.md](fares.md) |
| The maximum number | How many customers a run has | solved | easy | [fares](../layers/fares/README.md) | [fares.md](fares.md) |
| Muting the voices (see audio.md, menus.md) | Customers silent | solved | easy | [voices](../layers/voices/README.md) | [fares.md](fares.md) |
| Other things as fares | Any game character as a customer | solved | medium | [fares](../layers/fares/README.md) | [fares.md](fares.md) |
| Taking any traffic car | The player drives a car from the traffic | solved | medium | [on-foot](../layers/on-foot/README.md) | [vehicles.md](vehicles.md) |
| Car boxes (collision) | Each car's size for hits | solved | easy | [on-foot](../layers/on-foot/README.md) | [vehicles.md](vehicles.md) |
| Traffic around the player on foot, stopping for them | Traffic that keeps near the player on foot and stops for them | solved | easy | [on-foot](../layers/on-foot/README.md) | [vehicles.md](vehicles.md) |
| Flipped traffic cars blocking a road | Removing traffic cars that land on their roof | solved | easy | [on-foot](../layers/on-foot/README.md) | [vehicles.md](vehicles.md) |
| Cable cars and the turntable | Riding the city's cable cars | solved | hard | [on-foot](../layers/on-foot/README.md) | [vehicles.md](vehicles.md) |
| Driving the trains | The player drives a train | solved | medium | [on-foot](../layers/on-foot/README.md) | [vehicles.md](vehicles.md) |
| Trams on their rail | Trams kept on their track | solved | medium | [on-foot](../layers/on-foot/README.md) | [vehicles.md](vehicles.md) |
| Adding, removing or editing main menu items | The top menu's items | solved | easy | [menus](../layers/menus/README.md) | [menus.md](menus.md) |
| A submenu of the mod's own | A screen of choices from the top menu | solved | medium | [menus](../layers/menus/README.md) | [menus.md](menus.md) |
| Your title on the start screen | The mod's name under the logo | solved | easy | [title](../tools/README.md#title) | [menus.md](menus.md) |
| Pause menu items | The pause window's items | solved | medium | [menus](../layers/menus/README.md) | [menus.md](menus.md) |
| Hiding HUD parts (clock, gear box) | Taking parts of the HUD off screen | solved | easy | [hud](../layers/hud/README.md) | [hud.md](hud.md) |
| Showing the mod's own state | Lives, health or a level drawn as the HUD draws its own | open | medium |  | [hud.md](hud.md) |
| Printing your own text (a name, a mode) | The mod's own words on screen | solved | easy | [hud](../layers/hud/README.md) | [hud.md](hud.md) |
| No pick-up nag | The game doesn't tell the player to pick someone up, in text or voice | solved | easy | [no-pickup-nag](../layers/no-pickup-nag/README.md) | [hud.md](hud.md) |
| No wrong-way warning | No text or voice when the cab faces away from the route | solved | easy | [no-wrong-way](../layers/no-wrong-way/README.md) | [hud.md](hud.md) |
| Pictures on the HUD | The mod's own pictures drawn over the HUD | open | medium |  | [hud.md](hud.md) |
| Voices off | Silencing the cabbies' and customers' voices | solved | easy | [voices](../layers/voices/README.md) | [audio.md](audio.md) |
| Music volume | Setting the music's level | solved | easy | [voices](../layers/voices/README.md) | [audio.md](audio.md) |
| Sounds from another game in free slots | Playing another game's sounds where the game has room | known path | medium |  | [audio.md](audio.md) |
| Picking the right sound (the user's ears) | Finding the sound wanted among many: the user listens | known path | easy |  | [audio.md](audio.md) |
| Texture formats (VQ, twiddled) | How the Dreamcast stores pictures | solved | medium | [textures](../tools/textures/README.md) | [textures.md](textures.md) |
| Texture slots for a mod | Where the mod's textures go | solved | medium | [textures](../tools/textures/README.md) | [textures.md](textures.md) |
| Freeing slots between runs | Giving the room back at a run's end | solved | medium | [textures](../tools/textures/README.md) | [textures.md](textures.md) |
| Mapping textures onto a model | Getting a brought model's textures right, checked by the user by eye | known path | medium |  | [textures.md](textures.md) |
| A model on a game character: the player's or a customer's | A new look for a cabbie or a customer | known path | medium |  | [models.md](models.md) |
| A model from another Dreamcast game | A character or object taken from a Dreamcast disc | known path | medium |  | [models.md](models.md) |
| A model from a PS2 game | The same from a PS2 disc | known path | hard |  | [models.md](models.md) |
| A model from a modern format (glTF) | The same from today's tools | known path | hard |  | [models.md](models.md) |
| Skeleton mapping | Matching another skeleton's bones to the game's, checked by the user by eye | known path | hard |  | [models.md](models.md) |
| Motions on a mapped skeleton | Another game's moves on that skeleton | known path | hard |  | [models.md](models.md) |
| Compressing motions to fit Crazy Taxi's memory | Making brought motions small enough | known path | hard |  | [models.md](models.md) |
| Swapping motions that are never needed together | Two sets of motions sharing one place | known path | hard |  | [models.md](models.md) |
| Filling the gaps at the joints | No holes where limbs bend | solved | medium | [joint-band](../layers/joint-band/README.md) | [models.md](models.md) |
| A 2D sprite as a character | A flat picture in place of a model | open | hard |  | [models.md](models.md) |
| PS2 disc patterns | How PS2 games pack their files, as learned bringing characters from a PS2 game | known path | medium |  | [assets-on-disc.md](assets-on-disc.md) |
| Analysing an unknown format | Working out a file format no tool reads yet | known path | hard |  | [assets-on-disc.md](assets-on-disc.md) |
| A map from another game | Another game's level as the course | known path | hard |  | [maps.md](maps.md) |
| A map from a heightmap | A terrain from a height image | solved | medium | [course](../tools/course/README.md) | [maps.md](maps.md) |
| A map built at build time (open data) | A course made from public map data | known path | hard |  | [maps.md](maps.md) |
| A level from scratch | A course of the mod's own design | solved | hard | [course](../tools/course/README.md) | [maps.md](maps.md) |
| Indoors | Rooms with ceilings | known path | hard |  | [maps.md](maps.md) |
| Cliffs on a brought map | Steep ground that traps the car, and getting it out | known path | hard |  | [maps.md](maps.md) |
| Walls on a brought map | Walls that hold the car and the camera, indoors as well as out | known path | hard |  | [maps.md](maps.md) |
| Doors on a brought map | Its doors replaced by their frames, so the way stays open | known path | medium |  | [maps.md](maps.md) |
| Portals that stream in areas | Portal lines that move the player between areas | open | hard |  | [maps.md](maps.md) |
| No attract demo | The title screen waits for START, no demo drive | solved | easy | [no-demo](../layers/no-demo/README.md) | [course-setup.md](course-setup.md) |
| No sea | Nothing counts as under the sea, however low | solved | easy | [no-sea](../layers/no-sea/README.md) | [course-setup.md](course-setup.md) |
| An empty city | No traffic, parked cars or set objects in Arcade | solved | easy | [empty-city](../layers/empty-city/README.md) | [course-setup.md](course-setup.md) |
| No city route | The arrow points straight at the destination | solved | easy | [no-route](../layers/no-route/README.md) | [course-setup.md](course-setup.md) |
| Start position and incline | Where the run starts, facing which way, on which slope | solved | easy | [course-setup](../layers/course-setup/README.md) | [course-setup.md](course-setup.md) |
| Sky replacement | The mod's own sky in place of the city's | solved | medium | [course-setup](../layers/course-setup/README.md) | [course-setup.md](course-setup.md) |
| Camera scale for small rooms | The chase camera closer to the car | solved | easy | [course-setup](../layers/course-setup/README.md) | [course-setup.md](course-setup.md) |
| Grindable ledges from the city's walls and fences | The city's edges as rails for tricks | solved | hard | [ledges](../layers/ledges/README.md) | [level-edits.md](level-edits.md) |
| No time limit | A run that does not end on the clock | solved | easy | [time-picker](../layers/time-picker/README.md) | [rules.md](rules.md) |
| Start location | A run that starts at a chosen place of the city | solved | easy | [location](../layers/location/README.md) | [rules.md](rules.md) |
| A new game mode | A mode of the mod's own in the menu, in place of one of the game's | solved | medium | [new-mode](../layers/new-mode/README.md) | [rules.md](rules.md) |
| Two players | Two people playing at once | open | hard |  | [multiplayer.md](multiplayer.md) |
| People hit by a car fly | A hit sends people off: the base for weapons | solved | medium | [on-foot](../layers/on-foot/README.md) | [crowd.md](crowd.md) |
| Dodging | People jump out of the way of the player on foot | solved | medium | [on-foot](../layers/on-foot/README.md) | [crowd.md](crowd.md) |
| Customers storming off | A waiting customer the player walks into gives up | solved | easy | [on-foot](../layers/on-foot/README.md) | [crowd.md](crowd.md) |
| Set objects pushed | The player on foot pushes the city's objects | solved | medium | [on-foot](../layers/on-foot/README.md) | [crowd.md](crowd.md) |
| Proper flying animations | People flying with their own motion, not the game's | open | hard |  | [crowd.md](crowd.md) |
| Sports | A sport played in the city: its moves, what the player holds, what they send flying | known path | hard | [moves](../layers/moves/README.md) | [borrowed-mechanics.md](borrowed-mechanics.md) |
| Guns | Shooting, with weapons the player carries | known path | medium |  | [borrowed-mechanics.md](borrowed-mechanics.md) |
| Enemies | The game's people as hostile characters that take hits | known path | medium |  | [borrowed-mechanics.md](borrowed-mechanics.md) |
| Fighting | Hand-to-hand combat | open | hard |  | [borrowed-mechanics.md](borrowed-mechanics.md) |
| Flying | The player off the ground for long, and what it shows | known path | hard |  | [borrowed-mechanics.md](borrowed-mechanics.md) |
| Finding where the game stopped | The stop traced to its function | solved | medium | the decomp's step 9 tools | [debugging.md](debugging.md) |

Status: **solved** (a layer or tool in this skill, or the decomp itself, does it), **known path** (done before, with effort: the file says how), **open** (never done, or failed: the file says why).
