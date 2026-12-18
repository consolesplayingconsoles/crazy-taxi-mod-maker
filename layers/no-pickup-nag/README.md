# no-pickup-nag

The game no longer tells the player to pick someone up, in text or voice.

Two places: the message that comes every 10 seconds with an empty cab (`hudShowPickUpNag`: its text, its voice and the driver's
line), and the driver's line with 10 and 5 seconds left on the clock (`Act_Execute`).

Needs: the decomp. Explained in [hud.md](../../references/hud.md#nags).
