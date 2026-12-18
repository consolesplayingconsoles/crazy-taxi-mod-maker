# patch

Makes a mod's release patch: a BPS over the disc sectors the build changed. The patch's source is the original sectors it reads,
then any files made at patch time from the player's other games; its target is the changed sectors. No run of bytes from those
other games may be in the patch itself: the tool checks it and writes no patch otherwise. Explained in
[building.md](../../references/building.md).
