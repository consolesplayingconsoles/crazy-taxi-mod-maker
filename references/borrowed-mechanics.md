# Borrowed mechanics

Mechanics on the player, built from borrowed assets: one method, and the mechanics it has brought. Borrowed assets are the
models, motions, sounds and rules a mechanic brings in from elsewhere: another game, an open-source or bought set, or the mod's
own.

## Problems

| Problem | Description | Status | Difficulty | Use | Section |
|---|---|---|---|---|---|
| Sports | A sport played in the city: its moves, what the player holds, what they send flying | known path | hard | [moves](../layers/moves/README.md) | [Sports](#sports) |
| Guns | Shooting, with weapons the player carries | known path | medium |  | [Guns](#guns) |
| Enemies | The game's people as hostile characters that take hits | known path | medium |  | [Enemies](#enemies) |
| Fighting | Hand-to-hand combat | open | hard |  | [Reactions](#reactions) |
| Flying | The player off the ground for long, and what it shows | known path | hard |  | [Flying](#flying) |

## The method

A mechanic is brought in three parts:

1. **Its borrowed assets:** another game's are read from the user's own disc at build time ([assets-on-disc.md](assets-on-disc.md)).
   Models in this game's units (1 unit about 10 cm), and in the axes of the human skeleton's bones, so the game's own motions move them;
   motions retargeted into this game's V format ([models.md](models.md#motions)).
2. **Its rules:** borrowed from another game, they're easiest to take from a decomp of that game, where its C shows how the mechanic works. For a
   Dreamcast game with no decomp, dc-decomp-kickoff can start one: it decompiles most of a game's functions on its own (over 95%
   in most games), and once enough of the game is in C, the functions behind the mechanic can be found. Without C, the rules are
   read from the machine code, which is far harder. Either way, they're rewritten as C on this game's own routines (its physics,
   its drawing, its collision). A decomp started this way is worth publishing when the user is happy to: it helps preserve the
   game and understand it, and serves translations, other mods and the tool itself.
3. **Its pieces,** each one of the parts below: what the player sends is a [projectile](#aim-and-projectiles), and what's hit [reacts](#reactions). What it keeps (ammunition, health, a score) is
   [game state](game.md#game-state).

## The mechanics

### Sports

A sport brings its moves, the things the player holds, what they send flying, and its score
([game state](game.md#game-state)). The moves are motions on the player's
skeleton ([models.md](models.md#motions)); a board or a racket is drawn at the player's feet or hand each frame, following the pose; a ball is a [projectile](#aim-and-projectiles); a fall is a [reaction](#reactions).

A sport's moves are borrowed clips, retargeted with each clip's own grip for what the player holds (a racket, a bat, a board),
measured per clip from the source's bone for it, and played at their own rate. When the sport has a ball, it leaves at the move's
hit frame, from where the held thing meets it, as a [projectile](#aim-and-projectiles), and people and
set objects it meets fly as they do from a car ([crowd.md](crowd.md#flyers)). Its sounds keep the source's choices, such as a
sound picked by the speed of a hit.

### Guns

A gun is drawn at the player's right hand each frame, following the pose, and its shots are [projectiles](#aim-and-projectiles) sent where the player aims.
What a shot hits [reacts](#reactions); ammunition and health are [game state](game.md#game-state).

This is a barebones implementation, to be taken as a starting point. Each gun has its own fire rate (frames between shots, which
is the reload for a single-shot gun), and is either automatic, firing while the button is held, or one shot a pull. Aiming holds
the right arm out along the aim. A shot leaves the muzzle for the point where the view's line meets the ground (1500 units out at
most), so it lands where the aiming dot is at any distance. Bullets fly straight with no gravity, at 10 units a frame, for 270
frames. A bullet is gone at the ground, a wall or a car, and what it hits is knocked like a ball's hits. These values are
constants a mod can change; the ones here are stable for the current uses.

### Enemies

Enemies are the game's own people: its passengers and passers-by, as they are, or drawn as borrowed characters
([models.md](models.md#on-a-game-character)). To redraw them, the character table (`mptbl_All`, 16 part pointers per character)
points at the new parts, one model per bone of the human skeleton, in the bones' axes, so the game's own motions move them. The
cabbies stay as they are. Each target can keep state of its own (hit points, damage), kept by its passenger or crowd record. The
draws ask for a character's parts each time, so a target's parts can be swapped, hidden or sent flying as its state changes. How
a hit lands and what it does follows the mod's rules ([reactions](#reactions)). This is a barebones implementation, to be taken as a starting point.

### Aim and projectiles

Aiming and projectiles are both barebones here, the camera, the controls, the dot and the shots included, and should be taken as
a starting point. While aiming, the camera sits over the player's right shoulder, and the stick turns both the view and the
player, with the tilt up and down limited. A dot at the middle of the screen shows where the aim points. A shot aims for the
point where the view's line meets the ground, so it lands on the dot at any distance. Each frame, a projectile moves by its
velocity: a bullet flies straight with no gravity, and a ball arcs, falls, bounces off the ground and walls and rolls. What it
meets is knocked: set objects fly as when the player walks into them, and passers-by fly as from a car
([crowd.md](crowd.md#flyers)).

### Reactions

An event, such as a collision or a hit, sets off a motion on the one it happens to, and maybe a change to their
[state](game.md#game-state).

Each frame, after the player moves, the code checks what they ran into: a wall, a car or somebody. The angle and the speed of the
contact decide what happens. A glancing one turns them along the wall, a slower one halves their speed, and a hard crash or a
shove plays a fall. The fall is a motion played once from its first frame, with the one before easing into it, and the player has
no control until it ends. After a crash they slide on while it plays, losing the speed they had.

### Flying

The city is built to be seen from the street: from above, its gaps show. The same holds past a fence that has collision: the
other side is not built to be reached. A mod that flies or jumps high needs a course built for it, or keeps the player on the
street side.
