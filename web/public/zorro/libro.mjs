// Timestamp: 2026-12-18 | Version: 0.7.1 | Author & Credits: https://www.alawise.es/1-s
import {paso} from './pasarela.mjs';
import {nota} from './rutas.mjs';
import {preparar, consultar, proveedores} from './companeros.mjs';
import {libro, leer} from './pluma.mjs';
const $ = id => document.getElementById(id);
const key = 't42:domingo:1';
const imgs = [1,5,0,1,4,5,0,1,2,5,5,3,4,0,3,2,4,0,0,5,4,2,0,1,4,2,5,4,3,0,2,1];
const tintas = ['#a7dca4','#f0d780','#a7d3f6','#ffa698'];
function nuevo(clave='') {
  return {clave, alias:'', id: crypto.randomUUID(), aportes:[]};
}
function cargar() {
  try {
    const libro = JSON.parse(sessionStorage.getItem(key));
    if (libro && typeof libro.clave==='string' && !/[^1234]/.test(libro.clave) &&
        typeof libro.alias==='string' && /^[a-f0-9-]{36}$/.test(libro.id)) {
      libro.aportes = Array.isArray(libro.aportes) ? libro.aportes.filter(a =>
        Number.isInteger(a.hoja) && a.hoja>0 && a.hoja<=libro.clave.length &&
        ['Puck','Miniyo.v2'].includes(a.autor) && typeof a.texto==='string' && a.texto.length<=8000) : [];
      return libro;
    }
  } catch {}
  return nuevo();
}
let copia = cargar();
let estado;
let consultaActiva = null;
let propuesta = null;
let eleccionPendiente = null;
function guardar() {
  try {sessionStorage.setItem(key,JSON.stringify(copia));}
  catch { $('aviso').textContent = 'Guarda la clave antes de salir. Esta pestaña no conserva el libro.'; }
}
function el(tipo,txt,clase='') {
  const nodo = document.createElement(tipo);
  nodo.textContent = txt;
  nodo.className = clase;
  return nodo;
}
const agrupar = () => copia.clave.match(/.{1,7}/g)?.join(' ') || '';
function escribir(k) {
  copia.clave += k;
  mostrar();
  if (matchMedia('(max-width:790px)').matches) document.querySelector('.abierto').scrollIntoView({block:'start',behavior:'instant'});
}
// A repeated perspective invites reflection, never marks a voice as wrong.
function proponer(k) {
  const elegida=estado.siguiente.orden[k-1];
  const recientes=estado.hojas.slice(-2);
  if(recientes.length===2 && recientes.every(h=>h.i===elegida)) {
    eleccionPendiente=k;
    $('comodin-texto').textContent='«Ya hemos seguido dos veces la voz '+libro.voces[elegida][1]+'. ¿Qué vería otra persona desde aquí?»';
    $('comodin').showModal();
    return;
  }
  escribir(k);
}
$('comodin-volver').onclick=()=>{eleccionPendiente=null;$('comodin').close();};
$('comodin-seguir').onclick=()=>{const k=eleccionPendiente;eleccionPendiente=null;$('comodin').close();if(k) escribir(k);};
$('comodin').addEventListener('cancel',()=>{eleccionPendiente=null;});
function mostrar() {
  estado = leer(copia.clave);
  const {hojas, siguiente:pag, n} = estado;
  const num = hojas.length, ult = hojas.at(-1);
  $('numero').textContent = 'Hoja ' + (num+1) + '   ·   ' + (num ? 'El relato continúa' : 'El primer cruce');
  $('capitulo').textContent = pag.titulo;
  $('texto').textContent = pag.escena.join(' ');
  $('total').textContent = num;
  $('premio').disabled = $('dictamen').disabled = !num;
  $('comp-consultar').disabled = !num || !!consultaActiva;
  if (propuesta && propuesta.hoja !== num) descartarPropuesta();
  const aportes = $('comp-aportes');
  aportes.replaceChildren();
  copia.aportes.filter(a=>a.hoja===num).forEach(a=>aportes.append(el('p',a.autor+' · '+a.texto,'aporte')));
  $('testigo').textContent = ult ? 'Hoja ' + num + '   ·   ' + libro.voces[ult.i][0] : 'Puck   ·   En el olmo';
  $('ultima').textContent = ult ? ult.pag.frases[ult.i] : '«Déjale el queso. Averigua qué vio desde el olmo».';
  $('eco').textContent = ult ? (ult.eco || ult.pag.preguntas[ult.i]) : 'Maître Corbeau, sur un arbre perché…';
  // A dedication is shown only on first entry, never on a later loop.
  const origen = num ? '' : location.hash.slice(1);
  const apunte = nota(n, origen);
  $('dedicatoria').textContent = apunte.desde ? ' · Desde ' + apunte.nombre : '';
  $('origen').textContent = apunte.nombre;
  $('pregunta').textContent = apunte.texto;
  $('salida').href = apunte.url;
  $('salida').textContent = 'Abrir ' + apunte.nombre + ' ↗';
  $('salida').title = 'Se abre en otra pestaña';
  $('salida').parentElement.hidden = false;
  const g = imgs[n];
  $('grabado').style.backgroundPosition = (g%2 ? '100%' : '0%') + ' ' + Math.floor(g/2)*50 + '%';
  $('opciones').replaceChildren();
  pag.orden.forEach((i,k)=>{
    const btn=el('button',pag.preguntas[i],'voz');
    btn.prepend(el('small',libro.voces[i][0]));
    btn.setAttribute('aria-keyshortcuts',String(k+1));
    btn.onclick=()=>{
      const teclado = btn.matches(':focus-visible');
      proponer(k+1);
      if (teclado && !$('comodin').open) $('opciones').firstChild.focus({preventScroll:true});
    };
    $('opciones').append(btn);
  });
  guardar();
}
function hoja(h,k) {
  const art=el('article','','pagina');
  art.append(el('h3',(k+1)+' · '+h.pag.titulo),el('p',h.pag.escena.join(' ')),
    el('blockquote',libro.voces[h.i][0]+' · '+h.pag.preguntas[h.i]),
    el('p',h.pag.frases[h.i]));
  if(h.eco) art.append(el('p',h.eco));
  copia.aportes.filter(a=>a.hoja===k+1).forEach(a=>art.append(el('p',a.autor+' · '+a.texto)));
  return art;
}
function margen(papel=false) {
  const {cuentas,ultimas,fuerte,hojas}=estado;
  const div=el('div','');
  const voz=libro.voces[fuerte];
  div.append(el('h3','Mi pie firme · '+voz[1]),el('p',voz[3]+' '+voz[4]));
  for(const [i,v] of libro.voces.entries()) {
    const art=el('article','','pagina');
    const t=el('h3',v[0]+' · '+v[1]+' · '+cuentas[i]+'/'+hojas.length);
    if (!papel) t.style.color=tintas[i];
    art.append(t,el('p',v[cuentas[i] ? 5 : 6]));
    const ult=ultimas[i];
    if(ult) art.append(el('blockquote','Hoja '+ult+' · «'+hojas[ult-1].pag.frases[i]+'»'));
    div.append(art);
  }
  div.append(el('p','Cada respuesta cuenta una vez para la voz elegida. Si empatan, decide la más reciente entre las empatadas. Estos cuatro retratos pertenecen a esta partida.'));
  return div;
}
function abrir(titulo,contenido) {
  $('tit-archivo').textContent=titulo;
  $('lectura').replaceChildren(contenido);
  $('archivo').showModal();
  $('archivo').scrollTop=0;
}
function encuadernar() {
  const div=el('div','');
  const num=estado.hojas.length;
  const ex=el('label','Ex libris · Seudónimo opcional');
  const campo = el('input','');
  campo.maxLength=40;
  campo.value=copia.alias;
  campo.placeholder='Firma del ejemplar';
  campo.oninput=()=>{copia.alias=campo.value;guardar();};
  ex.append(campo);
  const btn=el('button','Descargar el libro ilustrado','button primary');
  btn.onclick=()=>descargar(btn);
  div.append(el('p','Ejemplar '+copia.id.slice(0,8).toUpperCase()+' · '+num+(num===1?' hoja':' hojas')),ex,btn,
    el('p','El libro descargado incluye las cuatro voces y las aportaciones aceptadas. La clave recupera las elecciones, pero no las aportaciones de IA. Descarga el libro para conservarlas.'),
    el('code',agrupar()));
  const lista=el('details','');
  lista.append(el('summary','Releer las hojas'));
  lista.ontoggle=()=>{
    if(lista.open && lista.childElementCount===1) estado.hojas.forEach((h,k)=>lista.append(hoja(h,k)));
  };
  const enlace=paso({clave:copia.clave});
  if(enlace){
    enlace.className='button primary';
    div.append(enlace);
  }
  div.append(lista);
  div.append(hoja(estado.hojas.at(-1),num-1));
  abrir('El domingo robado',div);
}
// The keepsake has no active script or remote dependencies. A nickname is
// always a text node, even if it looks like markup. A code is portable.
async function descargar(btn) {
  btn.disabled=true;
  btn.textContent='Encuadernando…';
  const datos={...copia};
  const doc = document.implementation.createHTMLDocument('El domingo robado');
  doc.documentElement.lang='es';
  doc.head.innerHTML='<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>El domingo robado</title>';
  doc.head.append(el('style', `
    body{max-width:42rem;margin:0 auto;padding:6vw;background:#f5ecd6;color:#282319;font:1.21rem/1.55 Georgia,serif}
    h1{font-size:clamp(2.6rem,8vw,4.4rem);line-height:1.04;letter-spacing:-.04em;margin:.6em 0;color:#213e2f}
    h2{margin-top:2.6rem} h3{color:#743921;font-weight:normal;font-size:1.6rem;margin-bottom:.55rem}
    small,code{display:block;overflow-wrap:anywhere;font: .92rem/1.65 system-ui,sans-serif;letter-spacing:.08em}
    .pagina{border-top:1px solid #ac9457;margin-top:1.6em;break-inside:avoid}
    blockquote{border-left:2px solid #ad8234;padding-left:1rem;margin:1rem 0;font-style:italic}
    img{width:100%;height:auto;display:block;margin:1em auto} p{overflow-wrap:anywhere}
    @media print{body{font-size:12pt;padding:0;background:white}h2{break-before:page}h3{break-after:avoid}}
  `));
  const raiz=doc.body;
  const img=el('img','');
  img.alt='El zorro sobre el jardín nocturno';
  raiz.append(el('small','LA SAGA DEL LABERINTO   /   T42'),el('h1','El domingo robado'),img,
    el('p','Ex libris · '+(datos.alias.trim() || 'Anónimo del 4.3')),el('small','Ejemplar '+datos.id),
    el('blockquote','Puck · Déjale el queso. Averigua qué vio desde el olmo.'));
  estado.hojas.forEach((h,k)=>raiz.append(hoja(h,k)));
  raiz.append(el('h2','Los cuatro márgenes'),margen(true),el('h2','Para otro domingo'),
    el('p','La clave recupera las elecciones en «Recuperar de iPXE». Las aportaciones de Puck y Miniyo.v2 se conservan en este libro descargado.'),el('code',agrupar()),
    el('small','La caza del zorro · Edición 0.5.0 · https://www.alawise.es/1-s'));
  try {
    const r = await fetch('./assets/zorro.webp');
    if (!r.ok) throw Error('image unavailable');
    img.src=await new Promise((resolve,reject)=>{
      const rd=new FileReader();
      rd.onload=()=>resolve(rd.result);
      rd.onerror=reject;
      r.blob().then(blob=>rd.readAsDataURL(blob),reject);
    });
  } catch {img.remove();}
  const url=URL.createObjectURL(new Blob(['<!doctype html>\n',doc.documentElement.outerHTML],{type:'text/html;charset=utf-8'}));
  const a=el('a','');
  a.href=url;
  a.download='El-domingo-robado-'+datos.id.slice(0,8)+'.html';
  document.body.append(a);
  a.click();a.remove();
  setTimeout(()=>URL.revokeObjectURL(url),60000);
  btn.disabled=false;
  btn.textContent='Descargar de nuevo';
}
function descartarPropuesta() {
  propuesta=null;
  $('comp-texto').value='';
  $('comp-borrador').hidden=true;
}
function mostrarModelo() {
  const api=proveedores.includes($('comp-modelo').value);
  $('comp-api').hidden=!api;
  $('comp-clave').value='';
}
$('comp-modelo').onchange=mostrarModelo;
$('comp-voz').onchange=()=>{
  $('comp-modelo').value=$('comp-voz').value==='Puck' ? 'gpt-oss-20b' : 'qwen3-4b';
  mostrarModelo();
};
window.addEventListener('pagehide',()=>{$('comp-clave').value='';});
$('comp-descartar').onclick=descartarPropuesta;
$('comp-aceptar').onclick=()=>{
  if(!propuesta || propuesta.hoja!==estado.hojas.length) return;
  const texto=$('comp-texto').value.trim();
  if(!texto) { $('comp-estado').textContent='La propuesta está vacía.'; return; }
  copia.aportes.push({hoja:propuesta.hoja,autor:propuesta.autor,texto:texto.slice(0,8000)});
  descartarPropuesta();
  $('comp-estado').textContent='Aportación añadida a esta hoja. Descarga el libro para conservarla.';
  mostrar();
};
$('comp-consultar').onclick=async()=>{
  if (consultaActiva || !estado.hojas.length) return;
  const h=estado.hojas.at(-1), hojaActual=estado.hojas.length, autor=$('comp-voz').value;
  const seleccion=copia.clave, ejemplar=copia.id;
  let solicitud;
  try {
    solicitud=preparar({companero:autor, modelo:$('comp-modelo').value,
      exacto:$('comp-exacto').value, clave:$('comp-clave').value,
      escena:h.pag.escena.join(' '),pregunta:h.pag.preguntas[h.i],frase:h.pag.frases[h.i],
      previo:copia.aportes.filter(a=>a.hoja===hojaActual).map(a=>a.autor+': '+a.texto).join('\n')});
  } catch(e) { $('comp-estado').textContent=e.message; return; }
  if(solicitud.api && !confirm('Se enviarán la escena, la pregunta y las aportaciones de esta hoja al proveedor mediante Excalibur. La consulta puede tener coste. ¿Continuar?')) return;
  descartarPropuesta();
  consultaActiva=new AbortController();
  $('comp-consultar').disabled=true;
  $('comp-estado').textContent='Esperando a '+autor+'…';
  try {
    const texto=await consultar(solicitud,consultaActiva.signal);
    if(copia.id!==ejemplar || copia.clave!==seleccion) { $('comp-estado').textContent='La hoja cambió durante la consulta. Solicita otra propuesta.'; return; }
    propuesta={hoja:hojaActual,autor};
    $('comp-texto').value=texto;
    $('comp-borrador').hidden=false;
    $('comp-estado').textContent=autor+' ha escrito una propuesta. Revísala antes de añadirla.';
  } catch(e) { $('comp-estado').textContent=e.message || 'No se pudo consultar el modelo.'; }
  finally { consultaActiva=null; $('comp-consultar').disabled=!estado.hojas.length; }
};
$('dictamen').onclick=()=>abrir('Las cuatro voces',margen());
$('premio').onclick=encuadernar;
$('importar').onclick=()=>{
  $('error').textContent='';
  $('sustituye').textContent=copia.clave?'Al abrir el ejemplar se sustituirá la partida de esta pestaña. Guarda antes tu libro.':'';
  $('cargar').showModal();
};
$('recuperar').onsubmit=e=>{
  e.preventDefault();
  const clave=$('clave').value.replace(/[\s-]+/g,'');
  if(!/^[1-4]+$/.test(clave)) {
    $('error').textContent='La clave solo admite las cifras 1, 2, 3 y 4. Revisa los grupos.';
    return;
  }
  copia=nuevo(clave);
  $('clave').value='';
  $('cargar').close();
  mostrar();
  encuadernar();
};
$('reiniciar').onclick=()=>{$('borrar').returnValue='';$('borrar').showModal();};
$('borrar').onclose=()=>{if($('borrar').returnValue==='nuevo'){copia=nuevo();mostrar();}};
document.addEventListener('keydown',ev=>{
  if(ev.repeat || ev.altKey || ev.ctrlKey || ev.metaKey || document.querySelector('dialog[open]') || ev.target.closest('input, textarea, select, [contenteditable=true]'))return;
  if(/^[1-4]$/.test(ev.key)) proponer(Number(ev.key));
  if(ev.key==='6') $('dictamen').click();
  if(ev.key==='7') $('premio').click();
});
mostrar();
