#!/usr/bin/env python3
"""Un jugador. En cada decision prueba en una copia de la maquina unas cuantas jugadas (andar, punetazos, saltos con patada), mira unas vueltas
adelante y se queda con la que menos fuerza cuesta y mas golpes da. No toca la memoria: solo las teclas (cursores, barra y GRAPH). Lo jugado queda en una
cadena, un signo por vuelta del juego, y se repite igual siempre.

    signo = direccion (0 quieto, 1 arriba, y a la derecha hasta 8) + 9 si salta + 18 si pega, en base 36

Uso: partida.py <fichero> [edificio al que llegar]
"""
import collections
import os
import random
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import formatos as F  # noqa: E402
from maquina import (ALTURA, ATICO, BUCLE, COLUMNA_SALA, FASE, FUERZA, MUERTE, OBJETO, PLANTA, PUERTAS, QUEDAN, TIENE, TURNO, X, Y,  # noqa: E402
                     Maquina)

SIGNOS = "0123456789abcdefghijklmnopqrstuvwxyz"
DIR = [(), ("arriba",), ("arriba", "derecha"), ("derecha",), ("abajo", "derecha"), ("abajo",), ("abajo", "izquierda"), ("izquierda",), ("arriba", "izquierda")]
SALTA, PEGA = 9, 18
RUMBO = {(0, 0): 0, (0, -1): 1, (1, -1): 2, (1, 0): 3, (1, 1): 4, (0, 1): 5, (-1, 1): 6, (-1, 0): 7, (-1, -1): 8}


def pon(m, k):
    m.pulsa(*(DIR[k % 9] + (("espacio",) if k // 9 & 1 else ()) + (("graph",) if k // 18 else ())))


def vuelta(m, k):
    """Una vuelta del juego con esas teclas. Devuelve BUCLE, MUERTE o None."""
    pon(m, k)
    return m.vueltas(1, MUERTE)


def lee(ruta):
    with open(ruta, encoding="utf-8") as f:
        return [SIGNOS.index(c) for c in f.read() if c in SIGNOS]


def escribe(ruta, jugado):
    s = "".join(SIGNOS[k] for k in jugado)
    with open(ruta, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(s[i:i + 150] for i in range(0, len(s), 150)) + "\n")


# ------------------------------------------------------------------ el camino por el edificio
def vecinos(e, p, s, paraguas=True):
    d = e.salas[p - 1][s]
    if d & 0x80:
        yield "izquierda", (p, s - 1)
    if d & 0x10:
        yield "derecha", (p, s + 1)
    if d & 0x40:
        yield "sube", (p + 1, s)
    if d & 0x20:
        yield "baja", (p - 1, s)
    if paraguas and e.atajo and (p, s) in e.atajo:
        yield "agujero", e.atajo[1 - e.atajo.index((p, s))]


def camino(e, de, metas, paraguas=True):
    """Las salidas que hay que tomar para llegar a la mas cercana de `metas`."""
    ant, cola = {de: None}, collections.deque([de])
    while cola:
        q = cola.popleft()
        if q in metas:
            o = []
            while ant[q]:
                o.append(ant[q][0])
                q = ant[q][1]
            return o[::-1]
        if q[0] <= e.plantas:
            for s, v in vecinos(e, *q, paraguas):
                if v not in ant:
                    ant[v] = (s, q)
                    cola.append(v)
    return None


SALIDA = {"izquierda": (5, 0x4C), "derecha": (0x35, 0x4C), "sube": (0x10, 0x18), "baja": (0x29, 0x18)}


class Jugador:
    def __init__(self, m, semilla=1, todo=True):
        self.m, self.jugado, self.azar, self.todo = m, [], random.Random(semilla), todo

    def __getitem__(self, a):
        return self.m.mem[a]

    def haz(self, k):
        q = vuelta(self.m, k)
        self.jugado.append(k)
        return q

    # -------------------------------------------------------- pelear
    def golpes(self):
        """Lo que les queda a los enemigos de la sala, contando como negativos los ya vencidos."""
        return sum(e[7] for e in self.m.enemigos() if 0 < e[0] < 0xC8)

    def lejos(self):
        """Pasos hasta el sitio desde donde se le da al enemigo mas a mano (0x8E1D-0x8E63)."""
        x, y, mejor = self[X], self[Y], 99
        for t, _, c, f, _, _, _, g in self.m.enemigos():
            if 0 < t < 0xC8:
                dy = abs(min(max(8 * f, 0x18), 0x70) - y) / 4
                for sx in (2 * c - 3, 2 * c + 3):
                    if 5 <= sx <= 0x35:
                        mejor = min(mejor, max(abs(sx - x), dy) + 0.3 * min(abs(sx - x), dy))
        return mejor if mejor < 99 else 0

    def valor(self, antes):
        r = self.m.mem
        v = 10.0 * (r[FUERZA] - antes[0]) + 6.0 * (antes[1] - self.golpes()) + 25.0 * (antes[2] - r[QUEDAN])
        if antes[3] & 0x80 and not r[TIENE] & 0x80:
            v -= 15
        return v - 0.8 * self.lejos()

    def jugadas(self):
        o = [[PEGA] * 6, [0] * 4]
        for d in range(1, 9):
            for n in (1, 3, 6):
                o.append([d] * n + [PEGA] * 4)
        for d in (2, 3, 4, 6, 7, 8):
            o.append([d + SALTA] + [d] * 6 + [PEGA + d] * 5)
        o += [[SALTA] + [0] * 6 + [PEGA] * 5]
        for _ in range(8):
            a, b = self.azar.randrange(1, 9), self.azar.randrange(1, 9)
            o.append([a] * self.azar.randrange(1, 5) + [b] * self.azar.randrange(1, 5) + [PEGA] * 4)
        return o

    def pelea(self):
        m = self.m
        r = m.mem
        e = m.guarda()
        antes = (r[FUERZA], self.golpes(), r[QUEDAN], r[TIENE])
        op = []
        for j in self.jugadas():
            q, v = BUCLE, 0
            for i, k in enumerate(j):
                q = vuelta(m, k)
                if q != BUCLE:
                    break
                if i == 2:
                    v = 0.35 * self.valor(antes)
            v = v + 0.65 * self.valor(antes) if q == BUCLE else -1e6
            op.append((v + self.azar.random() * 0.05, j))
            m.recupera(e)
        j = max(op, key=lambda x: x[0])[1]
        n = len(j) if j[0] // 9 & 1 else 3                             # un salto se acaba
        for k in j[:n]:
            if self.haz(k) != BUCLE:
                return MUERTE
        return BUCLE

    # -------------------------------------------------------- andar
    def anda(self, x, y, cerca=0):
        """Un paso hacia (x, y), con el salto acabado."""
        dx, dy = x - self[X], y - self[Y]
        s = lambda v, u: 0 if abs(v) < u else 1 if v > 0 else -1       # noqa: E731
        return self.haz(RUMBO[s(dx, 1 + cerca), s(dy, 4)])

    def cuelgate(self):
        """Debajo del agujero, quieto, y salta: con el paraguas se queda colgado y, sin direccion ninguna, sube (0x8C47-0x8CB6)."""
        if self[X] != 0x1D or not 0x44 <= self[Y] < 0x4C:
            return self.anda(0x1D, 0x48)
        q = self.haz(0)
        return self.haz(SALTA) if q == BUCLE else q

    def busca(self):
        """La sala siguiente: lo que falta por coger y, cuando no falta nada, el atico."""
        r = self.m.mem
        e = F.EDIFICIOS[(self.m.w(FASE) - 1 & 0xFF) % 6]
        falta = set()
        if self.todo:
            for p, f in enumerate(e.salas, 1):
                for s, d in enumerate(f):
                    n = d & 15
                    if n < 7 and not r[TIENE] >> n & 1 and (n < 5 or r[TIENE] & 0x10):
                        falta.add((p, s))
        aqui = (r[PLANTA], r[COLUMNA_SALA])
        falta.discard(aqui)
        if not falta:
            falta = {(e.plantas + 1, s) for s in range(9)}
        c = camino(e, aqui, falta, r[TIENE] & 1) or camino(e, aqui, {(p, s) for p, f in enumerate(e.salas, 1) for s, d in enumerate(f) if d & 15 == 0})
        return c[0]

    def sala(self):
        """Una sala entera. Devuelve BUCLE al salir, o MUERTE."""
        r = self.m.mem
        aqui, n = (r[FASE], r[PLANTA], r[COLUMNA_SALA], r[ATICO]), 0
        while (r[FASE], r[PLANTA], r[COLUMNA_SALA], r[ATICO]) == aqui:
            n += 1
            if n > 2500:
                return MUERTE
            if r[QUEDAN]:
                q = self.pelea()
            else:
                t = r[TIENE]
                if not t & 0x80 and (r[0xF029], r[0xF02A]) == aqui[1:3] and not r[ATICO]:
                    q = self.anda(2 * r[0xF02C] + 0, 8 * r[0xF02B] - 12)
                elif r[OBJETO] != 0xFF and (r[OBJETO] < 5 or r[OBJETO] == 8 and r[FUERZA] < r[0xF019] or 5 <= r[OBJETO] < 8 and t & 0x10):
                    q = self.anda(2 * r[0xF051], 8 * r[0xF050] - 12)
                else:
                    s = ("izquierda" if r[X] < 0x1D else "derecha") if r[ATICO] else self.busca()
                    q = self.anda(*SALIDA[s]) if s != "agujero" else self.cuelgate()
            if q != BUCLE:
                return MUERTE
        return BUCLE


def juega(ruta, meta=7, semilla=1, previo=()):
    """Una partida desde el arranque. Si le matan en una sala, o le cuesta mucho, vuelve a la puerta y la hace de otra manera."""
    m = Maquina()
    m.enciende()
    m.empieza()
    j, r = Jugador(m, semilla), m.mem
    for k in previo:
        assert j.haz(k) == BUCLE
    while m.w(FASE) < meta:
        e, n = m.guarda(), len(j.jugado)
        f, mejor = r[FUERZA], None
        donde = (m.w(FASE), r[PLANTA], r[COLUMNA_SALA], r[ATICO])
        jefe = donde[:3] == (6, 5, 0)                                  # el del pelo blanco solo puede salir en el atico del sexto, una vez de cada siete
        for t in range(60 if jefe else 12):
            j.azar.seed(t + semilla * 100)
            q = j.sala()
            nota = (r[FUERZA] - f + (0 if r[TIENE] & 0x80 else -4) - (len(j.jugado) - n) / 80) if q == BUCLE else -999
            if jefe and not any(e[0] == 7 for e in m.enemigos()):
                nota = -999
            if mejor is None or nota > mejor[0]:
                mejor = (nota, j.jugado[n:], m.guarda())
            if nota > -4 or t > 5 and nota > -9 or t > 10 and nota > -999:
                break
            m.recupera(e)
            del j.jugado[n:]
        nota, k, e = mejor
        if nota == -999:
            print("no sale de", donde, "con", f)
            break
        j.jugado[n:] = k
        m.recupera(e)
        print("%s: %d vueltas, fuerza %d de %d, %d puntos, lleva %02X" % (donde, len(k), r[FUERZA], r[0xF019], m.puntos(), r[TIENE]), flush=True)
        escribe(ruta, j.jugado)
    print("edificio %d, %d vueltas, %d puntos" % (m.w(FASE), len(j.jugado), m.puntos()))
    return m, j


if __name__ == "__main__":
    juega(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 7, previo=lee(sys.argv[1]) if os.path.exists(sys.argv[1]) else ())
