# The Police Story - commented disassembly

*(También [en español](README.es.md).)*

The commented disassembly of **The Police Story** (Pony Canyon, 1985) for the MSX, a 32 KB cartridge.

- **100 %** of the binary explained: 6,407 bytes of code and 26,361 of named data; not one byte unassigned.
- **53.3 %** of the instructions commented, 333 routines and labels.
- The listing reassembles into the dump **byte for byte** (`make verify`).
- The six whole buildings, with their plan and what is in each room: [THE BUILDINGS](docs/THE-BUILDINGS.md). The eleven enemies, one by one: [THE ENEMIES](docs/THE-ENEMIES.md).
- The four keyboard cheats, the enemy that gets stuck and the piece of source code: [SECRETS AND BUGS](docs/SECRETS-AND-BUGS.md).
- Every picture and sound comes from reading the ROM or running it on an MSX emulated by us.

The site: <https://antxiko.github.io/PoliceStory-disassembly/>
(in Spanish: <https://antxiko.github.io/PoliceStory-disassembly/es/>).

## Rebuilding it

The image of the original is not distributed. Put yours in the root as `policestory.rom` (sha1 `835b3e2b...`) and run `make`. The details are in [UNDER THE HOOD](docs/UNDER-THE-HOOD.md).

## Legal

The game belongs to its rights holders. The licence in `LICENSE` covers only the tools, comments, analysis and documentation here. See [LEGAL-NOTICE.md](LEGAL-NOTICE.md).
