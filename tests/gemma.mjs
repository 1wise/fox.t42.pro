// Timestamp: 2026-12-18 | Version: 0.7.1 | Author & Credits: https://www.alawise.es/1-s
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {execFileSync} from 'node:child_process';
import {paginas,orden,leerBarco,carta,examen} from '../web/public/zorro/barcos.mjs';
import {preparar,locales} from '../web/public/zorro/companeros.mjs';
const web=new URL('../web/public/zorro/',import.meta.url);
assert.equal(paginas.length,8);
for(const fila of orden)assert.deepEqual([...fila].sort(),[0,1,2,3]);
for(const cad of ['G','123456789','0','12344z','123412341','<1>',null,1234,[]])
  assert.throws(()=>leerBarco(cad));
const fin=new Set(),claves=new Set();
for(let x=0;x<4**8;x++){
  const clave=x.toString(4).padStart(8,'0').replace(/./g,k=>Number(k)+1);
  const datos=leerBarco(clave);
  assert.equal(datos.fin,true);
  assert.equal(datos.cuenta.reduce((a,b)=>a+b),8);
  const ult=datos.hojas.slice().reverse().find(h=>datos.cuenta[h.i]===Math.max(...datos.cuenta));
  assert.equal(datos.pie,ult.i);
  assert.ok(carta(datos).includes('recuerdo'));
  fin.add(datos.pie);
  const ruta=datos.hojas.map(h=>h.pag.opciones.findIndex(o=>o[1]===h.resultado)).join('');
  claves.add(ruta);
}
assert.equal(fin.size,4);
assert.equal(claves.size,65536);
const ipxe=readFileSync(new URL('gemma.ipxe',web),'ascii');
assert.equal(ipxe,execFileSync(process.execPath,['t42d/gemma.mjs'],{encoding:'utf8',cwd:new URL('../',import.meta.url)}));
assert.equal(examen.length,3);
examen.forEach(([,opciones,idx],n)=>{
  assert.equal(opciones.length,4);
  const sig=n===2?'gmhonor':'juicio'+(n+1);
  assert.ok(ipxe.includes('item --key '+(idx+1)+' '+sig+' ['+(idx+1)+'] '));
});
assert.ok(ipxe.includes('Plaza honorifica'));
const etiquetas=[...ipxe.matchAll(/^:(\w+)$/gm)].map(x=>x[1]);
assert.equal(etiquetas.length,new Set(etiquetas).size);
for(const [,dest] of ipxe.matchAll(/(?:goto |item --key \d )(\w+)/g))assert.ok(etiquetas.includes(dest),dest);
assert.equal(ipxe.match(/^set gm_lib \$.*$/gm).length,32);
assert.equal(ipxe.match(/^menu Un momento/gm).length,paginas.flatMap(p=>p.opciones).filter(o=>o[2]).length);
assert.equal(ipxe.match(/^menu Un momento/gm).length,7);
for(const [n,fila] of orden.entries())for(const [j,i] of fila.entries()){
  const parte=ipxe.split(':gm'+n+'_'+(j+1)+'\n')[1].split('\nmenu '+paginas[n].titulo.normalize('NFD').replace(/[\u0300-\u036f]/g,''))[0];
  assert.ok(parte.includes('set gm_lib ${gm_lib}'+(j+1)));
  assert.equal(parte.includes('menu Un momento'),Boolean(paginas[n].opciones[i][2]));
}
for(const comp of ['Mariane','Puck','Miniyo.v2']){
  const req={companero:comp,escena:'patio',pregunta:'¿Un barco?',frase:'Navega.',infantil:true};
  const loc=preparar({...req,modelo:locales[2]});
  assert.ok(loc.datos.pregunta.includes(comp));
  assert.ok(loc.datos.pregunta.includes('todas las edades'));
  assert.ok(!loc.api);
  assert.throws(()=>preparar({...req,modelo:'qwen'}));
  const api=preparar({...req,modelo:'qwen',exacto:'test',clave:'TEST_ONLY'});
  assert.equal(api.cab['X-Jeeves-Key'],'TEST_ONLY');
  assert.ok(!JSON.stringify(api.datos).includes('TEST_ONLY'));
}
console.log('PASS 65536 routes, 4 endings, 7 warnings, generated iPXE menus, 3 companions');
