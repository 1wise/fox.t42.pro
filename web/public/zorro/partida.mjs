// Timestamp: 2026-12-19 | Version: 0.7.2 | Author & Credits: https://www.alawise.es/1-s
import {paso} from './pasarela.mjs';
import {crearRitmo} from './ritmo-fase1.mjs';
import {voces,laminas,gremio} from './barcos.mjs';
import {aventura,codigo,recuperar,nuevaSemilla} from './aventura.mjs';
import {mesa} from './tablero.mjs';
import {locales,proveedores,preparar,consultar} from './companeros.mjs';

const ver=id=>document.getElementById(id);
const nod=(tipo,txt='',clase='')=>{
  const el=document.createElement(tipo);
  el.textContent=txt;
  if(clase)el.className=clase;
  return el;
};
const pos=['0% 0%','100% 0%','0% 50%','100% 50%','0% 100%','100% 100%'];
const pies=['La escalera del 4.3','El sendero del olmo','La mesa de los testigos','El gabinete del fotógrafo','El registro de Mateo','La calle del horno'];
const tintas=['#388044','#b18400','#3367a0','#b4403a'];
const llave='fox.aventura.070';
const a=ver('acciones'),t=ver('texto'),cap=ver('capitulo');
let semilla,clave='',vista='pregunta',extras=[],pendiente='',siguiente,recientes=[];
let datos,titulo,vozAct,abortador,borrador,laureado=false,prueba=0,filtro='';
let tablero=location.pathname.endsWith('caza.html');
const taller=location.origin==='https://fox.t42.pro';
let ritmo=crearRitmo();
const idLibro=()=>codigo(semilla,clave);
function restaurar(ant){
  if(!ant)return false;
  const reg=aventura(ant.semilla,ant.clave);
  semilla=ant.semilla;
  clave=ant.clave;
  ritmo=crearRitmo(ant.ritmo);
  ritmo.visibilidad(!document.hidden);
  prueba=Number.isInteger(ant.prueba)&&ant.prueba>=0&&ant.prueba<3?ant.prueba:0;
  laureado=reg.fin&&ant.laureado===true;
  vista=reg.fin?(laureado?'fin':['respuesta','prueba'].includes(ant.vista)?ant.vista:'fin')
    :clave&&ant.vista==='respuesta'?'respuesta':'pregunta';
  extras=Array.isArray(ant.extras)?ant.extras.slice(0,clave.length).map(x=>typeof x==='string'?x:''):[];
  recientes=Array.isArray(ant.recientes)?ant.recientes.filter(x=>Number.isInteger(x)&&x>=0&&x<=0xffffffff).slice(-6):[];
  if(recientes.at(-1)!==semilla)recientes.push(semilla);
  return true;
}
function guardar(){
  try{
    localStorage.setItem(llave,JSON.stringify({semilla,clave,vista,extras,laureado,prueba,recientes:recientes.slice(-6),ritmo:ritmo.guardar()}));
  }catch{
    ver('estado').textContent='Guarda la clave '+idLibro()+'. Este navegador no puede guardar la partida.';
  }
}
try{restaurar(JSON.parse(localStorage.getItem(llave)));}catch{}
if(semilla===undefined){semilla=nuevaSemilla();recientes=[semilla];}
ritmo.visibilidad(!document.hidden);
const pausa=nod('button','Ausencia');
pausa.type='button';
const estadoPausa=nod('span');
estadoPausa.setAttribute('role','status');
ver('volver').after(pausa,estadoPausa);
function pintarPausa(){
  pausa.textContent=ritmo.ausente?'Reanudar':'Ausencia';
  pausa.setAttribute('aria-pressed',String(ritmo.ausente));
  estadoPausa.textContent=ritmo.ausente?'En pausa. Pulsa Reanudar para seguir.':'';
}
pausa.onclick=()=>{ritmo.ausencia(!ritmo.ausente);pintarPausa();guardar();};
document.addEventListener('visibilitychange',()=>{ritmo.visibilidad(!document.hidden);if(document.hidden)guardar();});
window.addEventListener('pagehide',()=>{ritmo.visibilidad(false);guardar();});
window.addEventListener('pageshow',()=>ritmo.visibilidad(!document.hidden));

function pintar(el,n){
  const i=(datos.hojas[n]?.pag||datos.pag).lam;
  el.style.backgroundPosition=pos[i];
  el.setAttribute('role','img');
  el.setAttribute('aria-label',laminas[i]);
}
function citar(el,nombre,txt){
  const cita=nod('blockquote');
  cita.append(nod('b',nombre+' '),document.createTextNode('«'+txt+'»'));
  el.append(cita);
}
function boton(txt,fun,num,dest){
  const btn=nod('button',txt,num?'':'verde');
  if(num)btn.prepend(nod('small',String(num)));
  if(dest&&tablero)btn.append(nod('b',dest));
  btn.onclick=fun;
  a.append(btn);
}
function diario(el,h){
  const marca=nod('p',voces[h.i][0]+' · '+voces[h.i][1],'voz');
  marca.style.borderLeft='4px solid '+tintas[h.i];
  marca.style.paddingLeft='10px';
  el.append(marca);
  citar(el,'Del diario de Miniyo.v2',h.pag.mini);
  if(extras[h.n])el.append(nod('p',extras[h.n]));
}
function dedicatoria(el){
  citar(el,'Mariane',datos.carta);
  el.append(nod('p',voces[datos.pie][0]+' · '+voces[datos.pie][1]));
}
function seleccionar(p){
  parar();
  filtro=p;
  dibujar(datos,vista,filtro);
  opciones();
  a.querySelector('button')?.focus({preventScroll:true});
  if(matchMedia('(max-width:780px)').matches)ver('hoja').scrollIntoView({block:'start'});
}
const dibujar=mesa(nod,seleccionar);
ver('pista').onclick=()=>seleccionar('');
function opciones(){
  const pag=datos.pag;
  a.replaceChildren();
  ver('pista').hidden=!filtro;
  pag.orden.forEach((i,k)=>{
    const dest=pag.destinos[k];
    if(!filtro||dest===filtro)boton(pag.opciones[i][0],()=>elegir(k),k+1,dest);
  });
}
function mostrar(inicio=false){
  parar();
  filtro='';
  pendiente='';
  datos=aventura(semilla,clave);
  ritmo.mostrar(vista==='pregunta'?'folio:'+clave:vista==='prueba'?'defensa:'+prueba:null);
  pintarPausa();
  titulo=datos.titulo;
  document.title=titulo+' · '+(tablero?'Tablero':'Libro')+' · Fox Malapinta';
  const corte=titulo.indexOf(' ');
  ver('titulo').replaceChildren(document.createTextNode(titulo.slice(0,corte+1)),nod('em',titulo.slice(corte+1)));
  const n=clave.length-(vista==='pregunta'?0:1);
  const pag=datos.hojas[n]?.pag||datos.pag;
  ver('modo').textContent=tablero?'Ver libro':'Ver tablero';
  ver('modo').href=tablero?'libro.html':'caza.html';
  ver('estado').textContent='';
  ver('volver').hidden=!clave||laureado||vista==='prueba';
  ver('pista').hidden=true;
  const premio=vista==='fin'&&laureado;
  ver('abierto').classList.toggle('premio',premio);
  ver('mesa').hidden=!tablero||premio;
  ver('lamina').hidden=tablero&&!premio;
  if(tablero&&!premio)dibujar(datos,vista,filtro);
  pintar(ver('dibujo'),n);
  ver('pie').textContent=pies[pag.lam];
  if(premio){
    ver('dibujo').style.backgroundPosition='center';
    ver('dibujo').setAttribute('aria-label',gremio);
    ver('pie').textContent='Fox Malapinta';
  }
  ver('nota').textContent=premio?'IT Breach Intelligence Guild':pag.nota;
  const avan=ver('avance');
  avan.replaceChildren(nod('span',vista==='fin'?'Expediente '+idLibro():'Folio '+(n+1)+' de 8'));
  for(let i=0;i<8;i++)avan.append(nod('i','',i<=n?'hecho':''));
  cap.textContent=pag.titulo;
  t.replaceChildren();a.replaceChildren();
  if(vista==='prueba'){
    examinar();
    return;
  }
  if(vista==='pregunta'){
    t.append(nod('p',pag.relato));
    citar(t,'Mariane',pag.gemma);
    opciones();
  }else if(vista==='respuesta'){
    const h=datos.hojas[n];
    cap.textContent=h.pregunta;
    t.append(nod('p',h.resultado));
    diario(t,h);
    boton(datos.fin?'Cerrar el expediente':'Pasar la página',()=>{
      if(ritmo.ausente)return;
      vista=datos.fin?'fin':'pregunta';mostrar();
    });
  }else{
    cap.textContent=laureado?'Plaza honorífica':'La última palabra';
    dedicatoria(t);
    if(laureado)t.append(nod('p',datos.veredicto));
    else t.append(nod('p','El libro ya es tuyo. Para obtener la plaza honorífica de Fox Malapinta, defiende tres conclusiones con las pruebas del expediente.'));
    if(!laureado)boton('Defender el caso',()=>{if(ritmo.ausente)return;prueba=0;vista='prueba';mostrar();});
    const balance=ritmo.resumen(laureado);
    if(balance.pasos.length)t.append(nod('p',`Tiempo activo: ${Math.round(balance.activoMs/1000)} s. ${balance.perfectDefense?'Perfect Round: defensa sin faltas.':laureado?'Defensa completada.':'Defensa pendiente.'}`));
    boton('Leer y guardar mi libro',abrirLibro);
    a.append(paso({clave:idLibro()}));
    boton('Nueva aventura',estreno);
  }
  if(!inicio){
    guardar();
    cap.focus({preventScroll:true});
    window.scrollTo(0,0);
  }
}
// Moving between views never rerolls a clue or forks a pending choice.
ver('modo').onclick=ev=>{
  if(ev.ctrlKey||ev.shiftKey||ev.metaKey||ev.altKey)return;
  ev.preventDefault();
  history.replaceState(null,'',ver('modo').href);
  tablero=!tablero;
  mostrar();
};
function examinar(){
  const [pregunta,opciones,correcta,pista]=datos.examen[prueba];
  cap.textContent=pregunta;
  ver('avance').textContent='Fox Malapinta · Dictamen '+(prueba+1)+' de 3';
  t.replaceChildren(nod('p','El expediente sigue abierto en «Mi libro».'));
  a.replaceChildren();
  opciones.forEach((txt,i)=>boton(txt,()=>{
    if(ritmo.ausente)return;
    ritmo.decision();
    parar();
    if(i!==correcta){
      ritmo.falta();
      guardar();
      t.replaceChildren();
      citar(t,'Puck',pista);
      return;
    }
    if(++prueba===datos.examen.length){laureado=true;vista='fin';}
    mostrar();
  },i+1));
  guardar();
  cap.focus({preventScroll:true});
  window.scrollTo(0,0);
}
function elegir(k){
  if(ritmo.ausente||vista!=='pregunta'||document.querySelector('dialog[open]'))return;
  if(filtro&&datos.pag.destinos[k]!==filtro)return;
  ritmo.decision();
  const duda=datos.pag.opciones[datos.pag.orden[k]][2];
  parar();
  pendiente=String(k+1);
  if(!duda)return confirmar();
  ver('duda').textContent=duda;
  ver('puck').showModal();
  if(lectura)hablar('Puck dice. '+duda+' Revisar la pregunta o mantener la elección.');
}
function confirmar(){
  if(ritmo.ausente||!pendiente)return;
  ritmo.decision();
  clave+=pendiente;
  pendiente='';
  vista='respuesta';
  mostrar();
}
ver('revisar').onclick=()=>ver('puck').close();
ver('puck').onclose=()=>{pendiente='';parar();};
ver('seguir').onclick=()=>{confirmar();ver('puck').close();};
ver('volver').onclick=()=>{
  if(ritmo.ausente||!clave||laureado||vista==='prueba')return;
  if(extras[clave.length-1]&&!confirm('Se descartará la aportación de este folio. ¿Deshacer la decisión?'))return;
  if(vista==='pregunta')ritmo.decision();
  clave=clave.slice(0,-1);extras.length=clave.length;vista='pregunta';mostrar();
};
document.addEventListener('keydown',ev=>{
  if(ev.repeat||ev.altKey||ev.ctrlKey||ev.metaKey||ev.shiftKey||!['1','2','3','4'].includes(ev.key))return;
  if(ev.target.matches('input,select,textarea,[contenteditable]'))return;
  if(vista==='prueba'&&!document.querySelector('dialog[open]'))a.children[Number(ev.key)-1]?.click();
  else elegir(Number(ev.key)-1);
});
for(const btn of document.querySelectorAll('[data-fin]')) btn.onclick=()=>btn.closest('dialog').close();

function abrirLibro(){
  parar();
  const libro=ver('historia');
  libro.replaceChildren(nod('h2',titulo));
  if(!clave)libro.append(nod('p','Elige la primera pregunta para escribir junto a Mariane. Aquí aparecerán vuestras páginas.'));
  else libro.append(nod('p','Con Mariane, Miniyo.v2 y Puck · '+idLibro()));
  for(const h of datos.hojas){
    const bloque=nod('div','','hist');
    bloque.append(nod('h3',h.pag.titulo));
    const img=nod('div','','estampa');
    pintar(img,h.n);
    bloque.append(img);
    bloque.append(nod('p',h.pag.relato));
    citar(bloque,'Mariane',h.pag.gemma);
    bloque.append(nod('p','—'+h.pregunta));
    const duda=h.pag.opciones[h.i][2];
    if(duda)citar(bloque,'Puck',duda);
    bloque.append(nod('p',h.resultado));
    diario(bloque,h);
    if(h.dest)bloque.append(nod('p','Mariane · '+h.origen+' a '+h.dest+(h.tab.paso?'   /   Guardia · '+h.tab.paso.orig+' a '+h.tab.paso.fin:''),'paso'));
    libro.append(bloque);
  }
  if(datos.fin){
    libro.append(nod('h3','Carta de Mariane'));
    dedicatoria(libro);
    if(laureado){
      const placa=nod('div','','acta');
      const img=nod('img');
      img.src='assets/fox-malapinta.webp';
      img.alt=gremio;
      placa.append(img,nod('h3','Plaza honorífica'),nod('p',gremio),nod('p',titulo+' · '+idLibro()),nod('p',datos.veredicto));
      libro.append(placa);
    }
    const lamina=nod('details'), recuerdo=nod('img');
    recuerdo.src='assets/gemma.webp';
    recuerdo.alt='Cuatro escenas de la versión que Miniyo.v2 dibujó en su cuaderno.';
    lamina.append(nod('summary','El caso según Miniyo.v2 · Apunte a color'),recuerdo);
    libro.append(lamina);
  }
  ver('aviso').textContent='';
  ver('descargar').hidden=!clave;
  if(ver('descargar-json'))ver('descargar-json').hidden=!clave;

  // Advise players to download their book before continuing to Labyrinth (they will be prompted to upload it).
  if (ver('aviso') && !ver('aviso-libro')) {
    const aviso_lib = nod('p', 'Descarga tu libro (.html ilustrado o .json para el Laberinto) antes de continuar. En labyrinth.t42.pro se te pedirá que lo subas para reconstruir el guion.', 'aviso-libro');
    aviso_lib.id = 'aviso-libro';
    aviso_lib.style.cssText = 'font-size:0.9em;color:#174b3b;margin-top:0.5em;';
    ver('descargar')?.insertAdjacentElement('afterend', aviso_lib);
  }
  ver('leer').showModal();
  ver('leer').scrollTop=0;
}
ver('cuento').onclick=abrirLibro;

// Serialize constructed text nodes, never HTML supplied by a model.
// A downloaded book contains the illustrations and no executable code.
ver('descargar').onclick=async()=>{
  const copia=ver('historia').cloneNode(true), cod=idLibro();
  ver('descargar').disabled=true;
  try{
    const incrustar=async ruta=>{
    const img=await fetch(ruta);
    if(!img.ok)throw Error();
    const blob=await img.blob();
    return new Promise((ok,err)=>{
      const lec=new FileReader();
      lec.onload=()=>ok(lec.result);
      lec.onerror=err;
      lec.readAsDataURL(new Blob([blob],{type:'image/webp'}));
    });
    };
    const uri=await incrustar('assets/estampas.webp');
    for(const imagen of copia.querySelectorAll('img'))imagen.src=await incrustar(imagen.src);
    const html=copia.innerHTML;
    const css='body{max-width:36em;margin:auto;padding:2em 1em;background:#fff8e6;color:#332b20;font:1.24rem/1.5 Georgia,serif;overflow-wrap:anywhere}h2,h3{color:#174b3b}blockquote{margin:1em;border-left:3px solid #a54;padding-left:1em;font-style:italic}.hist{border-top:1px solid #a86;break-inside:avoid}.estampa{width:68%;margin:auto;aspect-ratio:2;background:url('+uri+');background-size:200% 300%;print-color-adjust:exact;-webkit-print-color-adjust:exact}.acta{text-align:center;break-inside:avoid;border:3px double #917245;padding:1em;margin:2em 0}img{width:100%}.acta img{width:40%}';
    const doc='<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>'+titulo+'</title><style>'+css+'</style><body>'+html+'</body></html>';
    const link=nod('a');
    link.href=URL.createObjectURL(new Blob([doc],{type:'text/html;charset=utf-8'}));
    link.download='Fox-Malapinta-'+cod+'.html';
    document.body.append(link);
    link.click();link.remove();
    setTimeout(()=>URL.revokeObjectURL(link.href),30000);
  }catch{ver('aviso').textContent='No se ha podido guardar la ilustración. Vuelve a intentarlo cuando haya conexión.';}
  finally{ver('descargar').disabled=false;}
};

/*
 * Timestamp: 2026-12-19
 * Version: 0.7.2
 * Canonical PII-free JSON book exporter for manual upload into labyrinth.t42.pro
 * Author and Credits: https://www.alawise.es/1-s
 */
const v_prot = 't42-book/1';
const bk_fmt = 't42-fox-book-v1';

// Attach a sibling JSON download button beside the HTML download button without touching templates.
const btn_jsn = nod('button', 'Descargar para el Laberinto (.json)');
btn_jsn.title = 'Descarga este archivo: labyrinth.t42.pro te lo pedirá para continuar la historia';
btn_jsn.id = 'descargar-json';
btn_jsn.type = 'button';
btn_jsn.hidden = !clave;
if(ver('descargar')) ver('descargar').insertAdjacentElement('afterend', btn_jsn);

// Build a clean, secret-free book bundle from the rendered story DOM so every
// accepted AI workshop note and guild verdict carries over with zero PII.
btn_jsn.onclick = () => {
  const clv_lec = idLibro();
  const chr_ts = new Date().toISOString();
  const opc_lib = String(clave || '').split('').filter((d) => /[1-4]/.test(d));
  const blq_hst = Array.from(ver('historia').querySelectorAll('.hist'));

  const cap_lib = blq_hst.map((nod_hst, idx_cap) => {
    const tit_cap = nod_hst.querySelector('h2,h3')?.textContent?.trim() || `Folio ${idx_cap + 1}`;
    const txt_val = nod_hst.innerText.replace(/\n{3,}/g, '\n\n').trim();
    return {
      index: idx_cap + 1,
      title: tit_cap,
      content: txt_val,
      text: txt_val,
    };
  });

  // Extract guild defense / verdict text if the finale has been reached.
  const def_grm = String((datos && datos.veredicto) || '').trim();
  const txt_val = ver('historia').innerText.replace(/\n{3,}/g, '\n\n').trim();

  // Matches Labyrinth 2.9 extractFoxBookBundle() (t42-fox-handoff-v2) with zero PII or API keys.
  const lib_dat = {
    schemaVersion: 't42-fox-handoff-v2',
    sourceServer: 'fox.t42.pro',
    receivedAt: chr_ts,
    clave: clv_lec,
    bookKey: clv_lec,
    bookTitle: titulo || 'La caza del zorro',
    bookEdition: 'fox-0.7.2',
    bookFullText: txt_val,
    bookChapters: cap_lib,
    bookChoices: opc_lib,
    extraData: {
      bk_fmt,
      v_prot,
      src_app: 'fox',
      chr_ts,
      cns_men: true,
      def_grm,
    },
  };

  const arc_lib = new Blob([JSON.stringify(lib_dat, null, 2)], {
    type: 'application/json;charset=utf-8',
  });
  const lnk_tmp = nod('a');
  lnk_tmp.href = URL.createObjectURL(arc_lib);
  lnk_tmp.download = `Fox-Malapinta-${clv_lec}.json`;
  document.body.append(lnk_tmp);
  lnk_tmp.click();
  lnk_tmp.remove();
  setTimeout(() => URL.revokeObjectURL(lnk_tmp.href), 30000);
};

function estreno(){
  cambiar({semilla:nuevaSemilla(recientes),clave:''});
}
function cambiar(nueva){
  siguiente=nueva;
  if(nueva.semilla===semilla&&nueva.clave===clave){ver('familia').close();return;}
  if(clave)ver('cambio').showModal();
  else sustituir();
}
function sustituir(){
  ver('cambio').close();
  ver('familia').close();
  if(siguiente.semilla!==semilla)recientes=[...recientes,siguiente.semilla].slice(-6);
  restaurar({...siguiente,recientes,vista:siguiente.clave.length===8?'fin':siguiente.clave?'respuesta':'pregunta'});
  mostrar();
}
ver('cambiar').onclick=sustituir;
ver('nuevo').onclick=ver('estreno').onclick=estreno;
ver('cargar').onsubmit=ev=>{
  ev.preventDefault();
  cambiar(recuperar(ver('clave').value));
};
// A second tab may have completed the same chapter or started another case.
// Drop pending drafts and obsolete dialogs rather than writing over that turn.
function sincronizar(){
  try{
    const ant=JSON.parse(localStorage.getItem(llave));
    if(!ant||!restaurar(ant))return;
    document.querySelectorAll('dialog[open]').forEach(d=>d.close());
    mostrar(true);
  }catch{}
}
window.addEventListener('storage',ev=>{if(ev.key===llave)sincronizar();});
window.addEventListener('pageshow',ev=>{if(ev.persisted)sincronizar();});
ver('adulto').onclick=()=>{
  parar();
  ver('codigo').textContent=idLibro();
  ver('clave').value='';
  ver('taller').hidden=!taller||!clave;
  ver('miradas').hidden=!datos.fin;
  ver('miradas').open=false;
  ver('detalle').replaceChildren();
  if(datos.fin){
    datos.cuenta.forEach((cant,i)=>{
      const marca=nod('p',voces[i][0]+' · '+voces[i][1]+' · '+cant);
      marca.style.borderLeft='4px solid '+tintas[i];
      marca.style.paddingLeft='10px';
      ver('detalle').append(marca);
    });
    ver('detalle').append(nod('p','En esta partida destacó «'+voces[datos.pie][1]+'». En caso de empate cuenta la última de las miradas empatadas. Las cifras describen solo esta historia.'));
  }
  const enlace=clave && paso({clave:idLibro()});
  ver('continuar').replaceChildren(...(enlace?[enlace]:[]));
  ver('continuar').hidden=!enlace;
  ver('familia').showModal();
};

// The browser reads authored passages on request. There is no microphone.
const sint=window.speechSynthesis;
let lectura=false;
const etiqueta=ver('oir').querySelector('span');
function parar(){
  if(vozAct){vozAct=null;sint.cancel();}
  etiqueta.textContent='Escuchar';
}
function hablar(txt){
  parar();
  const v=new SpeechSynthesisUtterance(txt.replaceAll('Miniyo.v2','Mini yo, versión dos'));
  v.lang='es-ES';
  v.rate=.9;
  vozAct=v;
  const fin=()=>{if(vozAct===v){vozAct=null;etiqueta.textContent='Escuchar';}};
  v.onend=fin;
  v.onerror=()=>{
    if(vozAct===v) ver('estado').textContent='Este dispositivo no ha podido leer la página en voz alta.';
    fin();
  };
  etiqueta.textContent='Detener';
  sint.speak(v);
}
if(sint && 'SpeechSynthesisUtterance' in window){
  ver('oir').hidden=false;
  ver('oir').onclick=()=>{
    lectura=!vozAct;
    if(!lectura)return parar();
    const opciones=[...a.children].map(el=>el.textContent.replace(/^(\d)/,'$1. '));
    hablar([ver('capitulo').textContent,t.innerText,...opciones].join('. '));
  };
  window.addEventListener('pagehide',parar);
}

// Only the protected Fox origin has the Jeeves proxy. The private preview
// never accepts a token or attempts to connect to an external service.
if(taller){
  const mod=ver('modelo'), voz=ver('voz'), resp=ver('respuesta');
  for(const m of locales)mod.add(new Option('Local · '+m,m));
  for(const m of proveedores)mod.add(new Option('Insertcoin · '+m,m));
  mod.onchange=()=>{
    ver('token').value='';
    ver('api').hidden=locales.includes(mod.value);
  };
  voz.onchange=()=>{
    mod.value={'Mariane':locales[2],'Miniyo.v2':locales[1],'Puck':locales[0]}[voz.value];
    mod.onchange();
  };
  voz.onchange();
  ver('consultas').onsubmit=async ev=>{
    ev.preventDefault();
    const h=datos.hojas.at(-1), quien=voz.value, ctrl=new AbortController();
    if(!h || abortador)return;
    abortador=ctrl;
    ver('proponer').disabled=true;
    ver('incluir').hidden=true;
    resp.textContent='Consultando…';
    try{
      const req=preparar({companero:quien,modelo:mod.value,exacto:ver('exacto').value,
        clave:ver('token').value,escena:h.pag.relato,pregunta:h.pregunta,frase:h.resultado,infantil:true});
      ver('token').value='';
      const frase=await consultar(req,ctrl.signal);
      if(ctrl.signal.aborted)return;
      borrador={n:h.n,txt:quien+' · '+frase};
      resp.textContent=borrador.txt;
      ver('incluir').hidden=false;
    }catch(err){
      if(!ctrl.signal.aborted)resp.textContent='Sin propuesta. Comprueba el modelo y el acceso a Ask Jeeves.';
    }finally{
      if(abortador===ctrl){abortador=null;ver('proponer').disabled=false;ver('token').value='';}
    }
  };
  ver('incluir').onclick=()=>{
    if(!borrador)return;
    const {n,txt}=borrador;
    extras[n]=[extras[n],txt].filter(Boolean).join(' ');
    borrarTaller();
    resp.textContent='Añadido a «Mi libro».';
    if(vista!=='prueba')mostrar();else guardar();
  };
  function borrarTaller(){
    abortador?.abort();
    abortador=null;borrador=null;
    ver('token').value='';
    ver('proponer').disabled=false;
    ver('incluir').hidden=true;
    resp.textContent='';
  }
  ver('familia').onclose=()=>{borrarTaller();ver('taller').open=false;};
}
mostrar(true);
guardar();

