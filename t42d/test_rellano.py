# Timestamp: 2026-12-16 | Version: 0.4.0 | Author & Credits: https://www.alawise.es/1-s
from itertools import product
from pathlib import Path
import json
import tempfile
import unittest
import rellano


class Rellano(unittest.TestCase):
    def test_reparto(self):
        for opcion in product(*rellano.PAPELES.values()):
            voces = dict(zip(rellano.PAPELES, opcion))
            titulo, filas = rellano.escena("tres", voces)
            self.assertEqual(any("Puck:" in s for _,s in filas), voces["aparte"] != "callar")
            self.assertIn("una", [k for k,_ in filas])
            for paso in ("bloque","vecinos","tres","una"):
                titulo, filas = rellano.escena(paso, voces)
                self.assertTrue(titulo.isascii())
                for _,texto in filas:
                    self.assertTrue(texto.isascii())
                    self.assertLessEqual(len(texto),74)
                    self.assertNotRegex(texto.lower(),"miniyo|bebe|alpine|espejo|qwen|gemma|gpt")
    def test_solo_identificadores(self):
        with tempfile.TemporaryDirectory() as tmp:
            ruta = Path(tmp)/"ensayo.json"
            ruta.write_text(json.dumps(rellano.BASE))
            self.assertEqual(rellano.cargar(ruta),rellano.BASE)
            for cambio in ({"aparte":"fuente\\ntexto"}, {"nota":"sello"}, {"extra":"a"}):
                ruta.write_text(json.dumps(rellano.BASE | cambio))
                with self.assertRaises(ValueError):
                    rellano.cargar(ruta)
