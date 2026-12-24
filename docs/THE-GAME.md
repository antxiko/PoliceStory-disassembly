# The game

Jackie goes into a building and climbs to the penthouse, room by room. **You cannot leave a room while anybody is left.**

![the first rooms](imagenes/juego_primeras_salas.gif)

*All the games are played by a program that only presses keys (`tools/partida.py`).*

When nobody is left, arrows appear at the exits (`pinta_flechas`, 0x8A7B). If you hang around, after 25 and a half seconds more people come out.

In the penthouse you have to beat everyone and leave by one side.

![building cleared](imagenes/juego_edificio_acabado.gif)

## The strength

**There are no lives.** It all goes on the POWER bar: you start with 20, and each building you clear fills it and adds 8, up to 60.

![the bar](imagenes/barra_de_fuerza.png)

![losing](imagenes/perder.gif)

## The controls

| | Keyboard | Joystick |
|---|---|---|
| Move | arrows | stick |
| Jump | space | button A |
| Strike | GRAPH | button B |
| Pause | STOP | |

![the pause](imagenes/pausa.gif)

## The blows

- **On the ground you have to stand still.** If you press a direction, Jackie walks and does not strike.
- The game tosses a coin to choose kicks or punches. It makes no difference: they take 1 and reach just as far.

![the punches](imagenes/anima_jackie_punetazos.gif) ![the kicks](imagenes/anima_jackie_patadas.gif)

- **The kick in the air takes 2.** You do it on the way down from a jump.
- **In the air nothing touches you.**

![the kick in the air](imagenes/juego_patada_en_el_aire.gif)

## The things

In each building there are seven, always in the same room. **You lose them on going to the next.**

| | | |
|---|---|---|
| ![cap](imagenes/cosa_gorra.png) | cap | you have it at the start. **Without it the shoes, the vest and the gloves do not work** |
| ![umbrella](imagenes/cosa_paraguas.png) | umbrella | to hang from the holes in the ceiling |
| ![shoes](imagenes/cosa_zapatos.png) | shoes | you jump almost twice as high |
| ![vest](imagenes/cosa_chaleco.png) | vest | you lose half as much, and **whoever took 1 now takes nothing** |
| ![gloves](imagenes/cosa_guantes.png) | gloves | you hit twice as hard |
| ![key](imagenes/cosa_llave.png) | key | opens the chests |
| ![chest](imagenes/cosa_cofre.png) ![necklace](imagenes/cosa_collar.png) ![ring](imagenes/cosa_anillo.png) | chest, necklace and ring | 5,000 points for each treasure, at the end |
| ![jar](imagenes/cosa_tarro.png) | jar | 4 of strength; it comes out at random |

![picking up the gloves](imagenes/juego_coge_los_guantes.gif) ![opening the chest](imagenes/juego_abre_el_cofre.gif)

**The cap falls off.** If you are hit with a weapon, one time in five you lose it, and it stays in that room.

![the cap falls off](imagenes/juego_se_cae_la_gorra.gif)

## The hole in the ceiling

![through the hole](imagenes/juego_por_el_agujero.gif)

With the umbrella, jump in the middle of the room, a little towards the back. Jackie hangs there, and if you touch nothing, he goes up. It only works in [some rooms](THE-BUILDINGS.html).

## There is no ending

![and back to the start](imagenes/juego_y_vuelta_a_empezar.gif)

After the sixth building **comes the first again**. The only thing that changes is that enemies take one more blow every four buildings.

If you touch nothing on the title screen, it plays by itself, moving at random.

![the demo](imagenes/demostracion.gif)
