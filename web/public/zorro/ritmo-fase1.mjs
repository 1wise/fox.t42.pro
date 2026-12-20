// Cronómetro de partida: no identifica jugadores ni contacta servicios.
export function crearRitmo(snapshot, ahora = () => performance.now()) {
  const prev = snapshot?.version === 1 ? snapshot : {};
  const visitas = Array.isArray(prev.visitas) ? prev.visitas.slice(0, 512).filter(
    v => typeof v?.paso === 'string' && v.paso.length < 80 &&
      Number.isFinite(v.ms) && v.ms >= 0
  ).map(v => ({paso:v.paso, ms:v.ms, primeraMs:Number.isFinite(v.primeraMs) &&
      v.primeraMs >= 0 && v.primeraMs <= v.ms ? v.primeraMs : null})) : [];
  let ausente = prev.ausente === true;
  let faltas = Number.isSafeInteger(prev.faltas) && prev.faltas >= 0 ? prev.faltas : 0;
  let actual = Number.isInteger(prev.actual) && visitas[prev.actual] ? prev.actual : -1;
  let visible = true, inicio = null;
  const correr = () => {
    if (inicio === null && actual >= 0 && !ausente && visible) inicio = ahora();
  };
  const parar = () => {
    if (inicio !== null) {
      visitas[actual].ms += Math.max(0, ahora() - inicio);
      inicio = null;
    }
  };
  return {
    mostrar(paso) {
      if (actual >= 0 && visitas[actual].paso === paso) { correr(); return; }
      parar();
      actual = -1;
      if (paso && visitas.length < 512) {
        actual = visitas.length;
        visitas.push({paso, ms:0, primeraMs:null});
        correr();
      }
    },
    decision() {
      parar();
      if (actual >= 0 && visitas[actual].primeraMs === null) visitas[actual].primeraMs = visitas[actual].ms;
      correr();
    },
    ausencia(valor) { parar(); ausente = Boolean(valor); correr(); },
    get ausente() { return ausente; },
    visibilidad(valor) { parar(); visible = Boolean(valor); correr(); },
    falta() { faltas++; },
    guardar() {
      parar();
      const estado = {version:1, visitas:visitas.map(v=>({...v})), ausente, actual, faltas};
      correr();
      return estado;
    },
    resumen(completa) {
      parar();
      const porPaso = new Map();
      let total = 0;
      for (const v of visitas) {
        const d = porPaso.get(v.paso) ?? {paso:v.paso, visitas:0, activoMs:0, primeraRespuestaMs:v.primeraMs};
        d.visitas++; d.activoMs += v.ms; total += v.ms;
        porPaso.set(v.paso,d);
      }
      correr();
      return {activoMs:Math.round(total), faltas, perfectDefense:Boolean(completa && faltas === 0),
        pasos:[...porPaso.values()].map(d=>({...d, activoMs:Math.round(d.activoMs),
          primeraRespuestaMs:d.primeraRespuestaMs===null?null:Math.round(d.primeraRespuestaMs),
          proporcion:total?d.activoMs/total:0}))};
    }
  };
}
