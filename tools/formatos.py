#!/usr/bin/env python3
"""Los datos del cartucho, tal como los lee su codigo."""
import os

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
with open(os.path.join(RAIZ, "policestory.rom"), "rb") as _f:
    ROM = _f.read()


def B(a, n=1):
    return ROM[a - 0x4000:a - 0x4000 + n]


def W(a):
    return ROM[a - 0x4000] | ROM[a - 0x3FFF] << 8


# ------------------------------------------------------------------ los dibujos
N_FIGURAS, N_LOSETAS, N_SPRITES = 0x2F, 0x1D, 0x40


def _vuelta(b):
    """0x9E5E: los ocho bits del byte, al reves."""
    return int("{:08b}".format(b)[::-1], 2)


def figura(n, espejo=False):
    """0x9A47: 24 x 32. Devuelve (4 filas de 24 patrones, 4 filas de 24 colores)."""
    d = B(0x4100 + 0xC0 * n, 0xC0)
    p, c = [d[24 * i:24 * i + 24] for i in range(4)], [d[96 + 24 * i:120 + 24 * i] for i in range(4)]
    if espejo:                                                         # 0x9D98: se cambian de lado las casillas; solo se le da la vuelta al patron
        p = [bytes(_vuelta(b) for b in f[16:] + f[8:16] + f[:8]) for f in p]
        c = [f[16:] + f[8:16] + f[:8] for f in c]
    return p, c


def loseta(n, espejo=False):
    """0x9A91: 16 x 16. (2 filas de 16 patrones, 2 filas de 16 colores)."""
    d = B(0xA800 + 0x40 * n, 0x40)
    p, c = [d[0:16], d[16:32]], [d[32:48], d[48:64]]
    if espejo:                                                         # 0x9DE4
        p = [bytes(_vuelta(b) for b in f[8:] + f[:8]) for f in p]
        c = [f[8:] + f[:8] for f in c]
    return p, c


def letra(n):
    """0x99E5: 8 x 8."""
    return B(0xAF00 + 8 * n, 8)


def sprite(n, espejo=False):
    """0x9B11: 16 x 16, los 32 bytes como los quiere el VDP."""
    d = B(0xB200 + 32 * n, 32)
    if espejo:                                                         # 0x9E44
        d = bytes(_vuelta(b) for b in d[16:] + d[:16])
    return d


def rotulo():
    """0x86F5: las diez filas de 18 casillas del titulo."""
    return [B(0xBA00 + 0x90 * i, 0x90) for i in range(10)]


# ------------------------------------------------------------------ Jackie, sprite a sprite
def postura(n):
    """0x9B63: 32 bytes por postura, desde 0x9BD8: la caja (dy, dx) y hasta siete sprites (dx, dy, color, dibujo) hasta 0xFF.
    El color 9 se cambia por el de 0xF003 (5). dy = 0xC1: fuera de la pantalla."""
    d = B(0x9BD8 + 32 * n, 32)
    o, i = [], 4
    while d[i] != 0xFF:
        o.append(tuple(d[i:i + 4]))
        i += 4
    return d[0], d[1], o


# ------------------------------------------------------------------ los edificios
class Edificio:
    """0x87F4: 64 bytes por edificio desde 0xA600; cuatro de atajo y 9 por planta."""

    def __init__(self, n):
        d = B(0xA600 + 64 * n, 64)
        self.n, self.plantas = n, 2 + (n + 1 >> 1)                     # 0x87A5
        self.atajo = ((d[1], d[0]), (d[3], d[2])) if d[0] or d[1] else None    # (planta, sala) y (planta, sala)
        self.salas = [list(d[4 + 9 * p:13 + 9 * p]) for p in range(self.plantas)]


EDIFICIOS = [Edificio(n) for n in range(6)]
IZQUIERDA, SUBE, BAJA, DERECHA = 0x80, 0x40, 0x20, 0x10


# ------------------------------------------------------------------ las musicas
class Musica:
    """0x9FEA: divisor, veces que se dobla el periodo, tres volumenes y tres voces de parejas (periodo, duracion) hasta 0xFF."""

    def __init__(self, a):
        self.a = a
        self.reparto, self.doble = B(a, 2)
        self.volumen = tuple(B(a + 2, 3))
        a += 5
        self.voces = []
        for _ in range(3):
            v = []
            while ROM[a - 0x4000] != 0xFF:
                v.append((ROM[a - 0x4000], ROM[a - 0x3FFF]))
                a += 2
            a += 1
            self.voces.append(v)
        self.fin = a


def texto(a):
    """0x99BF: [color, columna, fila, letras] separados por C2 y acabados en B5."""
    o = []
    while True:
        c, x, y = B(a, 3)
        a += 3
        s = b""
        while B(a)[0] not in (0xC2, 0xB5):
            s += B(a)
            a += 1
        o.append((c, x, y, s))
        if B(a)[0] == 0xB5:
            return o, a + 1
        a += 1
