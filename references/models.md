# Models, skeletons and motions

Characters and objects from Crazy Taxi and from other games.

## Problems

| Problem | Description | Status | Difficulty | Use | Section |
|---|---|---|---|---|---|
| A model on a game character: the player's or a customer's | A new look for a cabbie or a customer | known path | medium |  | [On a game character](#on-a-game-character) |
| A model from another Dreamcast game | A character or object taken from a Dreamcast disc | known path | medium |  | [Models](#models) |
| A model from a PS2 game | The same from a PS2 disc | known path | hard |  | [Models](#models) |
| A model from a modern format (glTF) | The same from today's tools | known path | hard |  | [Models](#models) |
| Skeleton mapping | Matching another skeleton's bones to the game's, checked by the user by eye | known path | hard |  | [Skeletons and mapping](#skeletons-and-mapping) |
| Motions on a mapped skeleton | Another game's moves on that skeleton | known path | hard |  | [Motions](#motions) |
| Compressing motions to fit Crazy Taxi's memory | Making brought motions small enough | known path | hard |  | [Compressing motions](#compressing-motions) |
| Swapping motions that are never needed together | Two sets of motions sharing one place | known path | hard |  | [Swapping motions](#swapping-motions) |
| Filling the gaps at the joints | No holes where limbs bend | solved | medium | [joint-band](../layers/joint-band/README.md) | [Joints](#joints) |
| A 2D sprite as a character | A flat picture in place of a model | open | hard |  | [Models](#models) |

## On a game character

The cabbie and the customers are game characters, drawn the same way:

- **Parts:** each character has a part table (`mptbl_All`), one model per bone. A new body replaces those parts. The cabbie has
  two entries, one in the cab and one on foot, and the driving grips (`drvUpdatePartTracks`) also need the new hands.
- **Extras:** Axel's hair and shirt are extra models drawn over his parts; hide them with their flags in `POLDC0.BIN`.
- **Bone lengths:** every character shares one set of bone lengths. Set the new body's lengths while it is drawn, and put the
  game's back after. The cab's driver draw keeps its own copy.
- **Height:** the body plays the game's motions, so it is drawn lower or higher to keep its feet on the ground.

## Models

A brought model is converted at build time, from the user's own disc or file, into the game's model format:

- **The format:** one model per bone, each in its bone's space, one record per texture. The textures go in the table the game's
  loader takes (`nlObjPutLoadTexture`): 16-byte entries {height << 16 | width, type << 8 | pixel format, data, 0}.
- **Size:** a world unit is about 10 cm.
- **Textures:** the game refused a 256 × 256 texture; 128 × 128 works.
- **From a Dreamcast game:** Ninja chunk models: vertex chunks, then strips with materials and textures. Vertices weighted between
  bones are written each frame from those bones.

- **From glTF:** a model without a skeleton has its joints measured on the mesh, at the centre of each limb where it bends. Each
  triangle goes to the bone whose segment, joint to joint, is nearest its centre. A limb takes only what lies within its
  thickness. Each limb part is turned so its segment lies along the game's bone in the standing pose, so the game's motions swing
  it the same way. Each mesh is reduced, whole, to a triangle budget; reducing it bone by bone leaves holes at the seams.
- **From a PS2 game:** each game has its own formats, read from its disc ([assets-on-disc.md](assets-on-disc.md#ps2)):
  node trees with quaternions, meshes as GS chunks (position, colour or normal, uv), linear textures with palettes in the GS's
  order (an 8-bit palette has entries 8 to 15 and 16 to 23 of every 32 swapped), where alpha 0x80 is opaque.

## Skeletons and mapping

A game character has 16 bones. `humanDraw` places them from thirteen bind offsets, each a bone's start in its parent's axes, in
this order: the head, the left arm down, the right arm, the left leg down, the right leg. A brought skeleton is mapped onto these,
bone to bone: which of its bones drives each of the game's, and where each one starts. The user checks the mapping by eye.

## Motions

Brought motions are converted at build time into the game's V format, the one `humanDraw` plays: per clip, its frame count + 1
records of 33 vectors (record 0, never drawn, is a copy of record 1).

- **Retargeting:** every frame is posed on the source skeleton. Each game bone takes the direction of the matching limb, joint to
  joint, as its +x, and its twist from the matching node's rotation. This is calibrated once, on a standing frame, against the
  game's standing pose.
- **Lengths:** the game's bone lengths stay. The pelvis height keeps the ankles as far off the ground as in the source, then lifts
  the body until no joint is closer to the ground than a limb is thick.
- **Spine:** a spine bent over several nodes becomes the game's one torso bone, from the hips to the neck.
- **Place:** motions play in place; the mod moves the body.
- **Loops:** a clip that plays round has its first frame written again at its end, so the player runs from the last frame into
  the first.
- **Size:** see [Compressing motions](#compressing-motions).

## Compressing motions

Motions brought from elsewhere are rarely the size Crazy Taxi's are. Another game's levels are smaller than the city, so it had
more memory for motions; a newer console, an open-source model or the user's own design has more again. Their skeletons move the
whole body, where the game's cabbies sit in a car. Compressing the motions is what makes them fit the memory a mod has
([game.md](game.md#memory-map)).

When the motions are too big for the RAM, frames are dropped from the clips, and the transitions between clips that the dropped
frames break are fixed. How many frames are dropped depends on the memory available, the mod's requirements and the size of the
motions.

## Swapping motions

Two sets of motions never needed at the same time share one place in memory, the other waiting on the disc: the pattern and its
lag are in [game.md](game.md#swapping-from-the-disc).

## Joints

**Use:** [joint-band](../layers/joint-band/README.md). Apply it; this section only explains it.

A brought character's parts are rigid, one per bone, so gaps open at the joints. A band of triangles across each joint closes
them. Its model is part 24 of a driver file, followed by a table that names each vertex's bone. `humanDraw`, `VSklIpPlay` and
`FcvPlayBuffer` hand each part's draw to the layer, which keeps the matrix each part is drawn at. After the last part, each band
vertex is placed at its bone's matrix, and the band is drawn, lit like the parts. Only the cabbies get the band, because it is
read from their driver file. Every other character is drawn as before.
