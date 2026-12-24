#!/usr/bin/env python3
"""Una camara para la partida: cada vez que el cartucho ejecutado (tools/maquina.py) llama a una de sus rutinas de dibujo, se repite aqui desde la
ROM con tools/pinta.py; y en cada vuelta del juego se comparan las dos pantallas, punto a punto. Guarda lo pintado desde la ROM con el cuadro del MSX.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pinta as P  # noqa: E402
from maquina import BUCLE, TITULO  # noqa: E402

NEGRO = bytes([0, 0]) + bytes(range(2, 256))                           # el 0 (transparente) y el 1 son el mismo negro
LETRA, FIGURA, LOSETA, SPRITE, BORRA_F, BORRA_L = 0x99E5, 0x9A47, 0x9A91, 0x9B11, 0x9E82, 0x9ED3
LIMPIA, LIMPIA_T, FONDO_T, ROTULO, SUELO, PARED, BARRE, SIN_SPRITES = 0x846A, 0x86C3, 0x86EA, 0x86F5, 0x84AD, 0x855B, 0x8A43, 0x8A53
DIBUJAN = (LETRA, FIGURA, LOSETA, SPRITE, BORRA_F, BORRA_L, LIMPIA, LIMPIA_T, FONDO_T, ROTULO, SUELO, PARED, BARRE, SIN_SPRITES)
# cuando se mira: la vuelta del juego, la del titulo, subir o caer por el agujero, la muerte, la pausa y las esperas
MIRAN = (BUCLE, TITULO, 0x836D, 0x8BAD, 0x89EC, 0x8A0B, 0x8B0B, 0x8B2E, 0x8B52, 0x8C0C)


class Camara:
    """Se pone en marcha en el arranque (0x401E), en el titulo o con la VRAM de otra camara."""

    def __init__(self, m, titulo=False):
        self.m, self.p = m, P.Pintor()
        self.vistas = self.distintos = 0
        self.t, self.malas, self.graba = [], [], True
        if titulo:
            self.p.titulo()

    def paso(self, *finales):
        """Hasta la proxima mirada; la devuelve. Si antes pasa por una de `finales`, se para ahi y la devuelve."""
        m = self.m
        ev = set(DIBUJAN + MIRAN + finales)
        while True:
            q = m.hasta(*ev, tope=2000)
            if q is None:
                raise RuntimeError("el juego se ha parado en %04X" % m.z.pc)
            if q in DIBUJAN:
                self.dibuja(q)
            if q in MIRAN:
                self.ve()
            if q in finales or q in MIRAN:
                return q

    def hasta(self, *finales, tope=100000):
        for _ in range(tope):
            q = self.paso(*finales)
            if q in finales:
                return q
        raise RuntimeError("no llega")

    def vueltas(self, n):
        for _ in range(n):
            self.hasta(BUCLE)

    def dibuja(self, q):
        p, z, e = self.p, self.m.z, bool(self.m.mem[0xF002])
        if q == LETRA:
            p.letra(z.a, z.hl, z.b, z.c)
        elif q == FIGURA:
            p.figura(z.a, z.b, z.c, e)
        elif q == LOSETA:
            p.loseta(z.a, z.b, z.c, e)
        elif q == SPRITE:
            p.sprite(z.a, z.b, z.c, z.e, z.hl, e)
        elif q == BORRA_F:
            p.borra(z.b, z.c, 3, 4)
        elif q == BORRA_L:
            p.borra(z.b, z.c, 2, 2)
        elif q in (LIMPIA, LIMPIA_T):
            p.limpia()
        elif q == FONDO_T:
            p.pon(P.COLOR, b"\x80" * 0x1800)
        elif q == ROTULO:
            for i, f in enumerate(P.F.rotulo()):
                p.pon((4 + i << 8) + 0x38, f)
        elif q == SUELO:
            p.suelo()
        elif q == PARED:
            p.pared(self.m.mem[0xF042])
        elif q == BARRE:
            for h in range(4, 18):
                p.pon(P.COLOR + (h << 8) + 0x20, bytes(0xC0))
        elif q == SIN_SPRITES:
            p.sin_sprites()

    def ve(self):
        if not self.m.vr[1] & 0x40:                                    # la pantalla, apagada
            return
        ix = P.rapido(self.m, self.p.v)
        self.vistas += 1
        a, b = ix.translate(NEGRO), self.m.indices().translate(NEGRO)
        if a != b:
            k = sum(x != y for x, y in zip(a, b))
            self.distintos += k
            if len(self.malas) < 50:
                self.malas.append((self.m.cuadro, k, ix, bytes(self.m.indices())))
        if self.graba:
            self.t.append((self.m.cuadro, ix))


def gif(t, ruta, corte=None, escala=1, fin=None, pausa=0):
    """[(cuadro del MSX, indices)] a un GIF al ritmo del MSX: 60 cuadros por segundo, en centesimas acumuladas. `corte`: (x0, y0, x1, y1)."""
    from PIL import Image
    t = list(t)
    fin = fin or t[-1][0] + 6
    ims, ini = [], []
    for c, ix in t:
        im = P.imagen(ix)
        if corte:
            im = im.crop(corte)
        if escala > 1:
            im = im.resize((im.width * escala, im.height * escala), Image.NEAREST)
        if ims and ims[-1].tobytes() == im.tobytes():
            continue
        ims.append(im)
        ini.append(c)
    c0 = ini[0]
    cs = [round((c - c0) * 100 / 60) for c in ini + [fin]]
    dur = [max(2, b - a) * 10 for a, b in zip(cs, cs[1:])]
    dur[-1] += pausa * 10
    ims[0].save(ruta, save_all=True, append_images=ims[1:], duration=dur, loop=0, optimize=False, disposal=1)
    return len(ims), sum(dur) / 1000
