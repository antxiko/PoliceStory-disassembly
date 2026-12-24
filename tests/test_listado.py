"""Lo que el reensamblado no puede cazar. Sin numpy ni PIL ni BIOS: solo la ROM y el listado."""
import collections
import hashlib
import json
import os
import re
import sys
import unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "tools"))
import formatos as F  # noqa: E402


def lee(*r):
    with open(os.path.join(RAIZ, *r), encoding="utf-8") as f:
        return f.read()


ASM, NOTAS = lee("src", "policestory.asm"), lee("src", "policestory.notes")
INS = [(int(m.group(2), 16), re.sub(r"\s+", " ", m.group(1).strip()), ";" in m.group(3))
       for m in re.finditer(r"^\t(?!def[bwms])([^;\n]+?)\s*;([0-9a-f]{4})(.*)$", ASM, re.M)]
POR_DIR = {a: t for a, t, _ in INS}
DATOS = [(int(a, 16), int(b, 16)) for a, b in re.findall(r"^D 0x([0-9A-F]{4}) 0x([0-9A-F]{4})", NOTAS, re.M)]


def alcanza(e, agujero):
    """Las salas a las que se llega desde la de salida, con o sin el agujero del techo."""
    vistas, cola = {(1, 4)}, [(1, 4)]
    while cola:
        p, s = cola.pop()
        if p > e.plantas:
            continue
        d = e.salas[p - 1][s]
        v = [(p, s - 1)] * (d >> 7 & 1) + [(p, s + 1)] * (d >> 4 & 1) + [(p + 1, s)] * (d >> 6 & 1) + [(p - 1, s)] * (d >> 5 & 1)
        if agujero and e.atajo and (p, s) in e.atajo:
            v.append(e.atajo[1 - e.atajo.index((p, s))])
        for x in v:
            if x not in vistas:
                vistas.add(x)
                cola.append(x)
    return vistas


class Listado(unittest.TestCase):
    def test_la_rom(self):
        self.assertEqual(hashlib.sha256(F.ROM).hexdigest(), "24a28256c95f1165fafc52f8ca133114fd41230a11288924c9d2edaea0552019")
        self.assertEqual((F.ROM[:2], F.W(0x4002)), (b"AB", 0x401E))

    def test_mitad_comentada(self):
        self.assertEqual(len(INS), 3321)
        self.assertGreaterEqual(sum(c for _, _, c in INS), len(INS) // 2)

    def test_las_llamadas_tienen_nombre(self):
        self.assertEqual(re.findall(r"call (?:n?[zc],|p[oe]?,|m,)?L_[0-9A-F]{4}", ASM), [])

    def test_notas_en_su_sitio(self):
        donde = [int(x, 16) for x in re.findall(r"^C 0x([0-9A-F]{4})", NOTAS, re.M)]
        self.assertEqual([hex(d) for d in donde if d not in POR_DIR], [])
        self.assertEqual([hex(d) for d, n in collections.Counter(donde).items() if n > 1], [])

    def test_ni_un_byte_sin_explicar(self):
        t = json.loads(lee("work", "policestory.trace.json"))
        dueno = bytearray(0x8000)
        for k, a, b in t["blocks"]:
            if k == "c":
                dueno[a - 0x4000:b - 0x4000] = b"\x01" * (b - a)
        self.assertEqual(sum(dueno), 6407)
        for a, b in DATOS:
            self.assertFalse(any(dueno[a - 0x4000:b - 0x4000]), hex(a))
            dueno[a - 0x4000:b - 0x4000] = b"\x02" * (b - a)
        self.assertEqual(dueno.count(0), 0)

    def test_sin_restos_de_otros(self):
        for r in (("src", "policestory.notes"), ("tools", "pinta.py"), ("tools", "camara.py"), ("tools", "imagenes.py"), ("tools", "escenas.py"),
                  ("tools", "partida.py"), ("tools", "maquina.py"), ("tools", "maquina.c"), ("tools", "sonidos.py"), ("tools", "formatos.py"), ("Makefile",)):
            t = lee(*r).lower()
            for x in ("final justice", "compile", "butamaru", "hal lab", "swing", "carvuss", "estrella fugaz", "consola", "escudo", "nave"):
                self.assertNotIn(x, t, r)

    def test_nadie_llama(self):
        """Ni un salto ni un puntero a estas direcciones, quitada la copia sobrante de 0x6500."""
        util = [i for i in range(len(F.ROM) - 1) if not 0x2500 <= i < 0x4000]
        for d, donde in ((0x811B, []), (0x8272, []), (0x8F73, []), (0x9900, []), (0x992D, ["0x9901"]), (0x9ADC, ["0x9916"]), (0x9E31, ["0x9af0"])):
            self.assertEqual([hex(i + 0x4000) for i in util if F.ROM[i] | F.ROM[i + 1] << 8 == d], donde, hex(d))
        self.assertEqual([hex(a) for a, t, _ in INS if "s_loseta_pequenia" in t], [])

    def test_efectos_que_se_piden(self):
        e = set()
        for (_, t, _), (_, s, _) in zip(INS, INS[1:]):
            if s == "call s_efecto":
                e.add(0 if t == "xor a" else int(re.fullmatch(r"ld a,0([0-9a-f]{2})h", t).group(1), 16))
        self.assertEqual(e, {0, 1, 5, 6})


class Datos(unittest.TestCase):
    def test_la_copia_sobrante(self):
        self.assertEqual(F.B(0x6500, 0x1B00), F.B(0xA500, 0x1B00))
        self.assertNotEqual(F.B(0x64FF + 0x4000 - 0x100, 0x100), F.B(0x6400, 0x100))

    def test_textos(self):
        self.assertEqual([t[3] for t in F.texto(0x8151)[0]], [b"JACKIE CHAN IN", b"COMPUTER DESIGN", b"BY T.OTSUKA", b"COPYRIGHT [1985 BY PONY,INC.", b"[1985 GOLDEN HARVEST GROUP"])
        self.assertEqual([t[3] for t in F.texto(0x81C3)[0]], [b"SCORE   HI-SCORE", b"STAGE ", b"POWER"])
        self.assertEqual([F.texto(a)[0][0][3] for a in (0x81EA, 0x81F8, 0x820C, 0x8219)], [b"GAME  OVER", b"PAUSE!", b"PENTHOUSE", b"STAGE    CLEAR"])

    def test_restos(self):
        self.assertEqual(F.B(0x94C3, 60), b"ALL SPDE\rLD HL,59\rLD A,6\rCALL SR\rPOP HL\rPOP DE\rPOP BC\rDEC L\r"[:60])
        self.assertEqual([POR_DIR[a] for a in (0x9243, 0x9246, 0x9249, 0x924B, 0x924E, 0x924F, 0x9250, 0x9251)],
                         ["call sprite_libre", "ld hl,0003bh", "ld a,006h", "call s_sprite", "pop hl", "pop de", "pop bc", "dec l"])
        self.assertEqual(F.B(0xBFA0, 11), b"MSXDOS  SYS")

    def test_los_edificios(self):
        self.assertEqual([e.plantas for e in F.EDIFICIOS], [2, 3, 3, 4, 4, 5])
        for e in F.EDIFICIOS:
            self.assertEqual(sorted(d & 15 for f in e.salas for d in f if d & 15 != 9), list(range(7)))   # las siete cosas, una vez cada una
            self.assertEqual(sum(d >> 6 & 1 for d in e.salas[-1]), 1)                                    # un solo camino al atico
        self.assertEqual([e.atajo for e in F.EDIFICIOS], [None, None, None, ((1, 3), (1, 5)), ((4, 5), (3, 6)), ((5, 4), (1, 5))])

    def test_el_agujero_hace_falta_en_el_sexto(self):
        faltan = [27 // 27 * (9 * e.plantas + 1 - len(alcanza(e, False))) for e in F.EDIFICIOS]
        self.assertEqual(faltan, [0, 0, 0, 0, 5, 10])
        self.assertEqual([9 * e.plantas + 1 - len(alcanza(e, True)) for e in F.EDIFICIOS], [0] * 6)
        self.assertFalse(any(p > 5 for p, _ in alcanza(F.EDIFICIOS[5], False)))
        self.assertIn(0x16, [F.EDIFICIOS[4].salas[p - 1][s] for p in (4,) for s in range(9) if (p, s) not in alcanza(F.EDIFICIOS[4], False)])

    def test_puntos_y_golpes(self):
        self.assertEqual(list(F.B(0x8698, 11)), [2, 2, 4, 9, 5, 7, 7, 1, 1, 1, 1])
        self.assertEqual(list(F.B(0x9113, 11)), [1, 2, 5, 10, 20, 30, 100, 1, 1, 1, 1])

    def test_el_que_sale_hacia_arriba(self):
        """0x866C: srl, sin signo. -4 puntos deberian ser -1 casilla y dan 63."""
        self.assertEqual((POR_DIR[0x866C], POR_DIR[0x866E]), ("srl e", "srl e"))
        pasos = [F.B(0x82DD + 2 * i, 2) for i in range(8)]
        self.assertEqual([p[1] >> 2 for p in pasos], [63, 63, 0, 1, 1, 1, 0, 63])

    def test_el_byte_54D9(self):
        self.assertEqual(F.B(0x54D9), b"\x00")
        self.assertEqual(divmod(0x54D9 - 0x4100, 192), (0x1A, 89))     # figura 1A, cuarta fila de patrones, tercera casilla, linea 1


if __name__ == "__main__":
    unittest.main()
