# Secretos y fallos

## Las trampas de teclado

Funcionan jugando, y no salen en ninguna pantalla (`mira_trampas`, 0x8A13).

| | |
|---|---|
| **CTRL + F1** | todas las cosas, tesoros incluidos |
| **CTRL + F2** | más fuerza, hasta 60 |
| **CTRL + F3** | la sala se queda vacía |
| **STOP, y luego F5** | al edificio siguiente |

![CTRL + F1](../imagenes/secreto_ctrl_f1.gif) ![CTRL + F2](../imagenes/secreto_ctrl_f2.gif) ![CTRL + F3](../imagenes/secreto_ctrl_f3.gif) ![STOP y F5](../imagenes/secreto_stop_y_f5.gif)

## El que huye

El del pelo blanco vale **10.000 puntos**, y es fácil acabar el juego sin verlo. Está contado en [los enemigos](LOS-ENEMIGOS.html).

## El que se queda clavado

A veces un enemigo sale y **no se mueve**. Le pasa a los que salen hacia arriba. El juego les calcula mal el paso, porque divide un número negativo como si no lo fuera (`saca_paso`, 0x866A): en vez de subir uno, quiere bajar 63. Se queda quieto hasta que cambia de idea.

## Otros fallos

- El edificio 100 se escribe **00**.
- En el 256 sale un plano que no le toca.
- Los puntos dan la vuelta al pasar de 6.553.500.

*Estos tres los hemos provocado cambiando la memoria. Nadie ha jugado hasta ahí.*

## Un trozo del programa original

Detrás del programa quedaron unas líneas del **texto que escribió el autor** (`DATA_resto_del_fuente`, 0x94C3):

    ALL SPDE
    LD HL,59
    LD A,6
    CALL SR
    POP HL
    POP DE
    POP BC

Es lo mismo que hay, ya convertido en código, en 0x9243. Por eso sabemos que Otsuka llamaba **SPDE** y **SR** a dos de sus rutinas.

También hay un nombre de fichero, **MSXDOS SYS**, escrito como lo hace el directorio de un disquete (`DATA_resto_de_disco`, 0xBFA0). *Suposición nuestra:* se quedó en la memoria del ordenador donde se montó el cartucho.

Y **6.912 bytes repetidos**: una quinta parte de la ROM es una copia de otra parte, y no la lee nadie.

## La postura que falta

![la postura 6, aquí](../imagenes/jackie_postura_6_sin_uso.png) ![la postura 6 en The Protector](../imagenes/postura_6_en_the_protector.png)

*Arriba, como sale aquí la postura 6, que no pide nadie: sus dibujos se cambiaron por el fogonazo y la ráfaga. Debajo, con los dibujos de The Protector: Jackie agachado. Esa segunda imagen no sale de este cartucho.*

![dibujos sin uso](../imagenes/sin_uso.png)

*Y tres dibujos más que nadie usa.*

## El volcado al que le falta un punto

![el byte cambiado](../imagenes/byte_54D9.png)

*A la izquierda, el cartucho; a la derecha, el volcado con el punto borrado.*

Circula un volcado, marcado [!], al que **le falta un punto verde** en el pantalón del enemigo del pelo blanco. Es un solo byte, en 0x54D9, y no cambia nada más. Las otras nueve copias que hemos mirado lo llevan, así que aquel es casi seguro el estropeado. Esta web empezó hecha sobre él; ahora usa el que tiene el punto, el marcado (JP).

## Las copias

- **Kiri**, cinta italiana de 1988: borraron el título y las firmas, y **se dejaron una N**.
- **The Karate Kid**, cinta italiana de 1989: título nuevo, los textos en italiano y «HINOKI DAN IN» donde decía «JACKIE CHAN IN».
- Un disquete donde pone **«CRACKED BY SUPER CRACKING»**.

![Kiri](../imagenes/copia_kiri_titulo.png) ![The Karate Kid](../imagenes/copia_the_karate_kid_titulo.png)

El juego es el mismo en todas. Estas dos imágenes salen de las copias, no de nuestra ROM.
