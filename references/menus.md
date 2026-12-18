# Menus

The title, the main menu and its submenus, and the pause menu.

## Problems

| Problem | Description | Status | Difficulty | Use | Section |
|---|---|---|---|---|---|
| Adding, removing or editing main menu items | The top menu's items | solved | easy | [menus](../layers/menus/README.md) | [Main menu](#main-menu) |
| A submenu of the mod's own | A screen of choices from the top menu | solved | medium | [menus](../layers/menus/README.md) | [Submenus](#submenus) |
| Your title on the start screen | The mod's name under the logo | solved | easy | [title](../tools/README.md#title) | [Start screen title](#start-screen-title) |
| Pause menu items | The pause window's items | solved | medium | [menus](../layers/menus/README.md) | [Pause menu](#pause-menu) |

## How the game builds a menu

A menu is a **node**: its handler, its item count, then for each item the node it opens (its child) and a value function (0 for
none). The handler draws the menu each frame: `menuOpenStep`, `menuCursor`, `menuPutFrame`, `menuPutSprites`, `menuPutHelpBar`,
`putLevelCTFontAssist` (the labels), then `menuEnterStep`.

- **Labels:** a table of 44-byte records: x, y, scale, then the text (32 bytes), in the menu font (capitals).
- **The tree:** `menuDrawTree` starts from the top node (`0C09DFE8`) and walks down to the menu in front. The depth is at
  `0C2A11D8`; the item chosen at each depth is at `0C2A11DC` onwards.
- **The choice:** `menuSetMode` leaves the menu for a game: the top menu's item (0 Arcade, 1 Original, 2 Crazy Box) and the
  rules screen's.
- **No room:** the game's nodes and label tables hold exactly their items. An item more needs a copy of the node and its labels,
  and every read of the old node pointed at the copy.

## Main menu

**Use:** [menus](../layers/menus/README.md). Apply it; this section only explains it.

The layer's `menuTop` table is the top menu, in screen order: each item's label, its number and the node it opens. The number is
what the game reads: 0 ARCADE, 1 ORIGINAL, 2 CRAZY BOX, 3 OPTIONS, 4 RECORDS, 5 SAVE & LOAD, 6 EXIT. A mod's own items take 7 and
up. The cursor holds the number, as the game's does; the layer turns it into the place on screen only while it draws. So a mod
reorders, removes or renames items in the table, and the game still reads the items it knows.

The labels stand on the game's staircase: 48 across and 36 down from 176, 144, EXIT further right. An eighth item needs the steps
closed up.

## Submenus

**Use:** [menus](../layers/menus/README.md). Apply it; this section only explains it.

A submenu is a node of the mod's own: its handler, its count, and per item the node it opens. The node 0C09DE08 leaves the menu
for the game (`menuSetMode`); 0C09DE10 goes back. The handler fills its labels (`menusLabel`) and returns `menusList`, the rules
screen's steps over them. The chosen item is `MENU_CURSOR(depth)`. A top menu item opens it through `menuTop`.

## Start screen title

**Use:** [title](../tools/README.md#title). Apply it; this section only explains it.

The CRAZY TAXI logo is textures 100 to 112 of `SPRCOMM.BIN`, VQ ARGB4444, stored upside down. The tool paints the mod's name in
the transparent strip of the lower flame tiles (106 to 112), right-aligned under the TM, and keeps every logo block's bytes: the
text's blocks take the codebook entries the tiles leave free. Up to 22 characters.

## Pause menu

**Use:** [menus](../layers/menus/README.md). Apply it; this section only explains it.

The layer's `menuPause` table is the pause window's items in screen order: EXIT, RETRY, MENU, VIBRATION. Each has the node it
opens, or a value function (as VIBRATION's, `menuItemVibration`): left and right change the value while it is selected
(`menuChangeValue`), and `putMenuValue` draws it. Rows are 20 apart from y 92. VIBRATION is skipped without a vibration pack, by
its row's bit, and its OFF and ON follow its row. The pause window is opened by `SetWindow`, and `menuModeInit` and
`Pause_ExecRenderTexture1st` test for it: all three use the node built from the table.
