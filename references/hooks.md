# Hooks

The game functions the layers change or call, as the decomp names them: address, what it does, and the layer that uses it. A
name alone in the references is one of these, or another of the game's functions under the decomp's name.

A function the decomp has not named yet (a `FUN_` or `g_` name) is named in the decomp before a layer uses it.

## Changed by a layer

| Function | Address | What it does | Layer |
|---|---|---|---|
| `PutCourse_CheckPiece` | 0C04E30E | Checks the area grid at the car's position (+0x78) | [car-view](../layers/car-view/README.md) |
| `crowdSpawn` | 0C04F1E8 | Reads the car's block (+0x64) | [car-view](../layers/car-view/README.md) |
| `crowdTask` | 0C04F68A | Reads the car's block | [car-view](../layers/car-view/README.md) |
| `pedUpdate` | 0C04FA82 | Reads the car's block | [car-view](../layers/car-view/README.md) |
| `pedDodgeCheck` | 0C04FC5A | Reads the car's block | [car-view](../layers/car-view/README.md) |
| `pedGetSubwayFlag` | 0C05003C | Looks up the collision at the car's position (+0x78, +0x7C) | [car-view](../layers/car-view/README.md) |
| `pedCarNotInSubway` | 0C05008C | Looks up the collision at the car's position (+0x78) | [car-view](../layers/car-view/README.md) |
| `psgFrameState4` | 0C06FD6C | Pushes the car's matrix (+0xB4) | [car-view](../layers/car-view/README.md) |
| `psgSeatMatrix` | 0C070F7C | Multiplies by the car's matrix (+0xB4) | [car-view](../layers/car-view/README.md) |
| `psgPickExitSide` | 0C070D04 | Pushes the car's matrix (+0xB4) | [car-view](../layers/car-view/README.md) |
| `psgFaceTaxi` | 0C071048 | Takes a vector from the car's position (+0x78) | [car-view](../layers/car-view/README.md) |
| `AdvStateTitle` | 0C02C1A0 | The title screen: times out into the attract demo | [no-demo](../layers/no-demo/README.md) |
| `BigOneSwims` | 0C0738BC | Tests whether the car is under the sea level | [no-sea](../layers/no-sea/README.md) |
| `InitEffect` | 0C0364F4 | Sets up the effects, the sea level among them | [no-sea](../layers/no-sea/README.md) |
| `gameStateDrive` | 0C02C9C0 | A driving frame: the city, the people, the camera's sea test, then the HUD | [no-sea](../layers/no-sea/README.md), [empty-city](../layers/empty-city/README.md), [hud](../layers/hud/README.md) |
| `exec_loop_Replay` | 0C02D164 | A replay's frame: the car, the customers, the set objects | [empty-city](../layers/empty-city/README.md) |
| `trafficControl` | 0C04283C | The traffic and the parked cars | [empty-city](../layers/empty-city/README.md) |
| `exec_CarMain` | 0C023CF2 | The car's frame, with Original's area test | [no-route](../layers/no-route/README.md) |
| `kyakuTaskExec` | 0C024878 | A customer's ride: the route to the destination and the arrow | [no-route](../layers/no-route/README.md) |
| `kyakuInitStops` | 0C02561C | The stops at a run's start: the route lengths to them | [no-route](../layers/no-route/README.md) |
| `menuTopHandler` | 0C0406F0 | Draws the top menu | [menus](../layers/menus/README.md) |
| `menuDrawTree` | 0C04091A | Walks the menu tree from the top node | [menus](../layers/menus/README.md) |
| `SetWindow` | 0C03B698 | Opens a window: case 2 is the pause window | [menus](../layers/menus/README.md) |
| `menuModeInit` | 0C040790 | Sets up the menu mode; tests for the pause window | [menus](../layers/menus/README.md) |
| `Pause_ExecRenderTexture1st` | 0C041C14 | The pause screen's first frame; tests for the pause window | [menus](../layers/menus/README.md) |
| `windowPause` | 0C03E95C | Draws the pause window | [menus](../layers/menus/README.md) |
| `menuSetMode` | 0C03F89A | Leaves the menus for a run: the mode and the rules chosen | [time-picker](../layers/time-picker/README.md) |
| `menuRuleHandler` | 0C03FC18 | Draws the rules screen | [time-picker](../layers/time-picker/README.md) |
| `GS_GameMain` | 0C02D5EA | A run's frame: counts the time down | [time-picker](../layers/time-picker/README.md), [no-pickup-nag](../layers/no-pickup-nag/README.md) |
| `Act_Execute` | 0C060D4C | The driver's frame: their actions and lines | [no-pickup-nag](../layers/no-pickup-nag/README.md) |
| `Start_ReverseDriving` | 0C05355E | Starts a wrong-way warning: text and voice | [no-wrong-way](../layers/no-wrong-way/README.md) |
| `Start_OverArea` | 0C0535FC | Starts the other wrong-way warning: text and voice | [no-wrong-way](../layers/no-wrong-way/README.md) |
| `Put_Remain_Time` | 0C053B76 | Draws the time left | [time-picker](../layers/time-picker/README.md) |
| `Put_Default_Sprite` | 0C053B44 | The time and the gear box: a part of `hudDraw` (bit 0x20) | [hud](../layers/hud/README.md) |
| `Put_Default2_Sprite` | 0C053AC0 | The same, with the other time: a part of `hudDraw` (bit 0x10) | [hud](../layers/hud/README.md) |
| `hudDraw` | 0C052E1C | Draws the HUD, part by part | [hud](../layers/hud/README.md) |
| `init_CarMain` | 0C023696 | Puts the car at the run's start | [course-setup](../layers/course-setup/README.md) |
| `PutCourse` | 0C04D6F4 | Draws the course: the sky first | [course-setup](../layers/course-setup/README.md) |
| `camUpdate` | 0C026918 | The chase camera: its eye behind and above the car | [course-setup](../layers/course-setup/README.md) |

## Called by a layer

| Function | Address | What it does | Layer |
|---|---|---|---|
| `BigOnePut` | 0C073050 | Draws the sea at a level | [no-sea](../layers/no-sea/README.md) |
| `ExecSetObject` | 0C0382FA | The set objects' frame | [empty-city](../layers/empty-city/README.md) |
| `parkingControl` | 0C0423B4 | The parked cars | [empty-city](../layers/empty-city/README.md) |
| `trafficSectionControl` | 0C042BB0 | The traffic's sections of road | [empty-city](../layers/empty-city/README.md) |
| `menuOpenStep` | 0C03BFE2 | A menu's opening steps | [menus](../layers/menus/README.md) |
| `menuCursor` | 0C03BB48 | Moves a menu's cursor | [menus](../layers/menus/README.md), [time-picker](../layers/time-picker/README.md) |
| `menuPutFrame` | 0C03C148 | Draws a menu's frame | [menus](../layers/menus/README.md) |
| `menuPutSprites` | 0C03B192 | Draws a menu's sprites | [menus](../layers/menus/README.md) |
| `menuPutHelpBar` | 0C03C16E | Draws the help bar | [menus](../layers/menus/README.md) |
| `putLevelCTFontAssist` | 0C03C388 | Draws a menu's labels | [menus](../layers/menus/README.md), [time-picker](../layers/time-picker/README.md) |
| `menuEnterStep` | 0C03C048 | A menu's choice: enters the item's child | [menus](../layers/menus/README.md) |
| `menuItemVibration` | 0C03DA02 | The pause menu's VIBRATION value | [menus](../layers/menus/README.md) |
| `GetMenuMode` | 0C041CD8 | The mode and rules chosen in the menus | [time-picker](../layers/time-picker/README.md) |
| `Put_Remain_Time_Frame` | 0C0543FC | Draws the time's frame | [time-picker](../layers/time-picker/README.md) |
| `Put_GearBox` | 0C0569E2 | Draws the gear box | [hud](../layers/hud/README.md) |
| `pfSetFont` | 0C030F0C | Picks the text font | [hud](../layers/hud/README.md) |
| `pfSize` | 0C030FEE | The text's size | [hud](../layers/hud/README.md) |
| `pfSetZ` | 0C030FC0 | The text's depth | [hud](../layers/hud/README.md) |
| `pfColor` | 0C03102A | The text's colour, four corners | [hud](../layers/hud/README.md) |
| `pfTextPut` | 0C0608AC | Draws text at a place | [hud](../layers/hud/README.md) |
| `pfTextCenterPut` | 0C0608DE | Draws text centred on a place | [hud](../layers/hud/README.md) |
| `PutCourse_Sky` | 0C04E194 | Draws the city's sky dome | [course-setup](../layers/course-setup/README.md) |
| `nlSetScaleFactor` | 0C079EA0 | The model scale factor | [course-setup](../layers/course-setup/README.md) |

As layers are forked, their functions join these tables.
