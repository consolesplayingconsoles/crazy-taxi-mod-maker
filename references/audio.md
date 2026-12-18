# Audio

Voices, music and sound effects.

## Problems

| Problem | Description | Status | Difficulty | Use | Section |
|---|---|---|---|---|---|
| Voices off | Silencing the cabbies' and customers' voices | solved | easy | [voices](../layers/voices/README.md) | [Voices](#voices) |
| Music volume | Setting the music's level | solved | easy | [voices](../layers/voices/README.md) | [Music](#music) |
| Sounds from another game in free slots | Playing another game's sounds where the game has room | known path | medium |  | [Sounds from other games](#sounds-from-other-games) |
| Picking the right sound (the user's ears) | Finding the sound wanted among many: the user listens | known path | easy |  | [Sounds from other games](#sounds-from-other-games) |

## Voices

**Use:** [voices](../layers/voices/README.md). Apply it; this section only explains it.

`Voice_Request(voice, ch, …)` queues a voice on a channel (16-byte slots at `0C2AEBE0`). During a run (MainMode 1), it already
drops every channel but 0 while `0C2A4E50` is set. The layer adds its own switch, `voicesOff`, to that test, and puts it as
VOICES in the pause menu.

## Music

**Use:** [voices](../layers/voices/README.md). Apply it; this section only explains it.

The music's level is the byte at `0C1EE80C`, the options' setting scaled. `volumeToDb` turns a level into `ADXT_SetOutVol`'s
0.1 dB units (0 is off). A level set from it eases in and out at 0.1 dB a frame. These values are constants a mod can change.

## Sound packs

The game's sound driver plays DTPK packs, as its own `SNDDCn.BIN` are. A pack is loaded with `nlsndPackLoad(pack, port)` into
sound memory, where it stays, and a sound is played with `Sound_Request(se << 16 | bank << 8 | 0xA9, channel)`. A mod's pack takes
what the game leaves free: port 6, a bank id none of the game's packs has (24), and a pack number of its own (0x18). Sound memory
is nearly full, so a pack can be trimmed to the samples it plays: every table stays, and the other samples point at one short
silent sample.

## Sounds from other games

A sound's file and format are found with the steps in [Unknown formats](assets-on-disc.md#unknown-formats). Sega's Dreamcast games
keep a sound's samples in the sound chip's own 4-bit ADPCM, so the samples go across as they are. Only the file around them
differs, and it's rewritten as a DTPK pack. Levels don't carry over: each sound's level (0 to 127 in the pack) is set again for
this game, and checked by ear. Which sound is the one wanted is decided by the user's ears: in Shuriken Explorer when the game is
on its list; otherwise the agent plays the candidates to them.
