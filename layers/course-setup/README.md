# course-setup

Where a run starts, the sky, and the chase camera's distance, for a course of the mod's own, in `src/mod_course.c`. Each is off
until the mod sets it, and the game's own is used.

- `courseStartSet`, `courseStartX`, `courseStartY`, `courseStartZ`, `courseStartYaw`, `courseStartPitch`: set, the cab starts
  there (Y: the ground's height), facing the yaw (65536 a turn), at the ground's incline, in every mode.
- `courseSky`: the mod's sky drawing, called in place of the city's dome.
- `courseCamScale`: the chase camera's offsets times this, when set (under 1: closer).

Needs: mod-sources. Explained in [course-setup.md](../../references/course-setup.md).
