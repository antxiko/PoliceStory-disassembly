#!/usr/bin/env python3
"""Los GIF jugados. Todo sale de repetir teclas en el cartucho ejecutado, sin tocar la memoria; cada vuelta del juego la pinta tools/camara.py desde la
ROM y la compara con la VRAM.

    escenas.py partida [carpeta]    repite tools/partida_final.txt entera, la coteja y saca de ella los GIF de los enemigos, las cosas y el final
    escenas.py sueltas [carpeta]    la presentacion, la demostracion, la pausa, las teclas escondidas, perder
"""
import collections
import json
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import formatos as F  # noqa: E402
import imagenes as I  # noqa: E402
import partida as J  # noqa: E402
from camara import Camara, gif  # noqa: E402
from maquina import (ALTURA, ATICO, BUCLE, COLUMNA_SALA, FASE, FUERZA, FUERZA_MAX, INICIO, MUERTE, OTRA_FASE, PLANTA, POSTURA, QUEDAN, TIENE,  # noqa: E402
                     TITULO, Maquina)

RAIZ = os.path.dirname(AQUI)
JUGADA = os.path.join(AQUI, "partida_final.txt")


def jugada(ruta=JUGADA):
    return J.lee(ruta)


def repasa(js):
    """La partida sin camara: que hay en cada vuelta."""
    m = Maquina()
    m.enciende()
    m.empieza()
    r, o = m.mem, []
    for k in js:
        assert J.vuelta(m, k) == BUCLE
        o.append(dict(e=m.enemigos(), f=r[FUERZA], t=r[TIENE], p=r[POSTURA], h=r[ALTURA], s=(m.w(FASE), r[PLANTA], r[COLUMNA_SALA], r[ATICO]), q=r[QUEDAN], n=m.puntos()))
    return m, o


def ventanas(o):
    """{nombre: (desde, hasta)}, en vueltas."""
    v = {}
    salas = [0] + [i for i in range(1, len(o)) if o[i]["s"] != o[i - 1]["s"]] + [len(o)]
    tramos = [(a, b) for a, b in zip(salas, salas[1:]) if b - a > 12]
    usados = set()
    for t, n in sorted(I.TIPOS.items(), key=lambda x: x[0] != 7):      # la sala en que mas ataca, con los menos posibles alrededor
        mejor = None
        for a, b in tramos:
            if a in usados:
                continue
            suyos = [x for x in o[a:b] for e in x["e"] if e[0] == t]
            otros = sum(1 for x in o[a:b] for e in x["e"] if 0 < e[0] < 0xC8 and e[0] != t)
            ataca = sum(1 for x in suyos for e in x["e"] if e[0] == t and e[1])
            nota = min(len(suyos), 120) + 6 * ataca - 0.5 * otros - max(0, b - a - 150)
            if suyos and (mejor is None or nota > mejor[0]):
                mejor = (nota, a, min(b, a + 200))
        if mejor:
            v["juego_" + n] = mejor[1:]
            usados.add(mejor[1])
    pri = lambda c: next((i for i in range(1, len(o)) if c(o[i - 1], o[i])), None)    # noqa: E731
    casos = {"juego_abre_el_cofre": (lambda a, b: b["t"] & 0x60 & ~a["t"], 30, 12),
             "juego_coge_los_guantes": (lambda a, b: b["t"] & 8 & ~a["t"], 25, 12),
             "juego_por_el_agujero": (lambda a, b: a["p"] != 12 and b["p"] == 12, 25, 25),
             "juego_patada_en_el_aire": (lambda a, b: b["p"] == 5 and sum(e[7] for e in a["e"]) > sum(e[7] for e in b["e"]), 15, 25),
             "juego_edificio_acabado": (lambda a, b: a["s"][0] == 1 and b["s"][0] == 2, 60, 15)}
    for n, (c, antes, luego) in casos.items():
        i = pri(c)
        if i:
            v[n] = (max(0, i - antes), min(len(o), i + luego))
    v["juego_primeras_salas"] = (0, tramos[4][1])
    v["juego_y_vuelta_a_empezar"] = (max(0, len(o) - 45), len(o))
    return v


def partida(carpeta):
    os.makedirs(carpeta, exist_ok=True)
    js = jugada()
    m, o = repasa(js)
    v = ventanas(o)
    print("%d vueltas, %d puntos, edificio %d" % (len(o), m.puntos(), m.w(FASE)), v, flush=True)
    res = {"vueltas": len(js), "puntos": m.puntos(), "edificio": m.w(FASE), "cuadros": m.cuadro, "ventanas": v, "minimo": min(x["f"] for x in o),
           "vencidos": dict(collections.Counter(e[0] - 0xC8 for a, b in zip(o, o[1:]) for e, d in zip(b["e"], a["e"]) if e[0] >= 0xC8 > d[0])),
           "salas": len([1 for a, b in zip(o, o[1:]) if a["s"] != b["s"]])}
    m = Maquina()
    m.hasta(F.W(0x4002))
    c = Camara(m)
    c.graba = False
    c.hasta(TITULO)
    m.pulsa("espacio")
    c.hasta(OTRA_FASE)
    m.pulsa()
    c.hasta(BUCLE)
    abiertos = []
    for i, k in enumerate(js):
        for n, (a, b) in v.items():
            if a == i:
                abiertos.append((n, b, []))
        J.pon(m, k)
        c.graba, c.t = bool(abiertos), []
        c.hasta(BUCLE)
        for x in abiertos:
            x[2].extend(c.t)
        for x in [x for x in abiertos if i + 1 >= x[1]]:
            print("%-32s %s" % (x[0], gif(x[2], os.path.join(carpeta, x[0] + ".gif"))), flush=True)
            abiertos.remove(x)
    res.update(vistas=c.vistas, distintos=c.distintos)
    with open(os.path.join(RAIZ, "work", "cotejo_partida.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, indent=1)
    print("cotejo: %d pantallas, %d puntos distintos" % (c.vistas, c.distintos))
    assert not c.distintos


# ------------------------------------------------------------------ las sueltas
class Escena:
    def __init__(self, juega=True):
        self.m = Maquina()
        self.m.hasta(F.W(0x4002))
        self.c = Camara(self.m)
        self.c.hasta(TITULO)
        if juega:
            self.c.graba = False
            self.m.pulsa("espacio")
            self.c.hasta(OTRA_FASE)
            self.m.pulsa()
            self.c.hasta(BUCLE)
            self.c.graba, self.c.t = True, []

    def pulsa(self, n, *teclas):
        self.m.pulsa(*teclas)
        self.c.vueltas(n)

    def guarda(self, carpeta, nombre, pausa=0):
        assert not self.c.distintos, nombre
        print("%-32s %s, %d pantallas iguales" % (nombre, gif(self.c.t, os.path.join(carpeta, nombre + ".gif"), pausa=pausa), self.c.vistas), flush=True)


def presentacion(carpeta):
    e = Escena(False)
    e.c.hasta(0x878B)
    e.guarda(carpeta, "presentacion")


def demostracion(carpeta):
    e = Escena(False)
    e.c.graba = False
    e.c.hasta(0x878B)
    e.c.hasta(BUCLE)
    e.c.graba, e.c.t = True, []
    e.c.hasta(INICIO)                                                  # 255 vueltas y a la presentacion
    e.guarda(carpeta, "demostracion")


def pausa(carpeta):
    e = Escena()
    e.pulsa(8, "derecha")
    e.m.pulsa("stop")
    e.c.hasta(0x89EF)
    e.m.pulsa()
    e.m.cuadros(90)                                                    # segundo y medio parado
    e.m.pulsa("stop")
    e.c.hasta(0x89FD)
    e.m.pulsa()
    e.c.vueltas(12)
    e.guarda(carpeta, "pausa")


def salta_de_edificio(carpeta):
    e = Escena()
    e.pulsa(6)
    e.m.pulsa("stop")
    e.c.hasta(0x89EF)
    e.m.pulsa("f5")
    e.c.hasta(OTRA_FASE)
    e.m.pulsa()
    e.c.vueltas(20)
    assert e.m.w(FASE) == 2
    e.guarda(carpeta, "secreto_stop_y_f5")


def trampas(carpeta):
    e = Escena()
    r = e.m.mem
    e.pulsa(5)
    antes = []
    for i in range(5):                                                 # CTRL y F1: una cosa mas en cada vuelta
        e.pulsa(1, "ctrl", "f1")
        e.pulsa(5)
        antes.append(r[TIENE])
    e.guarda(carpeta, "secreto_ctrl_f1")
    e.c.t = []
    q = [r[FUERZA_MAX]]
    for i in range(12):
        e.pulsa(1, "ctrl", "f2")
        e.pulsa(2)
        q.append(r[FUERZA_MAX])
    e.guarda(carpeta, "secreto_ctrl_f2")
    e.c.t = []
    e.pulsa(8)
    n = r[QUEDAN]
    e.pulsa(1, "ctrl", "f3")
    m = r[QUEDAN]
    e.pulsa(12)
    e.guarda(carpeta, "secreto_ctrl_f3")
    return antes, q, (n, m)


def perder(carpeta):
    """Sin tocar nada hasta que le vencen. Se graba desde treinta vueltas antes."""
    e = Escena()
    e.c.graba = False
    m, r = e.m, e.m.mem
    e.m.pulsa("derecha")                                               # sale de la primera sala: en la siguiente, a esperar
    n = 0
    while True:
        q = e.c.paso(MUERTE, BUCLE)
        n += 1
        if q == MUERTE:
            break
        e.m.pulsa()
        if r[FUERZA] <= 4:
            e.c.graba = True
            e.c.t = e.c.t[-90:]
        assert n < 60000
    e.c.hasta(0x8C0C)
    e.guarda(carpeta, "perder", 100)
    return n


def gorra(carpeta):
    """La partida guardada hasta una sala con gente armada; alli, quieto hasta que le tiran la gorra, y luego a por ella. Todo con teclas."""
    js = jugada()
    m, o = repasa(js)
    salas = [i for i in range(1, len(o)) if o[i]["s"] != o[i - 1]["s"] and any(e[0] in (3, 4, 5) for e in o[i]["e"]) and len(o[i]["e"]) < 5]
    for i in salas:
        m = Maquina()
        m.enciende()
        m.empieza()
        for k in js[:i + 1]:
            J.vuelta(m, k)
        j, r = J.Jugador(m, 5), m.mem
        while r[TIENE] & 0x80 and len(j.jugado) < 200 and r[FUERZA] > 12 and j.haz(0) == BUCLE:
            pass
        cae = len(j.jugado)
        if r[TIENE] & 0x80:
            continue
        aqui = r[COLUMNA_SALA]
        while not r[TIENE] & 0x80 and len(j.jugado) < cae + 200 and r[COLUMNA_SALA] == aqui:
            if r[QUEDAN]:
                q = j.pelea()
            else:
                q = j.anda(2 * r[0xF02C], 8 * r[0xF02B] - 12)
            if q != BUCLE:
                break
        if r[TIENE] & 0x80 and cae > 15:
            break
    e = Escena()
    e.c.graba = False
    ks = js[:i + 1] + j.jugado + [0] * 10
    for n, k in enumerate(ks):
        if n == i + 1 + cae - 25:
            e.c.graba = True
        J.pon(e.m, k)
        e.c.hasta(BUCLE)
    e.guarda(carpeta, "juego_se_cae_la_gorra")


def sueltas(carpeta):
    os.makedirs(carpeta, exist_ok=True)
    presentacion(carpeta)
    demostracion(carpeta)
    gorra(carpeta)
    pausa(carpeta)
    salta_de_edificio(carpeta)
    print(trampas(carpeta))
    print(perder(carpeta), "vueltas hasta perder")


if __name__ == "__main__":
    {"partida": partida, "sueltas": sueltas}[sys.argv[1]](sys.argv[2] if len(sys.argv) > 2 else "work/web")
