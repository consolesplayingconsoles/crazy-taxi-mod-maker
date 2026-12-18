# no-route

No city route on a course of the mod's: Original's areas and routes are skipped, and the arrow takes the direct bearing.

The route look-ups (`getAreaFromPos`, `navi_GetRouteDataB`, `navi_GetRouteDataC`, `navi_GetRouteYa`) are skipped; a route's
length stays the one the request gives.

Needs: the decomp. Explained in [course-setup.md](../../references/course-setup.md).
