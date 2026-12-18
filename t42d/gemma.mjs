// Timestamp: 2026-12-18 | Version: 0.7.1 | Author & Credits: https://www.alawise.es/1-s
// Generate small text-only menus directly from the illustrated edition.
// Never chain a remote image or send the child's decisions over the network.
import {paginas,orden,titulo,examen,gremio} from '../web/public/zorro/barcos.mjs';
const plano=s=>s.normalize('NFD').replace(/[\u0300-\u036f¿¡«»]/g,'').replaceAll('…','...');
const lineas=['#!ipxe','# Timestamp: 2026-12-18 | Version: 0.7.1 | Author & Credits: https://www.alawise.es/1-s',
 'set gm_lib G','goto gm0'];
function brecha(txt){
  let fila='';
  for(const palabra of plano(txt).split(' ')){
    if(fila.length+palabra.length>63){lineas.push('item --gap '+fila);fila='';}
    fila+=(fila?' ':'')+palabra;
  }
  lineas.push('item --gap '+fila);
}
function ir(salir){
  lineas.push('choose gm_ir || goto '+salir,'goto ${gm_ir}');
}
for(const [n,pag] of paginas.entries()){
  const id='gm'+n;
  lineas.push(':'+id,'menu '+plano(titulo)+' / '+(n+1)+' de 8 / '+plano(pag.titulo));
  brecha(pag.relato);
  brecha('Mariane. '+pag.gemma);
  lineas.push('item --gap');
  for(const [k,i] of orden[n].entries()){
    const num=k+1;
    lineas.push('item --key '+num+' '+id+'_'+num+' ['+num+'] '+plano(pag.opciones[i][0]));
  }
  lineas.push('item --gap','item --key 0 gmfin [0] Guardar la clave y salir');
  ir('gmfin');
  for(const [k,i] of orden[n].entries()){
    const num=k+1, paso=id+'_'+num, [,resultado,duda]=pag.opciones[i];
    lineas.push(':'+paso);
    if(duda){
      lineas.push('menu Un momento, dice Puck');
      brecha(duda);
      lineas.push('item --key 1 '+id+' [1] Volver a pensar','item --key 2 '+paso+'ok [2] Probar de todos modos');
      ir(id);
      lineas.push(':'+paso+'ok');
    }
    lineas.push('set gm_lib ${gm_lib}'+num,'menu '+plano(pag.titulo)+' / ${gm_lib}');
    brecha(resultado);
    lineas.push('item --gap');
    brecha('Del diario de Miniyo.v2. '+pag.mini);
    const sig=n===paginas.length-1?'juicio0':'gm'+(n+1);
    lineas.push('item --key 1 '+sig+' [1] '+(sig==='juicio0'?'Defender el caso':'Pasar la pagina'),'item --key 0 gmfin [0] Guardar la clave y salir');
    ir('gmfin');
  }
}
for(const [n,[preg,opciones,bien,pista]] of examen.entries()){
  const id='juicio'+n;
  lineas.push(':'+id,'menu Fox Malapinta / Dictamen '+(n+1)+' de 3');
  brecha(preg);
  const sig=n===examen.length-1?'gmhonor':'juicio'+(n+1);
  opciones.forEach((txt,i)=>lineas.push('item --key '+(i+1)+' '+(i===bien?sig:id+'p'+i)+' ['+(i+1)+'] '+plano(txt)));
  ir('gmfin');
  opciones.forEach((_,i)=>{if(i!==bien)lineas.push(':'+id+'p'+i);});
  lineas.push('menu Puck pide la palabra');
  brecha(pista);
  lineas.push('item --key 1 '+id+' [1] Revisar las pruebas');
  ir('gmfin');
}
lineas.push(':gmhonor','menu '+plano(gremio).replace('·','/'),'item --gap Plaza honorifica / ${gm_lib}',
 'item --gap En la web podras defender de nuevo el caso para sellar tu ejemplar.',
 'item --key 1 gmfin [1] Ver la clave');
ir('gmfin');
lineas.push(':gmfin','menu Mi libro / '+plano(titulo),'item --gap Anota tu clave si ya has elegido al menos una pregunta.',
 'item --gap Clave: ${gm_lib}','item --gap Abre La hora del cuervo en La saga del Laberinto.',
 'item --gap Archivo / Recuperar una partida / Abrir',
 'item --key 1 gmend [1] Cerrar el libro','choose gm_ir || goto gmend',':gmend','exit');
process.stdout.write(lineas.join('\n')+'\n');
