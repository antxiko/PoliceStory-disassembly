#!/usr/bin/env python3
"""Las pantallas de The Police Story dibujadas desde la ROM. El juego no se ejecuta aqui: esto transcribe las rutinas que escriben en la VRAM y saca
de la ROM los dibujos, las letras y los textos. Quien llama da lo que en el cartucho esta en la RAM: sala, puntos, fuerza y posiciones.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import formatos as F  # noqa: E402

COLOR, NOMBRES, SAT, SPRITES = 0x2000, 0x1800, 0x1B00, 0x3800
REGS = bytes([2, 0xE2, 6, 0xFF, 3, 0x36, 7, 0])                        # 0x810F y 0x8103: SCREEN 2, sprites de 16


def direccion_texto(b, c):
    """0x99F0: columna y media fila."""
    return (c >> 1) << 8 | (8 * b & 255)


class Pintor:
    def __init__(self):
        self.v = bytearray(0x4000)
        self.limpia()

    def pon(self, a, x):
        self.v[a:a + len(x)] = x

    # ------------------------------------------------------------ lo que hacen las rutinas de dibujo
    def limpia(self):
        """INIGRP de la BIOS, con el papel y el borde a 0 (0x86B3)."""
        self.pon(0, bytes(0x1800))
        self.pon(NOMBRES, bytes(range(256)) * 3)
        self.pon(COLOR, bytes(0x1800))
        self.sin_sprites()

    def sin_sprites(self):
        for i in range(32):
            self.pon(SAT + 4 * i, bytes([0xD1, 0, 4 * i, 0]))

    def letra(self, a, n, b, c):
        """0x99E5: letra n con el color a, en la columna b y la media fila c. Devuelve la columna siguiente."""
        d, g = direccion_texto(b, c), F.letra(n)
        if c & 1:
            self.pon(d + 4, g[:4])
            self.pon(d + 0x100, g[4:])
            self.pon(COLOR + d + 4, bytes([a]) * 4)
            self.pon(COLOR + d + 0x100, bytes([a]) * 4)
        else:
            self.pon(d, g)
            self.pon(COLOR + d, bytes([a]) * 8)
        return b + 1

    def texto(self, a):
        """0x99BF."""
        for color, b, c, s in F.texto(a)[0]:
            for n in s:
                b = self.letra(color, n, b, c)

    def figura(self, n, b, c, espejo=False):
        """0x9A47: 24 x 32 en la columna b, fila c."""
        p, k = F.figura(n, espejo)
        for i in range(4):
            self.pon((c + i << 8) + 8 * b, p[i])
            self.pon(COLOR + (c + i << 8) + 8 * b, k[i])

    def loseta(self, n, b, c, espejo=False):
        """0x9A91: 16 x 16."""
        p, k = F.loseta(n, espejo)
        for i in range(2):
            self.pon((c + i << 8) + 8 * b, p[i])
            self.pon(COLOR + (c + i << 8) + 8 * b, k[i])

    def borra(self, b, c, ancho, alto):
        """0x9E82 (3 x 4 casillas) y 0x9ED3 (2 x 2)."""
        for i in range(alto):
            self.pon((c + i << 8) + 8 * b, bytes(8 * ancho))
            self.pon(COLOR + (c + i << 8) + 8 * b, bytes(8 * ancho))

    def sprite(self, a, b, c, plano, n, espejo=False):
        """0x9B11: el sprite `plano` en X = b, Y = c, con el dibujo n. Con color 0 solo cambian los atributos."""
        self.pon(SAT + 4 * plano, bytes([c - 1 & 255, b & 255, 4 * plano, a]))
        if a:
            self.pon(SPRITES + 32 * plano, F.sprite(n, espejo))

    def postura(self, n, b, c, gorra, espejo=False, pantalon=5):
        """0x9B63: Jackie. La cabeza son los sprites 1 y 2 (con gorra, los dibujos 2F y 30); el cuerpo, del 3 en adelante."""
        dx, dy, o = F.postura(n)
        v = lambda x: 7 - x if espejo else x                           # noqa: E731
        l = 0x2F if gorra else 0
        self.sprite(4, b + v(dx), c + dy - 5, 1, l, espejo)
        self.sprite(11, b + v(dx), c + dy - 5, 2, l + 1, espejo)
        for i, (dx, dy, k, s) in enumerate(o):
            self.sprite(_color(k, pantalon), b + v(dx), 0xC1 if dy == 0xC1 else c + dy, 3 + i, s, espejo)

    # ------------------------------------------------------------ las pantallas
    def titulo(self):
        """0x86C0-0x8710."""
        self.limpia()
        self.pon(COLOR, b"\x80" * 0x1800)
        for i, f in enumerate(F.rotulo()):
            self.pon((4 + i << 8) + 0x38, f)
        self.texto(0x8151)

    def suelo(self):
        """0x84AD: de la fila 4 a la 17, 24 casillas de negro sobre negro."""
        for h in range(4, 18):
            self.pon(COLOR + (h << 8) + 0x20, b"\x11" * 0xC0)

    def pared(self, k):
        """0x855B: en las 18 primeras filas, el color de la sala donde haya un 0."""
        for a in range(COLOR, COLOR + 0x1200):
            q = self.v[a]
            if q != 0x11:
                self.v[a] = q | (0 if q & 0xF0 else k << 4) | (0 if q & 15 else k)

    def numero(self, n, b, c):
        """0x83A4: decenas y unidades."""
        for d in (n // 10 % 10, n % 10):
            b = self.letra(0xF0, 0x30 + d, b, c)
        return b

    def puntos(self, n, b, c):
        """0x8379: cinco cifras y dos ceros."""
        for d in "%05d" % n:
            b = self.letra(0xF0, ord(d), b, c)
        for _ in range(2):
            b = self.letra(0xF1, 0x30, b, c)

    def marcador(self, puntos, record, fase, fuerza, tope, tiene):
        """0x83DA."""
        self.puntos(puntos, 2, 0x26)
        self.puntos(record, 12, 0x26)
        self.numero(fase & 0xFFFF, 29, 0x24)
        self.fuerza(fuerza, tope, tiene)

    def fuerza(self, fuerza, tope, tiene):
        """0x840C: quince letras de cuatro puntos cada una; y lo que se lleva."""
        b, a = 6, 0
        while a < tope:
            r = fuerza - a
            b = self.letra(0x28, 0x20 if r <= 0 else 0x5F if r >= 4 else 0x5B + r, b, 0x29)
            a += 4
        while b != 0x15:
            b = self.letra(0, 0x20, b, 0x29)
        b = 3
        for i in range(8):
            if tiene >> i & 1:
                self.loseta(i, b, 0x16)
                b += 2
        while b != 0x15:
            self.borra(b, 0x16, 2, 2)
            b += 2

    def sala(self, plantas, atico, k, fase, puntos, record, fuerza, tope, tiene):
        """0x8467: una sala entera, sin enemigos, objetos ni flechas. k, el color de la pared (0xF042)."""
        self.limpia()
        if not atico:                                                  # el tejado del plano y las antenas
            c = 0x16 - plantas
            for i, n in enumerate((0x17, 0x18, 0x18, 0x18, 0x19)):
                self.loseta(n, 0x16 + 2 * i, c)
            for b in (0x10, 0x12, 0x14, 0x16):
                self.borra(b, 0x16, 2, 2)
        self.suelo()
        self.loseta(0x1C, 0x0F, 0)
        self.loseta(0x0A, 0x0E, 1)
        self.loseta(0x0B, 0x10, 1)
        for n, c in [(0x13, 0), (0x13, 2)] + [(n, 4 + 2 * (n - 12)) for n in range(12, 19)]:
            self.loseta(n, 2, c)
            self.loseta(n, 0x1C, c, True)
        for b in range(4, 0x1C):
            self.letra(0x80, 0x24, b, 6)
        for b, c in ((0, 0), (0x1E, 0), (0x1E, 0x10), (0, 0x10)):
            self.loseta(0x16, b, c)
        if k == 7:
            for i in range(3):
                self.figura(0x2C + i, 4 + 3 * i, 0)
        else:
            self.figura(0, 8, 0)
        self.figura(0, 0x15, 0)
        self.pared(k)
        for b in range(6, 0x14, 2):
            self.loseta(8, b, 0x14)
        self.loseta(9, 0x14, 0x14)
        if atico:
            self.texto(0x820C)
        else:                                                          # el plano del edificio
            for c in range(2 * (0x18 - plantas), 0x30, 2):
                b = 0x16
                for _ in range(9):
                    b = self.letra(0xE4, 0x22, b, c)
                self.letra(0xF0, 0x25, b, c)
            self.letra(0xF0, 0x26, 0x1F, 0x2E)
        self.texto(0x81C3)
        self.marcador(puntos, record, fase, fuerza, tope, tiene)

    def flechas(self, puertas):
        """0x8A7B: con la sala vacia, las salidas."""
        if puertas & 0x80:
            self.loseta(0x1B, 4, 8)
        if puertas & 0x10:
            self.loseta(0x1B, 0x1A, 8, True)
        if puertas & 0x40:
            self.sprite(15, 0x44, 8, 0x1E, 0x32)
        if puertas & 0x20:
            self.sprite(15, 0xAC, 8, 0x1F, 0x33)

    def objeto(self, n, b, c):
        """0x893B: lo que hay en la sala."""
        self.loseta(n if n < 5 else 0x14 if n == 8 else 0x15, b, c)

    def aqui(self, planta, sala, encendida):
        """0x89B4: la casilla del plano que parpadea."""
        self.letra(0xEB if encendida else 0xE0, 0x22, 0x16 + sala, 0x30 - 2 * planta)


def _color(k, pantalon):
    return pantalon if k == 9 else k


# ------------------------------------------------------------------ a imagen
def indices(v, sprites=True):
    """La VRAM como la pinta el TMS9918, sin programa ninguno: SCREEN 2, sprites de 16 y cuatro por linea."""
    o = bytearray(256 * 192)
    for f in range(24):
        for c in range(32):
            g = 256 * f + 8 * v[NOMBRES + 32 * f + c] if f % 8 == 0 else (f // 8 * 256 + v[NOMBRES + 32 * f + c]) * 8
            for y in range(8):
                p, k = v[g + y], v[COLOR + g + y]
                a, b = k >> 4, k & 15
                i = (8 * f + y) * 256 + 8 * c
                for x in range(8):
                    o[i + x] = a if p & 0x80 >> x else b
    if sprites:
        n, puesto = [0] * 192, set()
        for i in range(32):
            y, x, d, c = v[SAT + 4 * i:SAT + 4 * i + 4]
            if y == 0xD0:
                break
            for j in range(16):
                q = (y + 1 + j) & 255
                if q >= 192:
                    continue
                n[q] += 1
                if n[q] > 4:
                    continue
                g = SPRITES + 8 * (d & 0xFC) + j
                w = v[g] << 8 | v[g + 16]
                for t in range(16):
                    if w & 0x8000 >> t and x + t < 256 and c & 15 and (q, x + t) not in puesto:
                        puesto.add((q, x + t))
                        o[q * 256 + x + t] = c & 15
    return bytes(o)


def rapido(m, v, sprites=True):
    """Lo mismo, con la rutina en C de tools/maquina.c."""
    import ctypes as ct
    o = (ct.c_uint8 * (256 * 192))()
    m.d.pantalla_de(o, bytes(v), REGS, int(sprites))
    return bytes(o)


def imagen(ix, ancho=256):
    from PIL import Image
    from vdp import PALETA
    im = Image.frombytes("P", (ancho, len(ix) // ancho), bytes(ix))
    im.putpalette([c for p in PALETA for c in p] + [0] * (768 - 48))
    return im
