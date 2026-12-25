# Fox Hound 0.7.4 · continuidad editorial

Fecha: 2026-12-25 · Autor y créditos: https://www.alawise.es/1-s

Base: 497f6863ddc1a3140924a01c468a710cd4ee1c48, rama `edicion/fase1-cronometro`. Esta actualización añade únicamente la edición web de Fox y las pruebas. La portada, el tablero, las preguntas y las versiones iPXE existentes se conservan.

## Actualizar una copia local

```sh
cd ~/services/fox.t42.pro
git fetch origin
git status --short --branch
git switch edicion/fase1-cronometro
git pull --ff-only origin edicion/fase1-cronometro
node --test tests/*.mjs
python3 -m unittest discover -s tests -p 'test_*.py'
(cd t42d && python3 -m unittest discover -p 'test_*.py')
```

Si la rama local no existe, usar `git switch --track origin/edicion/fase1-cronometro` en lugar de `git switch`. No cambiar de rama con archivos locales sin revisar.

## Despliegue estático en Excalibur

Preparar una carpeta de versión nueva (0.7.4) con `web/public/zorro/.`, sin sobrescribir la raíz activa. Ajustar los permisos a 755 para directorios y 644 para archivos, y restaurar el contexto SELinux. Comprobar la configuración activa de Nginx antes de cambiar únicamente la raíz HTTPS de Fox. Mantener el certificado, la ubicación autenticada de Ask Jeeves y los límites de petición existentes. Validar con `nginx -t` antes de recargar. Conservar la versión anterior para poder revertir.

La plantilla `web/deploy/excalibur/fox/fox.conf` corresponde a 0.7.1 y no debe instalarse automáticamente. No es necesario cambiar el daemon iPXE ni la edición iPXE por esta actualización. La pasarela de modelos en vivo y el servicio real se comprueban separadamente.

## Validación y relevo

- La simulación sin IA no realiza llamadas automáticas. La generación en vivo es opcional; las pruebas usan un modelo simulado.
- El archivo `t42-fox-handoff-v2` conserva `extraData.phase1Outcome` y, tras la defensa, incluye la ficha `extraData.puck` de esquema `t42-puck-subroot-v1`. La clave F7 sola no transporta mediciones.
- La función `recibirEnSubroot` comprueba la coherencia de la ficha con las decisiones. No autentica al jugador. El motor de la segunda fase debe importarla para reconstruir el mundo.
- Las fuentes de avisos y Mama Office pertenecen a Labyrinth, no al repositorio de Fox: https://github.com/1wise/labyrinth.t42.pro/tree/edicion/saga-web-1.2.1/Maria/out/saga-web.
- La redacción del modo sin conexión combina fragmentos existentes. La originalidad generativa en cada folio requiere seleccionar el modelo en vivo y comprobar su disponibilidad.
