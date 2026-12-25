// Timestamp: 2026-12-21 | Version: 0.7.4 | Author & Credits: https://www.alawise.es/1-s
import test from 'node:test';
import assert from 'node:assert/strict';
import {crearRitmo} from '../web/public/zorro/ritmo-fase1.mjs';
import {aventura} from '../web/public/zorro/aventura.mjs';
import {anotar,registrar,rastroInicial,paginas,resultado,exportar,importar} from '../web/public/zorro/continuidad.mjs';
import {leerArchivo,recibirEnSubroot} from '../web/public/zorro/continuidad.mjs';
import {edicion,encargo,generar,validarTexto} from '../web/public/zorro/narrador.mjs';
const s=0x8C417A52,c='11111111',d=aventura(s,c);
function partida(){
  const r=rastroInicial();
  registrar(r,'312',['private-note']);anotar(r,'312');registrar(r,c,[]);r.cambios++;
  let t=0;
  const reloj=crearRitmo(undefined,()=>t);
  for(let n=0;n<11;n++){
    reloj.mostrar(n<8?'folio:'+c.slice(0,n):'defensa:'+(n-8));t+=12000;reloj.decision();
  }
  reloj.mostrar(null);
  const f=resultado(s,c,r,reloj.resumen(true),true,0,'fin');
  return {r,f};
}
test('12 + 24 active seconds, a long overlapping absence, and two visits',()=>{
  let t=0;const b=crearRitmo(undefined,()=>t);
  b.mostrar('folio:'); t+=12000;b.decision();b.mostrar(null);
  t+=1000;b.mostrar('folio:');t+=8000;b.ausencia(true);t+=100000;b.visibilidad(false);
  t+=50000;b.ausencia(false);t+=50000;b.visibilidad(true);b.espera(true);t+=37000;b.espera(false);
  t+=16000;b.decision();b.mostrar(null);
  const x=b.resumen(true);
  assert.equal(x.activoMs,36000);assert.equal(x.revisiones['folio:'],24000);
  assert.equal(x.firstActionLatencyMs,12000);assert.equal(x.decisionRhythm,18000);
  assert.equal(x.pasos[0].visitas,2);assert.equal(x.idlePausesCount,1);assert.equal(x.maxPauseMs,200000);
  assert.equal(x.perfectDefense,true);assert.equal(x.rapidDefense,null);
  b.objetivo(180000);b.mostrar('defensa:1');t+=185000;
  assert.equal(b.resumen(true).rapidDefense,false);assert.equal(b.resumen(true).perfectDefense,true);
  b.falta();assert.equal(b.resumen(true).perfectDefense,false);
});
test('an alternative and an unanswered folio are preserved without leaking notes or wall-clock events',()=>{
  const {r,f}=partida(),p=paginas(s,c,r);
  assert.deepEqual([...p.otras.keys()],['3','31','312']);assert.equal(p.leidas.length,1);
  assert.equal(new Set(p.fuentes.map(o=>o.originId)).size,p.fuentes.length);
  const raw=JSON.stringify(exportar(s,c,f));
  assert.doesNotMatch(raw,/private-note|pausaMs|G41|D41/);
  const restored=importar(JSON.parse(raw));
  assert.equal(restored.laureado,true);assert.deepEqual(restored.rastro.rutas,r.rutas);
  assert.equal(crearRitmo(restored.ritmo).resumen(true).activoMs,132000);
});
test('partial review resumes without a spurious extra visit',()=>{
  const r=rastroInicial();registrar(r,'13',[]);anotar(r,'13');
  let t=0;const b=crearRitmo(undefined,()=>t);b.mostrar('folio:');t=300;b.decision();
  b.mostrar('folio:1');t=900;b.decision();b.mostrar('folio:');t=2000;
  const f=resultado(s,'13',r,b.resumen(false),false,0,'pregunta');
  const doc=exportar(s,'13',f,null,{revision:0,enBosque:false,actual:b.guardar().actual});
  const a=importar(doc);assert.equal(a.revision,0);t=600000;
  const b2=crearRitmo(a.ritmo,()=>t);b2.mostrar('folio:');t+=900;b2.decision();
  const x=b2.resumen(false);assert.equal(x.pasos[0].visitas,2);assert.equal(x.revisiones['folio:'],2000);
  assert.equal(x.visitasConDecision,3);
});
test('legacy F7 files carry no claimed telemetry and mismatching files fail closed',()=>{
  const {f}=partida(),doc=exportar(s,c,f);
  const old={...doc,bookEdition:'fox-0.7.2',extraData:{}};
  const a=importar(old);
  assert.equal(a.ritmo.parcial,true);assert.equal(a.laureado,false);
  assert.equal(resultado(s,c,a.rastro,crearRitmo(a.ritmo).resumen(false),false,0,'fin').activoMs,null);
  for(const fn of [x=>x.clave+='1',x=>x.extraData.phase1Outcome.evidencias.pop(),x=>x.extraData.phase1Outcome.activoMs+=1000,
    x=>x.extraData.phase1Outcome.pasos[0].paso='folio:344',x=>x.extraData.phase1Outcome.defenseFaults++]){
    const bad=structuredClone(doc);fn(bad);assert.throws(()=>importar(bad));
  }
});
test('Puck receives the seven moves and eight decisions only after successful defense',async()=>{
  const {r,f}=partida();
  for(let i=0;i<=8;i++)r.pluma[c.slice(0,i)]=edicion(s,c.slice(0,i));
  const doc=exportar(s,c,f,r.pluma);
  const p=recibirEnSubroot(doc);
  assert.equal(p.destino,'/subroot');assert.equal(p.receptor,'Puck');
  assert.equal(p.fox.juego,'Fox and Hounds');assert.equal(p.fox.casillas,64);
  assert.equal(p.fox.recorrido.length,7);assert.equal(p.decisiones.length,8);
  assert.equal(p.evidencias.length,3);assert.deepEqual(p.ecos,[]);
  assert.deepEqual(p.fox.guardia,d.tab.guardia);assert.equal(p.fox.pos,d.tab.pos);
  assert.equal(p.desenlace,d.veredicto);
  assert.equal(p.defensa.perfectDefense,true);
  assert.equal(doc.extraData.phase2,undefined);
  assert.ok(doc.bookFullText.includes(r.pluma[''].texto));
  assert.ok(doc.bookFullText.includes(r.pluma[c].texto));
  const rec=await leerArchivo(new File([JSON.stringify(doc)],'Fox.json'));
  assert.deepEqual(rec.rastro.pluma,r.pluma);
  const mala=structuredClone(doc);mala.extraData.puck.evidencias.push({originId:'Falso'});
  assert.throws(()=>recibirEnSubroot(mala));
  const falta=resultado(s,c,r,crearRitmo().resumen(false),false,1,'prueba');
  const borrador=exportar(s,c,falta);
  assert.equal(borrador.extraData.puck,undefined);assert.throws(()=>recibirEnSubroot(borrador));
});
test('GPT receives a fictional opening before any move, no future turns or visitor data',async()=>{
  const original=aventura(s);
  const req=encargo(s,'');
  assert.ok(req.pregunta.includes(original.pag.relato));
  assert.ok(!req.pregunta.includes(d.hojas[0].resultado));
  assert.doesNotMatch(JSON.stringify(req),/aliasFox|fechaFox|activoMs|token|password|F7-/);
  const signal=new AbortController().signal;
  const msg='Me quité el sombrero ante la primera página y esperé a que ella hiciera lo mismo.';
  const txt=await generar(s,'',signal,async(url,args)=>{
    assert.equal(url,'/api/fox/consultar');assert.equal(args.signal,signal);
    assert.equal(JSON.parse(args.body).modelo,'gpt-oss-20b');
    return Response.json({respuesta:msg,modelo:'gpt-oss-20b'});
  });
  assert.equal(txt.texto,msg);
  assert.deepEqual(original,aventura(s));
  assert.ok(encargo(s,'1').pregunta.includes(d.hojas[0].resultado));
  assert.ok(!encargo(s,'1').pregunta.includes(d.hojas[1].resultado));
  await assert.rejects(generar(s,'',signal,async()=>new Response('{}',{status:503})));
  await assert.rejects(generar(s,'',signal,async()=>Response.json({respuesta:msg,modelo:'other'})));
  assert.throws(()=>validarTexto('<script>invalido</script>'));
  assert.equal(validarTexto('<think>private</think>'+msg),msg);
});
test('all F7 chapters have stable offline prose independent of moves and proof authority',()=>{
  for(let n=0;n<96;n++){
    const path=Array.from({length:8},(_,k)=>1+((n*(k+3)+k)%4)).join(''),r=rastroInicial();
    registrar(r,path,[]);
    const d=aventura(n,path);
    for(let k=0;k<=8;k++){
      const p=path.slice(0,k), v=edicion(n,p);
      assert.equal(validarTexto(v.texto),v.texto);
      assert.equal(edicion(n,p).texto,v.texto);
      r.pluma[p]=v;
    }
    const f=resultado(n,path,r,crearRitmo().resumen(true),true,0,'fin');
    const p=recibirEnSubroot(exportar(n,path,f,r.pluma));
    assert.deepEqual(p.fox.guardia,d.tab.guardia);assert.equal(p.fox.pos,d.tab.pos);
    assert.equal(p.evidencias.length,3);
    assert.ok(p.dictamenes.every(o=>p.evidencias.some(f=>o.originId===f.originId)));
  }
});
