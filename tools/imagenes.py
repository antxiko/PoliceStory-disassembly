#!/usr/bin/env python3
"""Las imagenes fijas y las animaciones sueltas, dibujadas desde la ROM con tools/pinta.py. El juego no se ejecuta.

Uso: imagenes.py <carpeta>
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import formatos as F  # noqa: E402
import pinta as P  # noqa: E402

AZUL, AMARILLA, ATICO = 5, 10, 7                                       # 0x8862-0x887C
COSAS = ["paraguas", "zapatos", "chaleco", "guantes", "llave", "collar", "anillo", "gorra"]
TIPOS = {1: "cresta_verde", 2: "rubio", 3: "sombrero_de_copa", 4: "gigante", 5: "arma_de_fuego", 6: "pelo_azul", 7: "pelo_blanco", 8: "serpiente",
         9: "murcielago", 10: "ciempies", 11: "arana"}
CAIDA = {t: 0x1B + t for t in range(1, 8)}                             # 0x9121
# (figuras de andar, [(figura, cada cuantas vueltas de las suyas)]): lo que pide cada rutina de 0x917C a 0x94C2
ANDAR = {1: (1, 2, 3, 2), 2: (9, 10, 11, 10), 3: (4, 5, 6, 5), 4: (14, 15, 16, 15), 5: (0x13, 0x14, 0x13, 0x14), 6: (0x15, 0x16, 0x15, 0x16), 7: (0x18, 0x19, 0x1A, 0x19),
         8: (0x23, 0x24, 0x23, 0x24), 9: (0x25, 0x26, 0x25, 0x26), 10: (0x27, 0x28, 0x27, 0x28), 11: (0x29, 0x2A, 0x29, 0x2A)}
# tipo: [(figura, (dibujo, color, casillas a la izquierda, casillas a la derecha, filas) o None)]: prepararse y pegar
PEGAR = {2: [(0x0C, None), (0x0D, None)], 3: [(7, (0x3F, 4, -2, 3, 2)), (8, (0x3F, 4, -2, 3, 2))], 4: [(0x11, None), (0x12, (0x3C, 12, -2, 3, 1))],
         5: [(0x14, (0x15, 11, -2, 3, 1)), (0x13, (0x16, 11, -2, 3, 1))], 6: [(0x17, None), (0x1B, (0x1C, 9, -1, 2, 0))],
         7: [(0x19, (0x3D, 11, -1, 2, 0)), (0x18, (0x3E, 11, -1, 2, 0))]}


def enemigo(tipo, figura, arma=None, derecha=False, b=6, c=4, p=None):
    """Un enemigo entero, con los sprites que le pone su rutina. Los dibujos de la ROM miran a la izquierda."""
    p = p or P.Pintor()
    if tipo != 9 and tipo != 11 and tipo in (8, 10):                   # 0x9419: el dibujo de estos mira al otro lado
        p.figura(figura, b, c, not derecha)
    else:
        p.figura(figura, b, c, derecha and tipo not in (9, 11))
    n = 11
    if tipo == 4 and figura != 0x1F:                                   # 0x923D: la cabeza
        p.sprite(6, 8 * b + 4, 8 * c - 8, n, 0x3B, derecha)
        n += 1
    if arma:
        s, k, izq, der, f = arma
        p.sprite(k, 8 * (b + (der if derecha else izq)), 8 * (c + f), n, s, derecha)
    if tipo == 11:                                                     # 0x9472: el hilo
        for i in (0, 16):
            p.sprite(15, 8 * b, i, n, 0x35)
            n += 1
        for m in range(2 * c - 2, 6, -2):
            p.letra(0xF0, 0x23, b + 1, m)
    return p


def corta(p, caja, escala=4, sprites=True):
    im = P.imagen(P.indices(p.v, sprites)).crop(caja)
    return im.resize((im.width * escala, im.height * escala), 0)


def une(ims, hueco=8):
    from PIL import Image
    w, h = sum(i.width for i in ims) + hueco * (len(ims) - 1), max(i.height for i in ims)
    o = Image.new("P", (w, h), 0)
    o.putpalette(ims[0].getpalette())
    x = 0
    for i in ims:
        o.paste(i, (x, h - i.height))
        x += i.width + hueco
    return o


def anima(ims, cuadros, ruta):
    """Un GIF con cada imagen los cuadros de MSX que dura."""
    t, d = 0, []
    for c in cuadros:
        d.append(10 * (round((t + c) * 100 / 60) - round(t * 100 / 60)))
        t += c
    ims[0].save(ruta, save_all=True, append_images=ims[1:], duration=d, loop=0, optimize=False, disposal=1)


def jackie(n, gorra=True, espejo=False, altura=0, x=0x30, y=0x30):
    p = P.Pintor()
    p.postura(n, x, y + altura, gorra, espejo)
    if altura:
        p.sprite(4, x + 4, y + 22, 9, 0x36, espejo)
    return p


def sala(e, planta, s, k=AMARILLA, cosa=True, fuerza=20, tope=20, tiene=0x80, puntos=0, record=100):
    """Una sala de un edificio (de 0 a 5) como se ve ya sin enemigos: con las flechas y, en medio, lo que diga el plano."""
    p = P.Pintor()
    atico = planta > e.plantas
    d = 0x9F if atico else e.salas[planta - 1][s]
    p.sala(e.plantas, atico, ATICO if atico else k, e.n + 1, puntos, record, fuerza, tope, tiene)
    p.flechas(d)
    if cosa and d & 15 < 7:
        p.objeto(d & 15, 0x0F, 0x0B)
    return p


def edificio(e):
    """El edificio entero: nueve salas por planta, cada una con sus 18 filas de pantalla, y el atico encima de la sala por la que se sube."""
    from PIL import Image
    o = Image.new("P", (9 * 256, (e.plantas + 1) * 144), 0)
    o.putpalette(P.imagen(bytes(256)).getpalette())
    for f in range(1, e.plantas + 1):
        for s in range(9):
            p = sala(e, f, s, AZUL if (f + s) & 1 else AMARILLA)
            if e.atajo and (f, s) in e.atajo:
                p.objeto(0, 0x0F, 6)                                   # el paraguas, donde hay que colgarse
            o.paste(P.imagen(P.indices(p.v)).crop((0, 0, 256, 144)), (256 * s, 144 * (e.plantas - f + 1)))
    s = next(s for s in range(9) if e.salas[-1][s] & F.SUBE)
    o.paste(P.imagen(P.indices(sala(e, e.plantas + 1, s).v)).crop((0, 0, 256, 144)), (256 * s, 0))
    return o


def esquema(e):
    """El plano en pequenio: una casilla por sala, los pasos, la cosa, la entrada y el atajo."""
    from PIL import Image, ImageDraw
    from vdp import PALETA
    W, H = 56, 44
    o = Image.new("RGB", (9 * W + 8, (e.plantas + 1) * H + 8), (0, 0, 0))
    d = ImageDraw.Draw(o)
    k = lambda n: tuple(PALETA[n])                                     # noqa: E731
    for f in range(1, e.plantas + 2):
        for s in range(9):
            x, y = 4 + s * W, 4 + (e.plantas + 1 - f) * H
            if f > e.plantas:
                if not e.salas[-1][s] & F.SUBE:
                    continue
                v = 9
                d.rectangle((x + 4, y + 4, x + W - 5, y + H - 5), fill=k(7))
            else:
                v = e.salas[f - 1][s]
                d.rectangle((x + 4, y + 4, x + W - 5, y + H - 5), fill=k(4) if (f, s) != (1, 4) else k(13), outline=k(15))
            for bit, vuelta, (df, ds), (cx, cy) in ((F.DERECHA, F.IZQUIERDA, (0, 1), (x + W, y + 29)), (F.IZQUIERDA, F.DERECHA, (0, -1), (x, y + 29)),
                                                    (F.SUBE, F.BAJA, (1, 0), (x + 13, y)), (F.BAJA, F.SUBE, (-1, 0), (x + 13, y + H))):
                if v & bit and (f <= e.plantas):
                    if f + df > e.plantas or e.salas[f + df - 1][s + ds] & vuelta:    # de ida y vuelta
                        d.rectangle((cx - 4, cy - 3, cx + 4, cy + 3), fill=k(15 if ds else 3))
                    else:                                              # de un solo sentido
                        p = [(-5, -5), (-5, 5), (5, 0)]
                        d.polygon([(cx + (a if ds > 0 else -a), cy + b) if ds else (cx + b, cy + (-a if df > 0 else a)) for a, b in p], fill=k(9))
            if v & 15 < 7:
                im = P.Pintor()
                im.loseta(v & 15, 0, 0)
                o.paste(corta(im, (0, 0, 16, 16), 1).convert("RGB"), (x + 20, y + 14))
            if e.atajo and (f, s) in e.atajo:
                d.ellipse((x + 38, y + 8, x + 46, y + 16), fill=k(8))
    return o.resize((o.width * 2, o.height * 2), 0)


def guarda(im, carpeta, n):
    im.save(os.path.join(carpeta, n))


def todas(carpeta):
    from PIL import Image
    os.makedirs(carpeta, exist_ok=True)
    g = lambda im, n: guarda(im, carpeta, n)                           # noqa: E731
    p = P.Pintor()
    p.titulo()
    g(P.imagen(P.indices(p.v, False)).resize((512, 384), 0), "titulo.png")
    # las salas
    for n, k in (("azul", AZUL), ("amarilla", AMARILLA)):
        g(P.imagen(P.indices(sala(F.EDIFICIOS[0], 1, 4, k).v)).resize((512, 384), 0), "sala_%s.png" % n)
    g(P.imagen(P.indices(sala(F.EDIFICIOS[0], 3, 0).v)).resize((512, 384), 0), "sala_atico.png")
    for e in F.EDIFICIOS:
        im = edificio(e)
        g(im, "edificio_%d.png" % (e.n + 1))
        g(im.convert("RGB").resize((im.width // 3, im.height // 3), Image.BOX), "edificio_%d_peq.png" % (e.n + 1))
        g(esquema(e), "esquema_%d.png" % (e.n + 1))
    # las cosas
    for i, n in enumerate(COSAS + ["tarro", "cofre"]):
        p = P.Pintor()
        p.loseta(i if i < 8 else 0x14 + i - 8, 0, 0)
        g(corta(p, (0, 0, 16, 16)), "cosa_%s.png" % n)
    # Jackie
    for n in range(14):
        if n != 6:
            p = jackie(n, True, altura=-20 if n in (4, 5, 12, 13) else 0)
            g(corta(p, (40, 16, 80, 80)), "jackie_%02d.png" % n)
    g(une([corta(jackie(8, c), (40, 40, 72, 80)) for c in (True, False)]), "jackie_con_y_sin_gorra.png")
    g(corta(jackie(6), (40, 40, 80, 80)), "jackie_postura_6_sin_uso.png")
    p = P.Pintor()
    for i, (k, y) in enumerate(((4, 0), (11, 0), (5, 14), (5, 30))):
        p.sprite(k, 16, 16 + y, 1 + i, 0x37 + i)
    g(corta(p, (8, 8, 40, 64)), "jackie_vencido.png")
    caja = (24, 16, 104, 72)
    for t, n in TIPOS.items():
        if t == 11:
            cc = (24, 0, 104, 104)
            f = [enemigo(t, x, c=8) for x in ANDAR[t]]
        else:
            cc = caja
            f = [enemigo(t, x) for x in ANDAR[t]]
        g(corta(f[0], cc), "enemigo_%s.png" % n)
        anima([corta(x, cc) for x in f], [12] * 4, os.path.join(carpeta, "anima_%s.gif" % n))
        if t in PEGAR:
            g(une([corta(enemigo(t, x, a), cc) for x, a in PEGAR[t]]), "enemigo_%s_pega.png" % n)
            q = [corta(f[i % 4], cc) for i in range(4)] + [corta(enemigo(t, x, a), cc) for x, a in PEGAR[t]]
            anima(q, [12] * 6, os.path.join(carpeta, "anima_%s_pega.gif" % n))
        if t < 8:
            g(corta(enemigo(0, CAIDA[t]), caja), "enemigo_%s_cae.png" % n)
    g(corta(enemigo(0, 0x2B), caja), "chispazo.png")
    p = P.Pintor()
    for i in range(3):
        p.figura(0x2C + i, 1 + 3 * i, 1)
    g(corta(p, (0, 0, 88, 48)), "dragon_del_atico.png")
    p = P.Pintor()
    p.loseta(0x0A, 1, 0)
    p.loseta(0x0B, 3, 0)
    g(corta(p, (0, 0, 48, 16)), "rotulo_ponyca.png")
    # Jackie en movimiento: de la vuelta en que cambia cada postura (0x8D64-0x8DFE)
    andar = lambda l, n, dur=6, **k: anima([corta(jackie(i, **k), (32, 24, 88, 80)) for i in l], [dur] * len(l),  # noqa: E731
                                           os.path.join(carpeta, "anima_%s.gif" % n))
    andar((0, 1, 2, 1), "jackie_anda")
    andar((1, 3), "jackie_anda_al_fondo")
    andar((10, 11), "jackie_patadas")
    andar((7, 8, 9, 8), "jackie_punetazos")
    for alto, n in ((-13, "salto"), (-17, "salto_con_zapatos")):
        v, z, l = alto, 0, [(8, 0)]
        while True:
            v += 2
            z += v
            if z >= 0:
                break
            l.append((5 if v in (3, 5) else 4, z))
        l += [(3, 0), (8, 0)]
        anima([corta(jackie(i, altura=a, y=0x60), (32, 8, 88, 136), 3) for i, a in l], [6] * len(l), os.path.join(carpeta, "anima_jackie_%s.gif" % n))
    # la barra de fuerza y las letras
    ims = []
    for f, t in ((20, 20), (13, 20), (6, 36), (60, 60)):
        p = P.Pintor()
        p.texto(0x81C3)
        p.fuerza(f, t, 0x80 if f == 20 else 0xFF)
        ims.append(corta(p, (8, 160, 172, 192), 2))
    o = Image.new("P", (ims[0].width, 4 * 72 - 8), 0)
    o.putpalette(ims[0].getpalette())
    for i, im in enumerate(ims):
        o.paste(im, (0, 72 * i))
    g(o, "barra_de_fuerza.png")
    p = P.Pintor()
    for n in range(64):
        p.letra(0xF0, 0x20 + n, 1 + 2 * (n % 16) // 1 % 32, 1 + 3 * (n // 16))
    g(corta(p, (0, 0, 256, 48), 2), "letras.png")
    # lo que nadie usa
    p = P.Pintor()
    p.loseta(0x1A, 1, 1)
    p.sprite(15, 40, 8, 1, 0x31)
    p.sprite(15, 64, 8, 2, 0x34)
    g(corta(p, (0, 0, 88, 32)), "sin_uso.png")
    # el byte 0x54D9: un punto del pantalon del tipo 7; en el volcado [!] vale 0 y el punto falta
    a = enemigo(7, 0x1A)
    b = enemigo(7, 0x1A)
    q = (7 << 8) + 8 * 8 + 1
    assert b.v[q] == F.B(0x54D9)[0]
    b.v[q] = 0x00
    g(une([corta(x, (48, 32, 72, 64), 8) for x in (a, b)], 16), "byte_54D9.png")


if __name__ == "__main__":
    todas(sys.argv[1] if len(sys.argv) > 1 else "work/web")
