// Timestamp: 2026-12-18 | Version: 0.7.1 | Author & Credits: https://www.alawise.es/1-s
// Labyrinth 2.8 reads the fragment on entry. Keep the edition and choices
// together, without copying the author's notes, profile, alias or API key.
export function destino({clave, sello} = {}) {
  const url = new URL('https://labyrinth.t42.pro/');
  const datos = new URLSearchParams({from: 'fox'});
  if (typeof clave === 'string' && /^(?:F7-[0-9A-F]{8}-[1-4]{1,8}|G[1-4]{1,8}|[1-4]{4,160})$/.test(clave)) {
    datos.set('clave', clave);
  } else if (['mano', 'golpes', 'freno'].includes(sello)) {
    datos.set('sello', sello);
    datos.set('receta', 'AUX-R2');
  } else {
    return null;
  }
  url.hash = datos.toString();
  return url.href;
}

// Only explicit navigation leaves Fox. Keep the book open in its own tab.
export function paso(pase) {
  const url = destino(pase);
  if (!url) return null;
  const enlace = document.createElement('a');
  enlace.href = url;
  enlace.target = '_blank';
  enlace.rel = 'noopener noreferrer';
  enlace.className = 'pasarela';
  enlace.textContent = pase.sello ? 'Llevar el billete al Laberinto' : 'Continuar en el Laberinto con mi clave';
  enlace.title = 'Abrir labyrinth.t42.pro en otra pestaña';
  return enlace;
}
