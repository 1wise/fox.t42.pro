import test from 'node:test';
import assert from 'node:assert/strict';
import {crearRitmo} from '../web/public/zorro/ritmo-fase1.mjs';
test('excluye Ausencia y distingue el primer paso de su revisita',()=>{
  let t=0;const r=crearRitmo(undefined,()=>t);
  r.mostrar('folio:');t=12000;r.decision();r.mostrar('folio:1');
  t=17000;r.ausencia(true);t=99000;r.ausencia(false);
  r.mostrar('folio:');t=123000;r.decision();r.mostrar(null);
  const x=r.resumen(true);
  assert.equal(x.activoMs,41000);
  assert.deepEqual(x.pasos[0],{paso:'folio:',visitas:2,activoMs:36000,primeraRespuestaMs:12000,proporcion:36/41});
  assert.equal(x.perfectDefense,true);
});
test('rehidrata la visita sin sumar el tiempo fuera y sin duplicarla',()=>{
  let t=0;let r=crearRitmo(undefined,()=>t);r.mostrar('folio:');
  t=3500;const saved=r.guardar();t=80000;r=crearRitmo(saved,()=>t);
  r.mostrar('folio:');t=81000;r.mostrar('folio:');t=82000;
  assert.equal(r.resumen(false).activoMs,5500);
  assert.equal(r.resumen(false).pasos[0].visitas,1);
});
test('excluye espera fuera de la pestaña y separa falta de ritmo',()=>{
  let t=0;const r=crearRitmo(undefined,()=>t);r.mostrar('defensa:0');
  t=1000;r.visibilidad(false);t=100000;r.visibilidad(true);t=112000;
  assert.equal(r.resumen(true).activoMs,13000);
  assert.equal(r.resumen(true).perfectDefense,true);
  assert.equal(r.resumen(false).perfectDefense,false);
  r.falta();assert.equal(r.resumen(true).perfectDefense,false);
});
