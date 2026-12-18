// Timestamp: 2026-12-18 | Version: 0.7.1 | Author & Credits: https://www.alawise.es/1-s
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {destino} from '../web/public/zorro/pasarela.mjs';
import {locales,preparar} from '../web/public/zorro/companeros.mjs';
import {codigo} from '../web/public/zorro/aventura.mjs';

const web = new URL('../web/public/zorro/',import.meta.url);
const leer = nombre => readFileSync(new URL(nombre,web),'utf8');
for (const clave of [codigo(12,'1'),codigo(0xffffffff,'11443211'),'G1','G11211121','1423','4'.repeat(160)]) {
  const url = new URL(destino({clave,alias:'private',extras:['note'],token:'secret'}));
  assert.equal(url.origin, 'https://labyrinth.t42.pro');
  assert.equal(url.search, '');
  assert.equal(url.hash, '#from=fox&clave='+clave);
}
for (const sello of ['mano','golpes','freno']) {
  assert.equal(new URL(destino({sello})).hash, '#from=fox&sello='+sello+'&receta=AUX-R2');
}
for (const clave of ['G','F7-00000000','G111111119','123','2'.repeat(161),'1234&extra=1','G5','G1\n',{},['1234']]) {
  assert.equal(destino({clave}),null);
}
assert.equal(destino({sello:'otro'}),null);
const turno={companero:'Mariane',escena:'patio',pregunta:'¿Una llave?',frase:'Aquí.',infantil:true};
assert.equal(locales[2],'gemma-3-12b-it');
for (const modelo of [locales[2],'gemini']) {
  const req=preparar({...turno,modelo,exacto:'test',clave:'test'});
  assert.ok(req.datos.pregunta.includes('Eres Mariane'));
  assert.equal(req.datos.modelo,modelo);
}
for (const nombre of ['libro.html','caza.html','cuervo.html','gemma.html']) {
  const pagina=leer(nombre);
  assert.ok(pagina.includes('<option>Mariane</option>'));
  assert.ok(pagina.includes('id="continuar"'));
  assert.ok(pagina.includes('assets/tetera.svg'));
}
for (const nombre of ['barcos.mjs','misterios.mjs','aventura.mjs','tablero.mjs','gemma.ipxe','partida.mjs','gemma.mjs']) {
  assert.ok(leer(nombre).includes('Mariane'),nombre);
  assert.ok(!leer(nombre).includes('Gemma'),nombre);
}
console.log('PASS: Mariane, model identity, portable F7, G, numeric keys and all three tickets');
