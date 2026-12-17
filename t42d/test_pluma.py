# Timestamp: 2026-12-17 | Version: 0.4.1 | Author & Credits: https://www.alawise.es/1-s
"""Prove that a choice sequence identifies the same pages in RAM and in print."""
from itertools import product
from collections import deque
from pathlib import Path
import json
import re
import subprocess
import unittest

import edicion
import pluma

raiz = Path(__file__).resolve().parents[1]
web = raiz / "web" / "public" / "zorro"
if not web.is_dir():
    web = raiz / "web"


class Libro(unittest.TestCase):
    def test_publicaciones(self):
        guion = (web / "zorro.ipxe").read_text(encoding="ascii")
        self.assertEqual(guion, "\n".join(edicion.generar())+"\n")
        self.assertEqual((web / "pluma.mjs").read_text(), pluma.exportar())
        menus = dict(re.findall(r"^:(\w+)\n([\s\S]*?)(?=^:\w+\n|\Z)",guion,re.M))
        for n, pag in enumerate(pluma.PLIEGO):
            menu = menus["lz"+str(n)]
            self.assertEqual(set(pag["orden"]),set(range(4)))
            for k,i in enumerate(pag["orden"],1):
                accion = f"lz{n}_{i}"
                self.assertIn(f"item --key {k} {accion} ",menu)
                self.assertIn("set lz_sig lz"+str(pag["sig"][i])+"\n",menus[accion])
                self.assertIn(pluma.texto(pag["frases"][i]), menus[accion])
                self.assertIn(pluma.texto(pag["preguntas"][i]),menus[f"leer{n}_{i}"])

    def test_lecturas(self):
        # Cover all choices of each reachable page and every first seven-digit group.
        cola, vistos = deque([(0,"")]), set()
        rutas = ["".join(p) for p in product("1234",repeat=7)]
        while cola:
            n, clave = cola.popleft()
            if n in vistos:
                continue
            vistos.add(n)
            pag = pluma.PLIEGO[n]
            for k,i in enumerate(pag["orden"],1):
                rutas.append(clave+str(k))
                cola.append((pag["sig"][i],clave+str(k)))
        self.assertEqual(len(vistos),32)
        rutas.extend(["123422143123443", "13424231"*128])
        casos = []
        for clave in rutas:
            n=0
            orden=[]
            for t in clave:
                pag = pluma.PLIEGO[n]
                i = pag["orden"][int(t)-1]
                orden.append(i)
                n=pag["sig"][i]
            ganador=max(set(orden), key=lambda i:(orden.count(i), -orden[::-1].index(i)))
            casos.append([clave,n,ganador,[orden.count(i) for i in range(4)]])
        prueba = """
import {leer} from './pluma.mjs';
import {readFileSync} from 'node:fs';
import assert from 'node:assert/strict';
for (const [clave, n, fuerte, cuentas] of JSON.parse(readFileSync(0,'utf8'))) {
  const f=leer(clave);
  assert.equal(f.n,n);
  assert.equal(f.hojas.length,clave.length);
  assert.equal(f.fuerte,fuerte);
  assert.deepEqual(f.cuentas,cuentas);
}
assert.throws(()=>leer('43x'));
"""
        subprocess.run(["node","--input-type=module","-e",prueba],cwd=web,
                       input=json.dumps(casos).encode(),check=True)
