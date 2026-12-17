# Timestamp: 2026-12-17 | Version: 0.4.2 | Author & Credits: https://www.alawise.es/1-s
"""Keep the editorial links independent of the book, deployment and visitor."""
import json
from pathlib import Path
import re
import subprocess
import unittest
from urllib.parse import urlsplit


WEB = Path(__file__).resolve().parents[1] / "web"
LIBRO = WEB / "public/zorro"
PUERTAS = WEB / "deploy/excalibur/fox"
RUTAS = {
    "aux": "https://aux.1-s.es/recipes.html",
    "t42": "https://t42.pro/#mesas",
    "kamala": "https://www.kamala.pro/es/arts/labyrinth-walking/",
    "alawise": "https://www.alawise.es/edipo-rey/",
    "jeeves": "https://ask-jeeves.pro/#banco",
}


class Fox(unittest.TestCase):
    def test_margenes(self):
        # Run the published modules, so missing or malformed entries fail CI.
        subprocess.run(["node", "--input-type=module", "-e", """
          import assert from 'node:assert/strict';
          import {libro} from './pluma.mjs';
          import {nota} from './rutas.mjs';
          const rutas = JSON.parse(process.argv[1]);
          const notas = libro.paginas.map((_, n) => nota(n));
          assert.equal(notas.length, 32);
          assert.equal(new Set(notas.map(x => x.texto)).size, 32);
          assert.deepEqual(new Set(notas.map(x => x.url)), new Set(Object.values(rutas)));
          for (const [id, url] of Object.entries(rutas)) {
            assert.equal(nota(0, id).url, url);
            assert.ok(nota(0, id).desde);
            assert.deepEqual(nota(1, id), nota(1));
          }
          for (const id of ['__proto__', 'constructor', 'aux?key=123', '<img>'])
            assert.deepEqual(nota(0, id), nota(0));
        """, json.dumps(RUTAS)], cwd=LIBRO, check=True)

    def test_enlaces(self):
        invitaciones = (PUERTAS / "enlaces.html").read_text()
        indice = (LIBRO / "index.html").read_text()
        for origen, url in RUTAS.items():
            self.assertIn(f'href="{url}"', indice)
            self.assertIn(f'href="https://fox.t42.pro/libro.html#{origen}"', invitaciones)
        # Fox redirects its root to the book. All links to the saga must
        # explicitly point to index.html, including deep links to anchors.
        for doc in LIBRO.glob("*.html"):
            for ref in re.findall('(?:href|src)="([^"]+)"', doc.read_text()):
                url = urlsplit(ref)
                if url.scheme:
                    continue
                destino = LIBRO / url.path if url.path else doc
                self.assertTrue(destino.is_file(), (doc.name, ref))
                if url.fragment:
                    self.assertIn(f'id="{url.fragment}"', destino.read_text())

