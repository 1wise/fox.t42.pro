// Timestamp: 2026-12-17 | Version: 0.7.0 | Author & Credits: https://www.alawise.es/1-s
import assert from 'node:assert/strict';
import {aventura,codigo,recuperar,nuevaSemilla,tema} from '../web/public/zorro/aventura.mjs';
import {vecinos} from '../web/public/zorro/motor.mjs';

const prev=[],temas=new Set(),pistas=new Set(),finales=new Set();
for(let i=0;i<240;i++){
  const s=nuevaSemilla(prev,()=>i%2?0:0xffffffff);
  assert.ok(!prev.slice(-4).some(x=>tema(x)===tema(s)));
  if(prev.length){
    const a=aventura(prev.at(-1)),b=aventura(s);
    assert.notEqual(a.tab.pos,b.tab.pos);
    assert.notEqual(a.titulo,b.titulo);
    assert.notDeepEqual(a.pag.opciones,b.pag.opciones);
  }
  prev.push(s);temas.add(tema(s));
}
assert.equal(temas.size,6);
for(const cod of ['F7-0000','F7-DDDDDDDD-0','F7-01234567-123412341','F7-abcdef12-','G1234','__proto__','']){
  assert.throws(()=>recuperar(cod));
}
for(let n=0;n<3000;n++){
  const s=Math.imul(n,2654435761)>>>0;
  const clave=n.toString(4).padStart(8,'0').replace(/./g,x=>Number(x)+1);
  const r=aventura(s,clave);
  const version=recuperar(codigo(s,clave).toLowerCase());
  assert.deepEqual(version,{semilla:s,clave});
  assert.equal(r.tab.pos[1],'8');
  assert.equal(r.examen.length,3);
  assert.equal(r.hojas.length,8);
  assert.equal(r.cuenta.reduce((a,b)=>a+b),8);
  assert.equal(r.cuenta[r.pie],Math.max(...r.cuenta));
  for(const [pregunta,opciones,idx] of r.examen){
    assert.equal(new Set(opciones).size,4);
    assert.ok(r.veredicto.includes(opciones[idx]),pregunta);
    pistas.add(pregunta.split(' ').slice(0,2).join(' '));
  }
  for(const h of r.hojas){
    assert.ok(h.resultado&&h.pag.mini&&h.pag.relato&&h.pag.gemma&&h.pag.titulo);
    assert.equal(new Set(h.pag.opciones.map(o=>o[0])).size,4);
    assert.equal(new Set([h.tab.pos,...h.tab.guardia]).size,5);
    assert.ok(!/undefined|null|\bde el\b/.test(h.pag.relato+h.resultado));
  }
  if(n<100){
    for(let i=0;i<8;i++){
      const anterior=aventura(s,clave.slice(0,i));
      const h=r.hojas[i];
      assert.deepEqual(anterior.pag,h.pag);
      assert.equal(anterior.tab.pos,h.origen);
      if(i<7){
        assert.ok(vecinos(h.origen,anterior.tab.guardia).includes(h.dest));
        assert.equal(String(i+2),h.dest[1]);
        if(h.tab.paso)assert.ok(vecinos(h.tab.paso.orig,[...anterior.tab.guardia,h.dest],true).includes(h.tab.paso.fin));
      }
    }
  }
  finales.add(r.hojas[7].pag.titulo);
}
assert.equal(finales.size,4);
assert.ok(pistas.size>=5);
for(const s of [0,12,34,0xffffffff]){
  assert.equal(new Set(['1','2','3','4'].map(x=>aventura(s,x).pag.titulo)).size,4);
  assert.deepEqual(aventura(s,'41223114'),aventura(s,'41223114'));
}
console.log('OK: six mysteries, clock and witness puzzles, 3,000 finished stories, 800 exact replays.');

for(let n=0;n<12;n++){
  const desenlaces=new Set(['1','2','3','4'].map(k=>aventura(n,k+'2222222').hojas[6].pag.gemma));
  assert.equal(desenlaces.size,2);
}
