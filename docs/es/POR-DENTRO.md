# Por dentro

## Rehacer la ROM

La imagen no se distribuye. Con la tuya en la raíz como `policestory.rom` (32.768 bytes, sha1 `835b3e2bae1d680d7050ce188c617fbcfb326eb3`):

    make comprueba    # el sha256 del volcado
    make              # trazado, listado, reensamblado byte a byte y comprobaciones
    make test         # las pruebas (las del juego necesitan gcc y una BIOS de MSX)
    make web          # las páginas, con Jekyll

## Las cifras

| | |
|---|---|
| bytes del cartucho | 32.768 |
| de ellos, código | 6.407 |
| y datos, con nombre | 26.361 |
| bytes sin identificar | 0 |
| instrucciones | 3.321 |
| instrucciones comentadas | 1.771 (53,3 %) |
| rutinas y etiquetas | 333 |

La partida de los seis edificios son 24.654 pantallas. Cada una está pintada desde la ROM y comparada con el cartucho ejecutado: 0 puntos distintos. Todo está medido en nuestro emulador, no en un MSX. Los GIF enseñan cada pantalla ya terminada: en un MSX real los enemigos parpadearán algo.

## Sus parientes

Con ***The Protector***, también de Pony y de 1985, comparte **3.115 bytes idénticos**: 37 dibujos de Jackie, doce posturas, los efectos de sonido y el ruido de la puerta. Aquí la gorra es nueva, y también los enemigos, las salas y las músicas.

Con [Project A](https://antxiko.github.io/ProjectA-disassembly/es/), casi nada: ni un dibujo de Jackie es igual.

## Enemigos que no son sprites

Los enemigos están hechos de **piezas del fondo**, de ocho en ocho puntos: por eso se mueven a saltos (`pinta_figura`, 0x9A47). Así pueden tener dos colores en cada línea y no gastan sprites. Solo son sprites los brazos, las piernas y las armas que asoman.

Jackie sí lo es: **hasta ocho sprites a la vez** (`pinta_postura`, 0x9B63).

## La suerte depende de cuándo empieces

El azar arranca siempre en el mismo número (`azar`, 0x9968), y la presentación gasta uno en cada vuelta. Así que **la partida que te toca depende del momento en que pulses la barra**.

## La memoria

| Zona | Qué hay |
|---|---|
| 0x4100-0x64FF | los dibujos de los enemigos |
| 0x6500-0x7FFF | la copia sobrante |
| 0x8100-0x98FF | el programa |
| 0x9900-0x9F7B | las rutinas de dibujo |
| 0x9F7C-0xA5FF | la música |
| 0xA600-0xA77F | los planos de los edificios |
| 0xA800-0xAFFF | las piezas de las salas |
| 0xB000-0xB9FF | las letras y los sprites |
| 0xBA00-0xBFFF | el rótulo |
