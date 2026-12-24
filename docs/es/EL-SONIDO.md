# El sonido

Los MP3 salen de ejecutar el motor del juego y sintetizar lo que escribe en el chip de sonido: no están grabados de un MSX.

## Las músicas

| | |
|---|---|
| La presentación | <audio controls src="../audio/musica_titulo.mp3"></audio> |
| Al empezar cada edificio | <audio controls src="../audio/musica_empezar.mp3"></audio> |
| La partida | <audio controls src="../audio/musica_partida.mp3"></audio> |
| Edificio acabado | <audio controls src="../audio/musica_edificio_acabado.mp3"></audio> |
| Perder | <audio controls src="../audio/musica_perder.mp3"></audio> |

La de la partida usa solo dos de las tres voces del MSX: la otra queda libre para los golpes.

## Los efectos

| | |
|---|---|
| Un golpe al aire | <audio controls src="../audio/fx_golpe_al_aire.mp3"></audio> |
| Un golpe que llega | <audio controls src="../audio/fx_golpe_dado.mp3"></audio> |
| Te dan | <audio controls src="../audio/fx_recibido.mp3"></audio> |
| Coger algo | <audio controls src="../audio/fx_coger.mp3"></audio> |
| La puerta | <audio controls src="../audio/fx_puerta.mp3"></audio> |

**La puerta es una grabación.** Son 3.072 puntos de un bit, un cuarto de segundo, que suenan por el altavoz de las teclas y no por el chip de sonido (`ruido_de_puerta`, 0x9700).

## Los que no suenan nunca

| | |
|---|---|
| 2 | <audio controls src="../audio/fx_sin_uso_2.mp3"></audio> |
| 3 | <audio controls src="../audio/fx_sin_uso_3.mp3"></audio> |
| 4 | <audio controls src="../audio/fx_sin_uso_4.mp3"></audio> |
| 7 | <audio controls src="../audio/fx_sin_uso_7.mp3"></audio> |
| 8 | <audio controls src="../audio/fx_sin_uso_8.mp3"></audio> |

Están en el cartucho, pero no los pide nadie. Los cinco están también en *The Protector*, el otro juego de Jackie Chan de Pony de ese año.
