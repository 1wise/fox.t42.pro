# La caza del zorro · fox.t42.pro

## Fox Hound · 0.7.4 (2026-12-25)

Edición sincronizada con La saga del Laberinto. Conserva el tablero original de 64 casillas, siete desplazamientos, ocho decisiones narrativas y la defensa final, además de las rutas anteriores.

- Reloj activo independiente de la calidad de la defensa. Ausencia/Reanudar, revisitas y cotejo sin pérdida de las pruebas vistas.
- Libro y tablero comparten la partida. La clave F7 reconstruye las decisiones; el archivo JSON conserva las mediciones y las revisitas.
- Puck aporta prosa desde el primer folio: edición sin conexión, texto original o GPT-OSS 20B por la pasarela protegida de Ask Jeeves, cuando esté disponible. El modelo no decide las pruebas ni el resultado.
- La ficha de continuidad para Puck se exporta al superar la defensa. El resto de la saga reconstruye el mundo en /subroot.
- El libro de visitas acepta alias y fecha ficticios; no se incluyen en la ficha ni se envían al modelo.

[Guía de actualización 0.7.4](docs/fox-0.7.4.md) · [Distribución Fox y Mama Office](web/public/zorro/descargas.html).

## Mama Office · 1.2.2

La biblioteca, los expedientes IA-less, la central de alertas configurable, la autoría literaria y el despacho de María se mantienen en este repositorio. `web/public/zorro/mama-office.html` contiene el juego y `web/public/zorro/mama-despacho.html` la coordinación. `web/public/zorro/camelot/` contiene el kit opcional iPXE. Labyrinth, /subroot y el despliegue de Camelot son responsabilidad técnica de Ei en [1wise/labyrinth.t42.pro](https://github.com/1wise/labyrinth.t42.pro).

## Mariane · 0.7.1 (edición anterior)

Mariane es la zorra que acompaña al lector. Gemma es su modelo local inicial. El personaje mantiene su nombre aunque se elija otro motor. [Libro y tablero](AVENTURAS.md) comparten la partida. Las claves F7, G y numéricas siguen funcionando, al igual que los nombres de archivo de las ediciones anteriores.

Para pasar al segundo tomo, abrir «Archivo» o cerrar el expediente y elegir «Continuar en el Laberinto con mi clave». El enlace abre Labyrinth 2.8 en una pestaña nueva. Solo incluye la clave de lectura en el fragmento de la URL. Esa clave permite reconstruir las elecciones. Las aportaciones privadas, el perfil y las claves de proveedor quedan fuera. En «El domingo robado» se encuentra en «Mi libro» desde la cuarta elección hasta la 160. El jardín clásico entrega el sello y la receta al cerrar el acta.

## El domingo robado · Edición anterior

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
