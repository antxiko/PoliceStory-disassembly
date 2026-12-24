#!/usr/bin/env python3
"""EL CONTENIDO de la web de este juego: lo unico que es de este juego. Las cifras las comprueba tests/test_web.py."""

NOMBRE = 'The Police Story'
EDITOR = 'Pony'
ANIO = 1985
REPOSITORIO = 'https://github.com/antxiko/PoliceStory-disassembly'
SHA1 = '835b3e2bae1d680d7050ce188c617fbcfb326eb3'
TAM = 32768
CODIGO = 6407
DATOS = 26361
RUTINAS = 333
INSTRUCCIONES = 3321
COMENTARIOS = 1771


def densidad(idioma):
    """El porcentaje comentado, con la coma o el punto de cada idioma."""
    d = "%.1f" % (100.0 * COMENTARIOS / INSTRUCCIONES)
    return d.replace(".", ",") if idioma == "es" else d


PIE_LEGAL = {'es': '<em>The Police Story</em> es un juego de Pony de 1985 para MSX. Todos los derechos sobre el juego siguen siendo de sus '
       'titulares. Este trabajo es de preservaci&oacute;n, estudio y documentaci&oacute;n, y la imagen del original no se '
       'distribuye.',
 'en': '<em>The Police Story</em> is a 1985 Pony game for the MSX. All rights in the game remain with their holders. This is '
       'preservation, study and documentation work, and the image of the original is not distributed.'}

PORTADA = {'es': {'titulo': 'The Police Story - desensamblado comentado',
        'claim': 'Jackie Chan, seis edificios y una sala detr&aacute;s de otra. Aqu&iacute; est&aacute;n <b>los seis, enteros y '
                 'con su plano</b>, los once enemigos y la partida que los pasa todos. Y sus secretos: <b>cuatro trampas de '
                 'teclado</b>, <b>un edificio que no se puede acabar sin paraguas</b> y un trozo del programa original que se '
                 'qued&oacute; dentro.',
        'ficha': ['Pony - <b>(c) 1985</b>', 'firma <b>T. Otsuka</b>', '<b>32 KB</b>', '<b>MSX</b>', 'Volcado <b>835b3e2b...</b>'],
        'aviso': '<b>Aqu&iacute; no hay capturas de otro emulador.</b> Cada imagen sale de <b>leer la ROM</b> o de '
                 '<b>ejecutarla</b> en un emulador nuestro, y las partidas est&aacute;n jugadas con las teclas.'},
 'en': {'titulo': 'The Police Story - commented disassembly',
        'claim': 'Jackie Chan, six buildings and one room after another. Here are <b>all six, whole and with their plan</b>, the '
                 'eleven enemies and the game that clears them all. And its secrets: <b>four keyboard cheats</b>, <b>a building '
                 'you cannot finish without an umbrella</b> and a piece of the original program that was left inside.',
        'ficha': ['Pony - <b>(c) 1985</b>',
                  'signed by <b>T. Otsuka</b>',
                  '<b>32 KB</b>',
                  '<b>MSX</b>',
                  'Dump <b>835b3e2b...</b>'],
        'aviso': '<b>There are no screenshots from another emulator here.</b> Every picture comes from <b>reading the ROM</b> or '
                 '<b>running it</b> on an emulator of ours, and the games are played with the keys.'}}

PAGINAS = [[('THE-GAME.html',
   'EL-JUEGO.html',
   'The game',
   'El juego',
   'the blows, the strength and the things you find',
   'los golpes, la fuerza y las cosas que se encuentran'),
  ('THE-BUILDINGS.html',
   'LOS-EDIFICIOS.html',
   'The buildings',
   'Los edificios',
   'all six, whole, and their plan',
   'los seis, enteros, y su plano'),
  ('THE-ENEMIES.html',
   'LOS-ENEMIGOS.html',
   'The enemies',
   'Los enemigos',
   'the eleven, with what they take and what they give',
   'los once, con lo que quitan y lo que dan'),
  ('THE-PICTURES.html',
   'LOS-DIBUJOS.html',
   'The pictures',
   'Los dibujos',
   "Jackie's postures, the rooms and the letters",
   'las posturas de Jackie, las salas y las letras'),
  ('THE-SOUND.html',
   'EL-SONIDO.html',
   'The sound',
   'El sonido',
   'five tunes, nine effects and the door',
   'cinco m&uacute;sicas, nueve efectos y la puerta'),
  ('THE-TEXTS.html',
   'LOS-TEXTOS.html',
   'The texts',
   'Los textos',
   'everything it says, translated, and who signs it',
   'todo lo que dice, traducido, y qui&eacute;n lo firma')],
 [('SECRETS-AND-BUGS.html',
   'SECRETOS-Y-FALLOS.html',
   'Secrets and bugs',
   'Secretos y fallos',
   'the cheats, the bugs, the leftovers and the copies',
   'las trampas, los fallos, los restos y las copias')],
 [('UNDER-THE-HOOD.html',
   'POR-DENTRO.html',
   'Under the hood',
   'Por dentro',
   'rebuilding the ROM, its relatives and the memory',
   'rehacer la ROM, sus parientes y la memoria')]]

VIEJAS = {}

LOGOTIPO = 'titulo.png'
