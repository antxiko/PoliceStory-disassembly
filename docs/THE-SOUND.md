# The sound

The MP3s come from running the game's own sound engine and synthesising what it writes to the sound chip: they are not recorded from an MSX.

## The tunes

| | |
|---|---|
| The title | <audio controls src="audio/musica_titulo.mp3"></audio> |
| At the start of each building | <audio controls src="audio/musica_empezar.mp3"></audio> |
| Playing | <audio controls src="audio/musica_partida.mp3"></audio> |
| Building cleared | <audio controls src="audio/musica_edificio_acabado.mp3"></audio> |
| Losing | <audio controls src="audio/musica_perder.mp3"></audio> |

The one while playing uses only two of the MSX's three voices: the other is left free for the blows.

## The effects

| | |
|---|---|
| A blow in the air | <audio controls src="audio/fx_golpe_al_aire.mp3"></audio> |
| A blow that lands | <audio controls src="audio/fx_golpe_dado.mp3"></audio> |
| You are hit | <audio controls src="audio/fx_recibido.mp3"></audio> |
| Picking something up | <audio controls src="audio/fx_coger.mp3"></audio> |
| The door | <audio controls src="audio/fx_puerta.mp3"></audio> |

**The door is a recording.** It is 3,072 one-bit points, a quarter of a second, played through the keyboard speaker and not the sound chip (`ruido_de_puerta`, 0x9700).

## The ones that never play

| | |
|---|---|
| 2 | <audio controls src="audio/fx_sin_uso_2.mp3"></audio> |
| 3 | <audio controls src="audio/fx_sin_uso_3.mp3"></audio> |
| 4 | <audio controls src="audio/fx_sin_uso_4.mp3"></audio> |
| 7 | <audio controls src="audio/fx_sin_uso_7.mp3"></audio> |
| 8 | <audio controls src="audio/fx_sin_uso_8.mp3"></audio> |

They are in the cartridge, but nothing asks for them. All five are also in *The Protector*, Pony's other Jackie Chan game of that year.
