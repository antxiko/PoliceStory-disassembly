# Secrets and bugs

## The keyboard cheats

They work while playing, and no screen mentions them (`mira_trampas`, 0x8A13).

| | |
|---|---|
| **CTRL + F1** | every item, treasures included |
| **CTRL + F2** | more strength, up to 60 |
| **CTRL + F3** | the room empties |
| **STOP, and then F5** | on to the next building |

![CTRL + F1](imagenes/secreto_ctrl_f1.gif) ![CTRL + F2](imagenes/secreto_ctrl_f2.gif) ![CTRL + F3](imagenes/secreto_ctrl_f3.gif) ![STOP and F5](imagenes/secreto_stop_y_f5.gif)

## The one who runs away

The one with the white hair is worth **10,000 points**, and it is easy to finish the game without seeing him. He is in [the enemies](THE-ENEMIES.html).

## The one who gets stuck

Sometimes an enemy comes out and **does not move**. It happens to those who come out heading upwards. The game works out their step wrongly, because it divides a negative number as if it were not (`saca_paso`, 0x866A): instead of going up one, he wants to go down 63. He stands still until he changes his mind.

## Other bugs

- Building 100 is written **00**.
- At 256 you get a plan that is not its own.
- The score wraps round past 6,553,500.

*We brought about these three by changing the memory. Nobody has played that far.*

## A piece of the original program

Behind the program a few lines were left of the **text the author wrote** (`DATA_resto_del_fuente`, 0x94C3):

    ALL SPDE
    LD HL,59
    LD A,6
    CALL SR
    POP HL
    POP DE
    POP BC

It is the same thing that is, already turned into code, at 0x9243. That is how we know that Otsuka called two of the routines **SPDE** and **SR**.

There is also a file name, **MSXDOS SYS**, written the way a floppy's directory does (`DATA_resto_de_disco`, 0xBFA0). *Our guess:* it was left in the memory of the computer where the cartridge was put together.

And **6,912 repeated bytes**: a fifth of the ROM is a copy of another part, and nothing reads it.

## The missing posture

![posture 6, here](imagenes/jackie_postura_6_sin_uso.png) ![posture 6 in The Protector](imagenes/postura_6_en_the_protector.png)

*Above, how posture 6 comes out here, which nothing asks for: its drawings were replaced by the flash and the burst. Below, with the drawings from The Protector: Jackie crouching. That second picture does not come from this cartridge.*

![unused drawings](imagenes/sin_uso.png)

*And three more drawings nobody uses.*

## The dump with a missing dot

![the changed byte](imagenes/byte_54D9.png)

*On the left, the cartridge; on the right, the dump with the dot missing.*

There is a dump going round, marked [!], that **is missing a green dot** on the trousers of the white-haired enemy. It is a single byte, at 0x54D9, and changes nothing else. The other nine copies we looked at have it, so that one is almost certainly the damaged one. This site was first made from it; now it uses the one with the dot, marked (JP).

## The copies

- **Kiri**, an Italian tape from 1988: they erased the title and the signatures, and **left an N behind**.
- **The Karate Kid**, an Italian tape from 1989: a new title, the texts in Italian and "HINOKI DAN IN" where it said "JACKIE CHAN IN".
- A floppy that says **"CRACKED BY SUPER CRACKING"**.

![Kiri](imagenes/copia_kiri_titulo.png) ![The Karate Kid](imagenes/copia_the_karate_kid_titulo.png)

The game is the same in all of them. These two pictures come from the copies, not from our ROM.
