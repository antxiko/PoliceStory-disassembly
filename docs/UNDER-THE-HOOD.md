# Under the hood

## Rebuilding the ROM

The image is not distributed. With yours in the root as `policestory.rom` (32,768 bytes, sha1 `cdaf507dba4a48b5c98850a96f61f6d2e8464e00`):

    make comprueba    # the sha256 of the dump
    make              # trace, listing, byte for byte rebuild and checks
    make test         # the tests (the ones on the game need gcc and an MSX BIOS)
    make web          # the pages, with Jekyll

The listing, the names and the comments are in Spanish.

## The figures

| | |
|---|---|
| bytes in the cartridge | 32,768 |
| of which, code | 6,407 |
| and data, named | 26,361 |
| unidentified bytes | 0 |
| instructions | 3,321 |
| commented instructions | 1,771 (53.3%) |
| routines and labels | 333 |

The game with the six buildings is 24,654 screens. Each one is painted from the ROM and compared with the cartridge running: 0 pixels of difference. Everything is measured on our emulator, not on an MSX. The GIFs show each screen once finished: on a real MSX the enemies will flicker somewhat.

## Its relatives

With ***The Protector***, also from Pony and 1985, it shares **3,115 identical bytes**: 37 drawings of Jackie, twelve postures, the sound effects and the noise of the door. Here the cap is new, and so are the enemies, the rooms and the tunes.

With [Project A](https://antxiko.github.io/ProjectA-disassembly/), almost nothing: not one drawing of Jackie is the same.

## Enemies that are not sprites

The enemies are made of **pieces of background**, eight pixels at a time: that is why they move in jumps (`pinta_figura`, 0x9A47). That way they can have two colours on each line and use up no sprites. Only the arms, legs and weapons that stick out are sprites.

Jackie is one: **up to eight sprites at once** (`pinta_postura`, 0x9B63).

## Luck depends on when you start

Chance always begins at the same number (`azar`, 0x9968), and the title screen uses one up on each turn. So **the game you get depends on the moment you press space**.

## The memory

| Zone | What is there |
|---|---|
| 0x4100-0x64FF | the drawings of the enemies |
| 0x6500-0x7FFF | the leftover copy |
| 0x8100-0x98FF | the program |
| 0x9900-0x9F7B | the drawing routines |
| 0x9F7C-0xA5FF | the music |
| 0xA600-0xA77F | the plans of the buildings |
| 0xA800-0xAFFF | the pieces of the rooms |
| 0xB000-0xB9FF | the letters and the sprites |
| 0xBA00-0xBFFF | the title |
