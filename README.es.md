# The Police Story - desensamblado comentado

*(Also [in English](README.md).)*

El desensamblado comentado de **The Police Story** (Pony Canyon, 1985) para MSX, un cartucho de 32 KB.

- **100 %** del binario explicado: 6.407 bytes de código y 26.361 de datos con nombre; ni un byte sin asignar.
- **53,3 %** de las instrucciones comentadas, 333 rutinas y etiquetas.
- El listado reensambla en el volcado **byte a byte** (`make verify`).
- Los seis edificios enteros, con su plano y lo que hay en cada sala: [LOS EDIFICIOS](docs/es/LOS-EDIFICIOS.md). Los once enemigos, uno a uno: [LOS ENEMIGOS](docs/es/LOS-ENEMIGOS.md).
- Las cuatro trampas de teclado, el enemigo que se queda clavado y el trozo de programa fuente: [SECRETOS Y FALLOS](docs/es/SECRETOS-Y-FALLOS.md).
- Cada imagen y cada sonido sale de leer la ROM o de ejecutarla en un MSX emulado por nosotros.

La web: <https://antxiko.github.io/PoliceStory-disassembly/es/>
(en inglés: <https://antxiko.github.io/PoliceStory-disassembly/>).

## Rehacerlo

La imagen del original no se distribuye. Pon la tuya en la raíz como `policestory.rom` (sha1 `835b3e2b...`) y ejecuta `make`. Los detalles están en [POR DENTRO](docs/es/POR-DENTRO.md).

## Legal

El juego es de sus titulares. La licencia de `LICENSE` cubre solo las herramientas, los comentarios, el análisis y la documentación. Lee [AVISO-LEGAL.md](AVISO-LEGAL.md).
