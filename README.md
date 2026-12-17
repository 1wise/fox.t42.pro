# La caza del zorro · fox.t42.pro

Libro-juego de T42 con cuatro voces, 32 escenas y una edición iPXE. Las partidas web se conservan en la pestaña y pueden recuperarse mediante una clave. Las cinco puertas conectan con Kamala, AUX, AlaWise, T42 y Ask Jeeves.

El código de esta edición procede de `1wise/labyrinth.t42.pro`, versión 0.4.2. El libro y su sitio son independientes. La sala de equipo sigue enlazando a `labyrinth.t42.pro`.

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
