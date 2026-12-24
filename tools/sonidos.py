#!/usr/bin/env python3
"""Las musicas y los ruidos, sacados ejecutando el motor del cartucho: musica (0x9F7C) con cada numero y luego la rutina de cada cuadro (0xA05E),
sesenta veces por segundo. Lo que escribe en el PSG va a tools/psg_sintesis.py. El ruido de la puerta no usa el PSG: es un bit en el altavoz del
teclado, y aqui se toma con el ciclo exacto en que lo escribe la maquina entera (tools/maquina.py).

Uso: sonidos.py <carpeta_mp3>
"""
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import formatos as F  # noqa: E402
from bios import Msx  # noqa: E402

MUSICAS = [("musica_partida", 0), ("musica_empezar", 1), ("musica_perder", 2), ("musica_edificio_acabado", 3), ("musica_titulo", 4)]
EFECTOS = [("fx_golpe_al_aire", 0), ("fx_golpe_dado", 1), ("fx_sin_uso_2", 2), ("fx_sin_uso_3", 3), ("fx_sin_uso_4", 4), ("fx_recibido", 5),
           ("fx_coger", 6), ("fx_sin_uso_7", 7), ("fx_sin_uso_8", 8)]
GANCHO = 0xFD9F
CALLA = [(8, 0), (9, 0), (10, 0)]


class Motor(Msx):
    def __init__(self):
        super().__init__(F.ROM, 0x4000)
        self.escr = []

    def _bios(self):
        if self.pc == 0x0093:
            self.escr.append((self.a & 15, self.e))
        super()._bios()

    def pide(self, d, a=0):
        self.escr = []
        self.a = a
        self.llama(d)
        return self.escr


def captura(n):
    """(cuadros, cuadro al que vuelve o None)."""
    m = Motor()
    out, vistos = [m.pide(0x9F7C, n)], {}
    m.mem[GANCHO] = 0xC3                                               # 0x825F: el gancho se pone despues de cargar el primer trozo
    while m.mem[GANCHO] == 0xC3:
        e = bytes(m.mem[0xF080:0xF097])
        if e in vistos:
            return out, vistos[e]
        vistos[e] = len(out)
        out.append(m.pide(0xA05E))
        assert len(out) < 30000
    return out + [CALLA], None


def efecto(n):
    """Un efecto entero, en el silencio de fuera de la partida."""
    return [[(7, 0xB8), (8, 0), (9, 0), (10, 0)] + Motor().pide(0x9F05, n)] + [[]] * 59


def puerta():
    """[(ciclo, bit)] del altavoz al salir de una sala. Se pasa por el codigo del cartucho: 0x9700 en la maquina entera."""
    from maquina import Maquina
    m = Maquina()
    m.enciende()
    m.empieza()
    m.sonidos()
    m.z.sp -= 2
    m.pw(m.z.sp, 0x88D5)
    m.z.pc = 0x9700
    assert m.hasta(0x88D5) == 0x88D5
    return [(t, v) for t, r, v in m.sonidos() if r == 16]


def puerta_mp3(ruta):
    import numpy as np
    import psg_sintesis as ps
    e = puerta()
    t0, fin = e[0][0], e[-1][0] + 2000
    n = int((fin - t0) * ps.MUESTREO / 3579545)
    k = 16                                                             # dieciseis muestras por cada una, y la media
    ts = np.array([t for t, _ in e]) - t0
    vs = np.array([v for _, v in e], dtype=float)
    i = np.searchsorted(ts, np.arange(n * k) * 3579545 / ps.MUESTREO / k, side="right") - 1
    o = vs[i].reshape(n, k).mean(1)
    o -= o.mean()
    o = np.concatenate([o, np.zeros(4000)])
    ps.a_mp3((o / abs(o).max() * 0.8 * 32767).astype(np.int16), ruta)
    return (fin - t0) / 3579545, len(e)


def mp3s(carpeta):
    import psg_sintesis as ps
    os.makedirs(carpeta, exist_ok=True)
    for n, d in MUSICAS:
        c, vuelta = captura(d)
        assert not ps.sonido_mudo(c), n
        print("%-26s %d %5d cuadros, %5.1f s%s" % (n, d, len(c), len(c) / 60, "" if vuelta is None else ", vuelve al %d" % vuelta), flush=True)
        c, k = ps.desarrolla(c, vuelta)
        ps.a_mp3(ps.sintetiza(c + [[]] * (0 if k else 12), 60, {7: 0xB8}), os.path.join(carpeta, n + ".mp3"), k)
    for n, d in EFECTOS:
        c = efecto(d)
        print("%-26s %d %s" % (n, d, F.B(0x9F22 + 10 * d, 10).hex(" ")))
        ps.a_mp3(ps.sintetiza(c, 60, {7: 0xB8}), os.path.join(carpeta, n + ".mp3"))
    print("fx_puerta                  %.3f s, %d puntos" % puerta_mp3(os.path.join(carpeta, "fx_puerta.mp3")))


if __name__ == "__main__":
    mp3s(sys.argv[1] if len(sys.argv) > 1 else "work/web")
