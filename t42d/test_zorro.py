# Timestamp: 2026-12-16 | Version: 0.4.0 | Author & Credits: https://www.alawise.es/1-s
"""Exercise the public iPXE operations without a network boot or real players."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from copy import deepcopy
from itertools import product
from collections import Counter
import json
import re
import sqlite3
import tempfile
import unittest

import t42d
import tintas
import zorro

RUTA = "d2 c3 b4 c5 d6 c7 b8".split()


class Caza(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.ruta = tmp.name+"/prueba.sqlite3"
        t42d.inicializar(self.ruta)
        self.sid = self.alta()

    def alta(self):
        return re.search("set t42_sid ([0-9a-f]{48})", self.op("inicio", ""))[1]

    def op(self, op="ver", sid=None, codigo=""):
        with closing(sqlite3.connect(self.ruta)) as db:
            db.row_factory = sqlite3.Row
            db.execute("PRAGMA foreign_keys=ON")
            with db:
                menu = t42d.procesar(db, self.sid if sid is None else sid, op, codigo)
        self.assertTrue(menu.isascii() and menu.startswith("#!ipxe"))
        self.assertLessEqual(len(re.findall("^item ", menu, re.M)), 20)
        return menu

    def estado(self, sid=None):
        with closing(sqlite3.connect(self.ruta)) as db:
            fila = db.execute("SELECT estado FROM zorros WHERE sid=?", (sid or self.sid,)).fetchone()
        return json.loads(fila[0]) if fila else None

    def paso(self, op, sid=None):
        return self.op("z%d_%s" % (self.estado(sid)["rev"], op), sid)

    def viaje(self, consultas=(), sid=None):
        if consultas:
            self.paso("aviso", sid)
            self.paso("adaptar", sid)
        else:
            self.paso("manual", sid)
        for i, pos in enumerate(RUTA):
            if i < len(consultas):
                self.paso("consultar", sid)
                self.paso("c"+str(consultas[i]), sid)
                self.paso("volver", sid)
            menu = self.paso("m"+pos, sid)
        self.assertIn("Revision privada", menu)
        return menu

    def test_consentimiento_y_orden(self):
        self.assertIn("1/2", self.op("duo"))
        self.assertIn("1/2", self.paso("adaptar"))
        self.paso("manual")
        self.assertNotIn("vistas", self.estado())
        self.assertNotIn("Equipo ", self.op("unir", codigo="00000000"))
        self.assertIn("Zorro e1", self.paso("mh8"))
        self.assertIn("Zorro e1", self.paso("seguir"))

    def test_mixto_revision_y_descarte(self):
        menu = self.viaje([0,0,2,2,0,2])
        self.assertEqual(self.estado()["elegidos"], 5)
        self.assertNotIn("lineas", self.estado())
        self.assertIn("[x] [D] Data / Verde", menu)
        self.assertIn("[x] [M] Monitor / Azul", menu)
        self.paso("rol2")
        self.paso("rol1")
        self.assertIn("Data Systems", self.paso("seguir"))
        self.assertEqual(self.estado()["elegidos"], 3)
        self.assertIn("Sin preferencia", self.op("olvidar"))
        self.assertIn("2/2", self.op())

    def test_modelo_nulo(self):
        # Exhaust all six-turn sequences with a uniform first-tool choice.
        frecuencias = Counter()
        for secuencia in product(range(4), repeat=6):
            lineas = [0]*4
            for turno, i in enumerate(secuencia):
                lineas[i] |= 1 << ((i-turno) % 4)
            salida = zorro.clasificar([secuencia.count(i) for i in range(4)], lineas)
            frecuencias[salida.bit_count()] += 1
        self.assertEqual(frecuencias, {0:3900, 1:76, 2:120})
        self.assertEqual(zorro.clasificar([5,0,0,0], [15]*4),0)
        self.assertEqual(zorro.clasificar([3,3,0,0], [1,7,0,0]),0)

    def test_sin_sugerencia_con_pocas_consultas(self):
        menu = self.viaje([0,0,0])
        self.assertIn("Sin patron",menu)
        self.paso("rol3")
        self.paso("seguir")
        self.assertEqual(self.estado()["elegidos"],8)
        self.assertNotIn("motivo",self.estado())
        self.assertNotIn("resumen",self.estado())

    def test_no_confundir_posicion_con_oficio(self):
        self.viaje([0,1,2,3,0,1,2])
        self.assertEqual(self.estado()["elegidos"], 0)

    def test_retirada_y_mismo_tablero(self):
        otro = self.alta()
        self.paso("aviso")
        self.paso("adaptar")
        self.paso("manual", otro)
        for i,pos in enumerate(RUTA):
            for sid in (self.sid, otro):
                self.paso("consultar", sid)
                self.paso("c1", sid)
                self.paso("volver", sid)
            if i == 2:
                self.paso("borrar")
            a = self.paso("m"+pos)
            b = self.paso("m"+pos, otro)
            self.assertEqual(re.findall(r"^item --gap [1-8] .*", a, re.M),
                             re.findall(r"^item --gap [1-8] .*", b, re.M))
        for sid in (otro, self.sid):
            self.assertFalse(self.estado(sid)["ayuda"])
            self.assertEqual(self.estado(sid)["elegidos"], 0)
            self.assertNotIn("lineas", self.estado(sid))

    def test_repeticiones_y_casillas(self):
        self.paso("aviso")
        self.paso("adaptar")
        self.paso("consultar")
        self.paso("c0")
        self.paso("consultar")
        self.paso("c1")
        self.assertEqual(self.estado()["lineas"], [1,0,0,0])
        op = "z%d_md2" % self.estado()["rev"]
        with ThreadPoolExecutor(2) as pool:
            list(pool.map(self.op, [op,op]))
        self.assertEqual(self.estado()["turno"], 1)
        self.paso("me1")
        self.paso("consultar")
        self.paso("c0")
        self.assertEqual(self.estado()["vistas"], ["e1"])
        self.assertEqual(self.estado()["lineas"][0], 1)

    def test_anonimo_y_angelito(self):
        self.paso("nombre")
        self.paso("n2")
        self.paso("angel")
        self.paso("a4")
        self.viaje()
        self.assertIn("Buho", self.paso("omitir"))
        self.assertIn("Mi angelito: Cyrano", self.op("cuatro"))

    def test_reparto_privado_y_llegada_tardia(self):
        otro = self.alta()
        self.viaje([0,0,1,1,0,1])
        self.paso("seguir")
        cod = re.search("Equipo ([A-F0-9]{8})", self.op("cuatro"))[1]
        self.assertNotIn("Equipo ", self.op("unir", otro, cod))
        self.viaje([0]*6, otro)
        self.paso("seguir", otro)
        menu = self.op("unir", otro, cod)
        self.assertIn("Data / Verde - Sugerida", menu)
        self.assertIn("Systems / Amarillo - Sugerida", self.op())
        self.assertNotIn("lineas", menu)
        self.assertNotIn(self.sid, menu)
        self.op("rol1")
        self.op("listo")
        self.assertIn("Tu plaza / listo", self.op("olvidar"))
        self.op("salir")
        self.assertIsNone(self.estado())

    def test_caducidad_por_persona(self):
        self.viaje([2]*6)
        self.paso("seguir")
        self.op("duo")
        self.op("rol1")
        with closing(sqlite3.connect(self.ruta)) as db, db:
            db.execute("UPDATE zorros SET actividad=0")
        self.assertIn("Tu plaza", self.op())
        self.assertEqual(self.estado()["elegidos"], 0)

    def test_lectura_comun(self):
        self.assertIn("La taza del ausente", self.paso("tintas"))
        self.viaje()
        self.paso("omitir")
        cod = re.search("Equipo ([A-F0-9]{8})", self.op("duo"))[1]
        b = self.alta()
        self.viaje(sid=b)
        self.paso("omitir", b)
        self.op("unir", b, cod)
        self.assertIn("Hoja 1", self.op("hoja1_2"))
        for i, sid in enumerate([self.sid,b]):
            self.op("rol"+str(i),sid)
            self.op("listo",sid)
        with ThreadPoolExecutor(2) as pool:
            menus = list(pool.map(lambda sid:self.op("hoja1_2",sid),[self.sid,b]))
        self.assertTrue(all("Hoja 2" in m for m in menus))
        for dia in range(2,60):
            menu = self.op(f"hoja{dia}_{dia%6}")
            self.assertIn(f"Hoja {dia+1} ", menu)
            self.assertEqual(menu.count("[0m"),6)
        self.assertIn("Hoja 60",self.op("relato",b))
        self.assertIn("R17 recibido",self.op("iniciar"))

    def test_billetes(self):
        self.viaje([0, 1, 1, 1, 1, 1])
        oficios = self.estado()["elegidos"]
        for opcion, texto in zorro.BILLETES.items():
            self.assertIn("taquilla", self.paso("anden"))
            if opcion != "mano":
                self.assertIn("cordon", self.paso("vagon"))
            self.assertIn(texto[0], self.paso(opcion))
            self.assertIn(texto[-1], self.paso("volver"))
            self.assertEqual(oficios, self.estado()["elegidos"])
        self.paso("seguir")
        self.assertNotIn("billete", self.estado())

    def test_cerco(self):
        self.paso("aviso")
        self.paso("adaptar")
        for p in "f2 e3 f4 e3 f2 e3 f4 e3 f2 e3 f4 g3 h2 g3 h2 g3 h2 g1 h2 g1 h2 g1".split():
            menu = self.paso("m"+p)
        self.assertIn("Cerco", menu)
        self.assertNotIn("vistas", self.estado())
        self.assertIn("Zorro e1",self.paso("otra"))

    def test_borrado_inmediato(self):
        self.paso("aviso")
        self.paso("adaptar")
        self.paso("c1")
        self.op("cerrar")
        self.assertIsNone(self.estado())

    def test_colores(self):
        self.assertEqual([c[1] for c in tintas.TINTAS],
                         ["Verde","Amarillo","Azul","Rojo","Violeta","Blanco"])
        for n,escena in enumerate(tintas.ESCENAS):
            self.assertEqual(len(escena),7)
            self.assertTrue(all(len(s)<72 for s in escena))
            pagina = "\n".join(tintas.pagina(1,n,-1))
            for i in range(6):
                self.assertIn(tintas.marca(i),pagina)

    def test_continuidad_de_los_seis_hilos(self):
        for dia in range(1, 31):
            destinos = set()
            for hilo in range(6):
                destino = tintas.avance(dia, hilo)
                destinos.add(destino)
                pagina = tintas.pagina(dia+1, destino, hilo)
                self.assertIn("echo ... " + tintas.ESCENAS[0][1+tintas.ORDEN.index(hilo)], pagina)
                self.assertIn(tintas.marca(hilo), next(p for p in pagina if "[1m" in p))
            self.assertEqual(destinos, set(range(1,7)))

    def test_equilibrio_del_turno(self):
        f=zorro.nueva()
        zorro.iniciar(f, True)
        for pos in RUTA:
            ant=deepcopy(f)
            for i in range(4):
                zorro.consultar(f,i)
            self.assertEqual(f["guardia"],ant["guardia"])
            self.assertEqual(f["pos"],ant["pos"])
            zorro.mover(f,pos)
        self.assertEqual(f["etapa"],"revision")
