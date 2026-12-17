# La caza del zorro · fox.t42.pro

Libro-juego de T42 con cuatro voces, 32 escenas y una edición iPXE. Puck y Miniyo.v2 pueden proponer texto al libro mediante la pasarela de modelos. Las partidas web se conservan en la pestaña y pueden recuperarse mediante una clave. Las cinco puertas conectan con Kamala, AUX, AlaWise, T42 y Ask Jeeves.

El código de esta edición procede de `1wise/labyrinth.t42.pro`, versión 0.5.0. El libro y su sitio son independientes. La sala de equipo sigue enlazando a `labyrinth.t42.pro`.

- `web/public/zorro/` contiene la web, el tablero, imágenes y el menú iPXE.
- `t42d/` contiene los folios, los generadores y la lógica necesaria para regenerar el libro web y la edición iPXE.
- `web/deploy/excalibur/fox/` contiene las plantillas de Nginx, instrucciones de instalación y enlaces propuestos para las cinco webs.
- `tests/` verifica las rutas y las entradas.

Para comprobar esta edición se necesitan Python 3 y Node.js.

```bash
python3 -m unittest discover -s t42d -p test_pluma.py -v
python3 -m unittest discover -s tests -v
```

Para regenerar los archivos después de editar los folios.

```bash
python3 t42d/pluma.py web/public/zorro/pluma.mjs
python3 t42d/edicion.py web/public/zorro/zorro.ipxe
```

La guía de despliegue está en [web/deploy/excalibur/fox/README.md](web/deploy/excalibur/fox/README.md).

Autor y créditos [AlaWise · OpenMinds](https://www.alawise.es/1-s).

## Compañeros y modelos

Puck detiene la jugada para pedir una segunda mirada cuando se repite tres veces la misma voz. El jugador puede reconsiderarla o seguir. Miniyo.v2 y Puck también pueden proponer texto sobre la última hoja. El lector revisa y acepta cada aportación. La clave iPXE recupera las elecciones. Las aportaciones de IA se conservan en la pestaña y en el libro HTML descargado, por lo que hay que descargarlo para conservarlas al cerrar la sesión.

Los modelos locales y las consultas a OpenAI, Gemini, Grok, Claude, Mistral, DeepSeek o Qwen utilizan Ask Jeeves 0.2.0. La integración prevé el mismo acceso protegido de ese laboratorio y requiere comprobar su instalación y estado en Excalibur. Las opciones mostradas no acreditan que cada motor esté iniciado. Cada consulta a un proveedor usa la clave introducida por el jugador y puede generar cargos. La clave no se guarda en el libro ni en la sesión.

## Pasarela iPXE para equipos

La carpeta `t42d/` contiene el vestíbulo cooperativo 0.4.0. Sus plantillas de systemd y Nginx están en `deploy/pxe/`. El servicio previsto escucha únicamente en `127.0.10.1:8042` y mantiene los datos de partidas en `/var/lib/t42d/`. La web de Labyrinth permanece independiente. Su revisión y puesta en marcha se realizan paso a paso en Excalibur. El libro autónomo iPXE continúa siendo 0.4.1. Las consultas de IA del taller web dependen de Ask Jeeves.
