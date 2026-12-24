"""El cartucho ejecutado contra lo que dice el listado. Hace falta la BIOS de un MSX japones (variable MSX_BIOS), numpy y gcc: sin ellos, falla."""
import os
import sys
import unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "tools"))
import escenas as E  # noqa: E402
import formatos as F  # noqa: E402
import imagenes as I  # noqa: E402
import partida as J  # noqa: E402
import pinta as P  # noqa: E402
import sonidos  # noqa: E402
from camara import NEGRO, Camara  # noqa: E402
from maquina import (ALTURA, ATICO, BUCLE, COLUMNA_SALA, ENEMIGOS, FASE, FUERZA, FUERZA_MAX, INICIO, MUERTE, OBJETO, OTRA_FASE, PLANTA, POSTURA,  # noqa: E402
                     PUERTAS, PUNTOS, QUEDAN, RECORD, SALA, TIENE, TITULO, TURNO, X, Y, Maquina)


class ConMaquina(unittest.TestCase):
    def setUp(self):
        self.m = Maquina()
        self.r = self.m.mem
        self.m.enciende()

    def vueltas(self, n, *teclas):
        self.m.pulsa(*teclas)
        self.assertEqual(self.m.vueltas(n), BUCLE)

    def pon_enemigo(self, t, c, f, dx=0, dy=0, reloj=200, golpes=99, estado=0):
        """A mano en la memoria: solo para medir."""
        for i, v in enumerate((t, estado, c, f, dx & 255, dy & 255, reloj, golpes, 0xFF)):
            self.r[ENEMIGOS + i] = v
        self.r[QUEDAN] = 1


class Pantallas(ConMaquina):
    def test_presentacion_y_demostracion(self):
        m = Maquina()
        m.hasta(F.W(0x4002))
        c = Camara(m)
        c.graba = False
        self.assertEqual(c.hasta(0x878B), 0x878B)
        self.assertEqual(c.hasta(BUCLE), BUCLE)
        self.assertEqual(c.hasta(INICIO), INICIO)
        self.assertEqual(self.r[TURNO], 0xFF)
        self.assertGreater(c.vistas, 550)
        self.assertEqual(c.distintos, 0)

    def test_titulo_y_salas_sin_ejecutar(self):
        """Lo que monta tools/pinta.py de una vez, sin repetir llamadas, contra el cartucho: el titulo y las 243 combinaciones de edificio, planta y columna."""
        p = P.Pintor()
        p.titulo()
        self.assertEqual(P.indices(p.v, False), self.m.indices(False))
        self.m.empieza()
        r, m, n = self.r, self.m, 0
        for e in F.EDIFICIOS:
            for planta in range(1, e.plantas + 2):
                for s in range(9):
                    r[FASE], r[0xF020], r[PLANTA], r[COLUMNA_SALA], r[0xF031], r[TIENE] = e.n + 1, e.plantas, planta, s, 0, 0x80
                    m.z.pc, m.z.sp = SALA, 0xEFFF
                    self.assertEqual(m.hasta(0x88BB), 0x88BB)
                    q = P.Pintor()
                    q.sala(e.plantas, planta > e.plantas, r[0xF042], e.n + 1, m.w(PUNTOS), m.w(RECORD), r[FUERZA], r[FUERZA_MAX], r[TIENE])
                    self.assertEqual(P.rapido(m, q.v, False).translate(NEGRO), m.indices(False).translate(NEGRO), (e.n, planta, s))
                    self.assertEqual(r[PUERTAS], 0x9F if planta > e.plantas else e.salas[planta - 1][s])
                    self.assertIn(r[0xF042], (7,) if planta > e.plantas else (5, 10))
                    n += 1
        self.assertEqual(n, 243)


class Partida(ConMaquina):
    def test_seis_edificios_y_otra_vez_el_primero(self):
        """tools/partida_final.txt: solo con las teclas, desde el arranque hasta el septimo edificio, que es otra vez el primero."""
        m, r = self.m, self.r
        m.empieza()
        cambios, antes = [], None
        for k in E.jugada():
            self.assertEqual(J.vuelta(m, k), BUCLE)
            a = (m.w(FASE), r[ATICO])
            if a != antes:
                cambios.append(a)
                antes = a
        self.assertEqual(cambios, [(f, a) for f in range(1, 7) for a in (0, 7)] + [(7, 0)])
        self.assertEqual((r[0xF020], r[FUERZA_MAX]), (2, 60))
        self.assertGreater(m.puntos(), 100000)

    def test_salas_y_enemigos(self):
        """En cada sala de la partida: cuantos salen y de que tipo (0x85EF-0x8695)."""
        m, r = self.m, self.r
        m.empieza()
        antes = None
        tipos = set()
        for k in [None] + E.jugada():
            if k is not None:
                self.assertEqual(J.vuelta(m, k), BUCLE)
            a = (m.w(FASE), r[PLANTA], r[COLUMNA_SALA])
            if a != antes:
                antes = a
                es = m.enemigos()
                if not es:
                    continue
                t = 2 + (a[0] - 1) % 6
                self.assertIn(len(es), (t,) if r[ATICO] else range(1, t))
                for i, x in enumerate(es):
                    tipos.add(x[0])
                    if r[0xF042] == 5:
                        self.assertIn(x[0], range(8, 12))
                    else:
                        self.assertLessEqual(x[0], len(es) - i)
        self.assertEqual(tipos, set(range(1, 12)))


class Reglas(ConMaquina):
    def setUp(self):
        super().setUp()
        self.m.empieza()

    def test_con_enemigos_no_se_sale(self):
        r = self.r
        r[QUEDAN], r[ENEMIGOS], r[X], r[Y] = 1, 0xFF, 6, 0x4C
        self.vueltas(6, "izquierda")
        self.assertEqual((r[X], r[COLUMNA_SALA]), (5, 4))
        r[QUEDAN] = 0
        self.vueltas(2, "izquierda")
        self.assertEqual(r[COLUMNA_SALA], 3)

    def test_vuelven_a_salir(self):
        r = self.r
        r[QUEDAN], r[ENEMIGOS], r[TURNO] = 0, 0xFF, 0xFD
        self.vueltas(2)
        self.assertEqual(r[QUEDAN], 0)
        self.vueltas(2)
        self.assertEqual(r[QUEDAN], 1)

    def alto(self):
        h = 0
        self.vueltas(2)
        self.m.pulsa("espacio")
        for _ in range(20):
            self.m.vueltas(1)
            self.m.pulsa()
            h = max(h, -self.r[ALTURA] & 255)
        return h

    def test_saltos(self):
        r = self.r
        r[QUEDAN], r[ENEMIGOS] = 0, 0xFF
        self.assertEqual(self.alto(), 36)
        r[TIENE] = 0x82
        self.assertEqual(self.alto(), 64)
        r[TIENE] = 0x02                                                # sin la gorra no sirven
        self.assertEqual(self.alto(), 36)

    def test_golpes(self):
        """Lo que quita cada golpe, sin guantes, con guantes y con guantes pero sin gorra. En el aire solo cuenta por debajo de 20 puntos de altura."""
        r = self.r
        for tiene, suelo, aire in ((0x80, 1, 2), (0x88, 2, 4), (0x08, 1, 2)):
            for salto in (False, True):
                r[X], r[Y], r[TIENE], r[ALTURA], r[TURNO], r[0xF025] = 0x17, 0x3C if salto else 0x40, tiene, 0, 0, 0
                r[0xF026] = r[0xF027] = 0
                self.pon_enemigo(1, 13, 8)
                quita, antes = [], 99
                if salto:
                    self.vueltas(1, "espacio")
                for _ in range(11):
                    r[ENEMIGOS + 2], r[ENEMIGOS + 3], r[FUERZA] = 13, 8, 20
                    r[ENEMIGOS + 4] = r[ENEMIGOS + 5] = 0
                    r[ENEMIGOS + 6] = 200
                    self.vueltas(1, *(("graph",) if not salto or r[ALTURA] == 256 - 27 and r[0xF046] < 128 else ()))
                    if r[ENEMIGOS + 7] != antes:
                        quita.append(antes - r[ENEMIGOS + 7])
                        antes = r[ENEMIGOS + 7]
                self.assertEqual(set(quita), {aire if salto else suelo}, (tiene, salto, quita))

    def test_lo_que_quita_cada_uno(self):
        """El cuerpo y el arma de cada tipo, sin chaleco, con chaleco y gorra (la mitad) y con chaleco sin gorra."""
        r = self.r
        cuerpo = {1: 1, 2: 1, 3: 1, 4: 3, 5: 2, 6: 2, 7: 2, 8: 1, 9: 1, 10: 1, 11: 2}
        arma = {3: 4, 4: 8, 5: 6, 6: 10, 7: 8}
        for tiene, parte in ((0x80, 1), (0x84, 2), (0x04, 1)):
            for tabla, x in ((cuerpo, 0x1C), (arma, 0x18)):
                for t, vale in tabla.items():
                    vistos = set()
                    for _ in range(150):
                        self.pon_enemigo(t, 14, 9, dx=0 if x == 0x1C else -1)
                        r[X], r[Y], r[FUERZA], r[TIENE], r[ALTURA], r[TURNO] = x, 0x48, 40, tiene, 0, 1
                        for _ in range(4):
                            antes = r[FUERZA]
                            if r[ENEMIGOS] < 0xC8 and x == 0x18:
                                r[ENEMIGOS + 2], r[ENEMIGOS + 4], r[ENEMIGOS + 5] = 14 if r[ENEMIGOS + 1] and t != 3 else 15, 0xFF, 0
                            self.vueltas(1)
                            if r[FUERZA] != antes:
                                vistos.add(antes - r[FUERZA])
                    if vale // parte:
                        self.assertIn(vale // parte, vistos, (t, tiene, vistos))
                    self.assertLessEqual(vistos, {cuerpo[t] // parte, arma.get(t, 0) // parte}, (t, tiene))

    def test_el_que_sale_hacia_arriba_se_queda_clavado(self):
        r = self.r
        self.pon_enemigo(1, 10, 8, dx=1, dy=63, reloj=59)
        r[X], r[Y] = 0x34, 0x6C
        sitios = []
        for _ in range(26):
            self.vueltas(1)
            sitios.append((r[ENEMIGOS + 2], r[ENEMIGOS + 3]))
        self.assertEqual(set(sitios[:20]), {(10, 8)})

    def test_agujero(self):
        """Edificio 6, primera planta, sala 5: con el paraguas se sube a la quinta."""
        r, m = self.r, self.m
        r[FASE], r[0xF020], r[PLANTA], r[COLUMNA_SALA] = 6, 5, 1, 5
        m.z.pc, m.z.sp = SALA, 0xEFFF
        self.assertEqual(m.hasta(BUCLE), BUCLE)
        e = m.guarda()
        for tiene, donde in ((0x01, (5, 4)), (0x80, (1, 5))):
            m.recupera(e)
            r[TIENE], r[X], r[Y] = tiene, 0x1D, 0x48
            self.vueltas(1)
            self.vueltas(1, "espacio")
            m.pulsa()
            for _ in range(20):
                m.vueltas(1)
                r[FUERZA] = 20
            self.assertEqual((r[PLANTA], r[COLUMNA_SALA]), donde)

    def test_vueltas_y_numeros(self):
        """El edificio 100 se escribe 00, los puntos dan la vuelta en 6.553.600 y el 256 sale con el plano que no le toca (0x879F, 0x85F2)."""
        r, m = self.r, self.m
        for antes, plantas in ((6, 2), (99, 4), (254, 3), (255, 3)):
            m.pw(FASE, antes)
            m.z.pc, m.z.sp = OTRA_FASE, 0xEFFF
            self.assertEqual(m.hasta(0x87AD), 0x87AD)
            self.assertEqual(r[0xF020], plantas, antes)
        self.assertEqual([F.EDIFICIOS[(n - 1) % 6].plantas for n in (7, 100, 255, 256)], [2, 4, 3, 4])
        m.pw(PUNTOS, 65530)
        m.z.b, m.z.c, m.z.sp = 0, 50, 0xEFF0
        m.pw(0xEFF0, 0x88D5)
        m.z.pc = 0x83DD
        self.assertEqual(m.hasta(0x88D5), 0x88D5)
        self.assertEqual((m.w(PUNTOS), m.w(RECORD)), (44, 100))


class Secretos(ConMaquina):
    def setUp(self):
        super().setUp()
        self.m.empieza()

    def test_ctrl_con_f1_f2_f3(self):
        r = self.r
        v = []
        for _ in range(5):
            self.vueltas(1, "ctrl", "f1")
            v.append(r[TIENE])
        self.assertEqual(v, [0x85, 0x8F, 0x9F, 0xBF, 0xFF])
        for _ in range(12):
            self.vueltas(1, "ctrl", "f2")
        self.assertEqual((r[FUERZA], r[FUERZA_MAX]), (60, 60))
        self.assertGreater(r[QUEDAN], 0)
        p = self.m.puntos()
        self.vueltas(1, "ctrl", "f3")
        self.assertEqual((r[QUEDAN], self.m.puntos()), (0, p))         # sin puntos

    def test_sin_ctrl_nada(self):
        r = self.r
        antes = (r[TIENE], r[FUERZA_MAX], r[QUEDAN])
        self.vueltas(2, "f1", "f2", "f3")
        self.assertEqual((r[TIENE], r[FUERZA_MAX], r[QUEDAN]), antes)

    def test_stop_y_f5(self):
        m = self.m
        m.pulsa("stop")
        self.assertEqual(m.hasta(0x89EF), 0x89EF)
        m.pulsa("f5")
        self.assertEqual(m.hasta(OTRA_FASE), OTRA_FASE)
        m.pulsa()
        self.assertEqual(m.hasta(BUCLE), BUCLE)
        self.assertEqual(m.w(FASE), 2)


class Sonido(unittest.TestCase):
    def test_las_musicas(self):
        c = {d: sonidos.captura(d) for _, d in sonidos.MUSICAS}
        self.assertEqual({d for d, x in c.items() if x[1] is not None}, {0})
        self.assertEqual([len(c[d][0]) for d in range(1, 5)], [258, 514, 662, 562])
        self.assertEqual(len(c[0][0]) - c[0][1], 2160)                 # 36 segundos y otra vez
        self.assertFalse(any(a in (4, 5, 10) for q in c[0][0] for a, _ in q))    # la de la partida no toca la tercera voz

    def test_la_puerta(self):
        e = sonidos.puerta()
        self.assertEqual(len(e), 8 * 384)
        self.assertEqual([v for _, v in e], [b >> 7 - i & 1 for b in F.B(0x9780, 384) for i in range(8)])
        self.assertAlmostEqual((e[-1][0] - e[0][0]) / 3579545, 0.26, 2)


if __name__ == "__main__":
    unittest.main()
