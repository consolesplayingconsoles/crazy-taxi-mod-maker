# Tools

Generic tools a mod can borrow, so the agent does not rebuild them. Python standard library only, with plain maths, so any of them
can become a step of a browser patcher and give the same bytes.

## Building ([building.md](../references/building.md))

| Tool | What it does | Input | Output |
|---|---|---|---|
| [inplace](inplace/README.md) | The in-place build: the mod linked in the original program's filler | the original program, the layers' changes | the patched program |
| [patch](patch/README.md) | The release patch over the disc's changed sectors | the original and changed sectors | a BPS patch |

## Assets

| Tool | What it does | Input | Output | Reference |
|---|---|---|---|---|
| [textures](textures/README.md) | Twiddled, VQ-compressed textures | a picture | the texture and its table entry | [textures.md](../references/textures.md) |
| [course](course/README.md) | A course's model and collision | a heightmap or a mod's own design | the model and the collision file's records | [maps.md](../references/maps.md) |
| [mesh](mesh/README.md) | A mesh reduced to a triangle budget | a mesh | the reduced mesh | [maps.md](../references/maps.md), [models.md](../references/models.md) |

## Title

- `title/subtitle.py`: a mod's name painted under the title screen's logo (SPRCOMM.BIN), in a built-in font; the logo's
  bytes stay as they are. Used by [hello-world](../hello-world/README.md).
