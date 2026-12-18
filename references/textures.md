# Textures

The game's textures and bringing others.

## Problems

| Problem | Description | Status | Difficulty | Use | Section |
|---|---|---|---|---|---|
| Texture formats (VQ, twiddled) | How the Dreamcast stores pictures | solved | medium | [textures](../tools/textures/README.md) | [Formats](#formats) |
| Texture slots for a mod | Where the mod's textures go | solved | medium | [textures](../tools/textures/README.md) | [Slots](#slots) |
| Freeing slots between runs | Giving the room back at a run's end | solved | medium | [textures](../tools/textures/README.md) | [Slots](#slots) |
| Mapping textures onto a model | Getting a brought model's textures right, checked by the user by eye | known path | medium |  | [Bringing textures](#bringing-textures) |

## Formats

Textures are twiddled (texels in Morton order) and mostly VQ-compressed: a codebook of 256 entries of 2 × 2 texels, then one byte
per 2 × 2 block. A 64 × 64 VQ texture is 3 KB. A texture table entry is 16 bytes: {height << 16 | width, type << 8 | pixel
format, data, 0}; VQ ARGB4444 is 0x302. For low-contrast pictures (plaster, asphalt), find the codebook at full precision and cut
it to 4 bits only at the end. Cutting first gives coloured blotches. The user checks the game's own textures in Shuriken
Explorer, and brought ones by eye, from sample pictures.

## Slots

The game has 3001 texture slots (`nlInitCommonTexture`), 8 bytes each, starting with a use count. The city's textures sit from
slot 2000 up. A mod's textures go in a free run of slots searched from the top down to 2500: one placed among the city's came out
red, the game's dummy texture. A texture's slot is its number plus the offset `nlSetCommonTextureOffset` sets; put the offset
back after loading, because the game's text finds its texture through it.

The game frees every texture when the city loads, so a mod loads its textures at each run's start (`gameState0`, before
`init_CarMain`). To free its own textures during a run, the mod calls `gdc_CourseTexFreeOnce` for each one, with the offset set as
it was when they were loaded.

## Bringing textures

A brought model's textures are converted with it at build time, each into the game's format ([Formats](#formats)), and each
record of the model names its texture. A single-colour material becomes a small flat texture. The user checks the mapping by eye,
from sample pictures.
