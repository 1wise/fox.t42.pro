# La caza del zorro · 0.7.1

La misma aventura se abre como libro en `libro.html` o como partida en `caza.html`. El acceso antiguo `gemma.html` también abre el libro nuevo. Los tres usan `partida.mjs`. Sirve el contenido de `web/public/zorro` como sitio estático, con los módulos .mjs enviados como JavaScript.

## Partidas

«Nueva aventura» genera una semilla aleatoria y conserva los últimos comienzos para evitar repetir el mismo misterio inmediatamente. Al abrir el sitio se recupera la última partida local. «Archivo» muestra la clave F7 del recorrido. Al pegarla en otro navegador se reconstruyen las elecciones y la posición. Los textos opcionales del taller y la defensa ante el gremio se conservan en el navegador y en el HTML descargado. La clave por sí sola deja la defensa pendiente.

Cada uno de los siete primeros folios corresponde a una diagonal hacia la verja. Las preguntas que terminan en la misma casilla pueden cambiar el relato y la respuesta de la guardia. Al tocar una casilla se filtran las preguntas. La elección confirma el paso. El octavo folio, ya en la verja, decide qué quedará en el libro. Una propuesta de Puck se puede revisar antes de anotarla. Cada partida mantiene un camino hasta la salida.

## Composición

- `misterios.mjs` contiene seis premisas, sus aperturas y sus explicaciones alternativas.
- `aventura.mjs` combina una semilla y decisiones con esas premisas. Las cuatro perspectivas abren distintas líneas de investigación. La primera decisión y la semilla intervienen en la resolución. Se seleccionan tres pruebas entre seis mecanismos y se genera su solución al mismo tiempo. Las piezas literarias se combinan localmente sin consumir una API.
- `tablero.mjs` representa las posiciones que reconstruye el motor. La vista nunca resuelve una jugada aparte.
- `partida.mjs` comparte la navegación, la defensa, la carta, el archivo y las aportaciones de escritura entre vistas. Ninguna respuesta de IA modifica la solución del expediente.
- La clave F7 debe continuar reproduciendo las mismas jugadas si en el futuro se publica una edición con reglas nuevas. Para cambiar las reglas se debe conservar este lector y asignar un prefijo nuevo.

## Ediciones anteriores

Desde «Archivo» se puede seguir jugando a La hora del cuervo en `cuervo.html` con las claves G, El domingo robado en `domingo.html` con las claves numéricas y el tablero clásico en `guardia.html`. Los menús iPXE previos conservan sus reglas y sus códigos.

## Comprobación desde la raíz

```sh
node tests/aventura.mjs
node tests/gemma.mjs
node tests/mariane.mjs
python3 -m unittest discover -s tests
python3 -m unittest discover -s t42d
```
