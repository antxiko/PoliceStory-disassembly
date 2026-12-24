# El juego

Jackie entra en un edificio y sube hasta el ático, sala a sala. **De una sala no se sale mientras quede alguien.**

![las primeras salas](../imagenes/juego_primeras_salas.gif)

*Todas las partidas las juega un programa que solo pulsa teclas (`tools/partida.py`).*

Cuando no queda nadie, salen flechas en las salidas (`pinta_flechas`, 0x8A7B). Si te quedas parado, a los 25 segundos y medio vuelve a salir gente.

En el ático hay que ganar a todos y salir por un lado.

![edificio acabado](../imagenes/juego_edificio_acabado.gif)

## La fuerza

**No hay vidas.** Todo va en la barra POWER: empiezas con 20, y cada edificio que acabas la llena y le añade 8, hasta 60.

![la barra](../imagenes/barra_de_fuerza.png)

![perder](../imagenes/perder.gif)

## Los controles

| | Teclado | Mando |
|---|---|---|
| Moverse | flechas | palanca |
| Saltar | espacio | botón A |
| Pegar | GRAPH | botón B |
| Pausa | STOP | |

![la pausa](../imagenes/pausa.gif)

## Los golpes

- **En el suelo hay que estar quieto.** Si aprietas una dirección, Jackie anda y no pega.
- El juego echa a cara o cruz si salen patadas o puñetazos. Da igual: quitan 1 y llegan lo mismo.

![los puñetazos](../imagenes/anima_jackie_punetazos.gif) ![las patadas](../imagenes/anima_jackie_patadas.gif)

- **La patada en el aire quita 2.** Se da al bajar del salto.
- **En el aire no te toca nada.**

![la patada en el aire](../imagenes/juego_patada_en_el_aire.gif)

## Las cosas

En cada edificio hay siete, siempre en la misma sala. **Se pierden al pasar al siguiente.**

| | | |
|---|---|---|
| ![gorra](../imagenes/cosa_gorra.png) | gorra | la llevas al empezar. **Sin ella no funcionan los zapatos, el chaleco ni los guantes** |
| ![paraguas](../imagenes/cosa_paraguas.png) | paraguas | para colgarte de los agujeros del techo |
| ![zapatos](../imagenes/cosa_zapatos.png) | zapatos | saltas casi el doble |
| ![chaleco](../imagenes/cosa_chaleco.png) | chaleco | te quitan la mitad, y **el que quitaba 1 ya no quita nada** |
| ![guantes](../imagenes/cosa_guantes.png) | guantes | pegas el doble |
| ![llave](../imagenes/cosa_llave.png) | llave | abre los cofres |
| ![cofre](../imagenes/cosa_cofre.png) ![collar](../imagenes/cosa_collar.png) ![anillo](../imagenes/cosa_anillo.png) | cofre, collar y anillo | 5.000 puntos cada tesoro, al acabar |
| ![tarro](../imagenes/cosa_tarro.png) | tarro | 4 de fuerza; sale al azar |

![coger los guantes](../imagenes/juego_coge_los_guantes.gif) ![abrir el cofre](../imagenes/juego_abre_el_cofre.gif)

**La gorra se cae.** Si te dan con un arma, una de cada cinco veces la pierdes, y se queda en esa sala.

![se cae la gorra](../imagenes/juego_se_cae_la_gorra.gif)

## El agujero del techo

![por el agujero](../imagenes/juego_por_el_agujero.gif)

Con el paraguas, salta en el centro de la sala, un poco hacia el fondo. Jackie se queda colgado, y si no tocas nada, sube. Solo sirve en [algunas salas](LOS-EDIFICIOS.html).

## No hay final

![y vuelta a empezar](../imagenes/juego_y_vuelta_a_empezar.gif)

Después del sexto edificio **vuelve el primero**. Lo único que cambia es que los enemigos aguantan un golpe más cada cuatro edificios.

Si no tocas nada en el título, juega solo, moviéndose al azar.

![la demostración](../imagenes/demostracion.gif)
