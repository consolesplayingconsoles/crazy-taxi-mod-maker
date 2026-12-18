# menus

The top menu and the pause menu as tables, and a list submenu helper, in `src/mod_menus.c`.

- `menuTop`: the top menu's items in screen order: label, the item's number (the cursor value the game reads: 0 ARCADE to 6 EXIT; a
  mod's own take 7 and up) and the node it opens. Add, remove, rename or reorder items by editing it.
- `menuPause`: the pause menu's items in screen order: text, the node it opens or a value function (as VIBRATION's). Rows are
  20 apart from y 92; VIBRATION's OFF and ON follow its row.
- `menusList(labels, n, title)`: a list submenu's steps, as the rules screen's; `menusLabel` fills a label;
  `MENU_CURSOR(depth)` is the item chosen at a depth.

The game's `menuTopHandler` draws `menuTop`, `menuDrawTree` starts from the node built from it, and the pause window is the node
built from `menuPause`.

Needs: mod-sources. Explained in [menus.md](../../references/menus.md).
