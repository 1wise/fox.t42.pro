# Despliegue de Fox 0.7.1

Desde la raíz del repositorio, ejecutar `cd web/deploy/excalibur/fox` y `origen=../../../public/zorro` antes de comenzar los pasos.

Si Fox ya dispone de HTTPS, mantener el certificado y la configuración local. Preparar el directorio nuevo con los estáticos, verificar los permisos y cambiar únicamente la raíz de la versión en el bloque HTTPS existente. Comparar la ubicación protegida de Ask Jeeves antes de activar el taller. Conservar el directorio anterior para volver a él si falla una prueba.

## Modelos y acceso

La configuración HTTPS de 0.7.1 reutiliza el laboratorio Ask Jeeves mediante `127.0.0.1:17942` y el archivo `/etc/nginx/jeeves.htpasswd`. La consulta queda protegida con el usuario y contraseña existentes del laboratorio. Verificar la configuración real y la disponibilidad de ese servicio antes de sustituir Nginx. El acceso al libro sigue abierto. Las consultas a modelos requieren autenticarse. Los proveedores externos requieren además la clave del propio usuario y su confirmación.

## Excalibur · Fedora con Nginx

Ejecutar en Excalibur. Confirmar que las dos direcciones públicas corresponden al servidor y que Nginx atiende ambos protocolos. Revisar el nombre exacto, los certificados y la ruta de publicación antes de copiar nada.

```bash
getent ahosts fox.t42.pro
sudo nginx -T 2>&1 | grep -E 'server_name.*fox[.]t42[.]pro|default_server|conflicting server name'
sudo certbot certificates
sudo ls -ld /etc/nginx/conf.d/fox.t42.pro.conf /var/www/fox.t42.pro
```

Si ya hay un bloque con ese nombre, integrar los cambios en su fichero tras hacer una copia fuera de `conf.d`. Los pasos siguientes presuponen un alta nueva. Una respuesta genérica UTC/NTP puede venir del servidor predeterminado. Conservar ese servidor y los bloques de T42 y Labyrinth. Las plantillas de Fox solo declaran su nombre exacto.

### 1. Publicar los estáticos en un directorio nuevo

```bash
test -f "$origen/libro.html" && test -f "$origen/rutas.mjs"
sudo install -d -m 0755 /var/www/fox.t42.pro/.well-known/acme-challenge
sudo mkdir -m 0755 /var/www/fox.t42.pro/0.7.1 &&
  sudo cp -R --no-preserve=ownership,mode "$origen/." /var/www/fox.t42.pro/0.7.1/
sudo find /var/www/fox.t42.pro/0.7.1 -type d -exec chmod 755 {} +
sudo find /var/www/fox.t42.pro/0.7.1 -type f -exec chmod 644 {} +
sudo restorecon -RF /var/www/fox.t42.pro
```

### 2. Certificado

Si ya hay certificado válido para Fox, saltar este apartado y ajustar las dos rutas de certificado en `fox.conf`. Para una primera emisión por HTTP con Certbot, el bloque provisional solo permite las comprobaciones de dominio. Las demás rutas devuelven 503 hasta el paso 3.

```bash
sudo test ! -e /etc/nginx/conf.d/fox.t42.pro.conf &&
  sudo install -m 0644 fox-bootstrap.conf /etc/nginx/conf.d/fox.t42.pro.conf
sudo nginx -t && sudo systemctl reload nginx
sudo certbot certonly --webroot -w /var/www/fox.t42.pro -d fox.t42.pro
```

Comprobar que Certbot devuelve las rutas indicadas en `fox.conf`. En caso de error, revisar la resolución IPv4 e IPv6 y el acceso al puerto 80. Conservar el certificado y la clave en el servidor.

### 3. Activar la web

Aplicar solo si la ruta de destino está libre o contiene la plantilla provisional recién instalada. No cargar simultáneamente los dos ficheros. Verificar que la prueba de Nginx termina sin conflictos de nombre.

```bash
sudo install -m 0644 fox.conf /etc/nginx/conf.d/fox.t42.pro.conf
sudo nginx -t && sudo systemctl reload nginx
curl -4fsSL -o /dev/null -w '%{http_code} %{url_effective}\\n' https://fox.t42.pro/
curl -6fsSL -o /dev/null -w '%{http_code} %{url_effective}\\n' https://fox.t42.pro/
curl -fsSI https://fox.t42.pro/rutas.mjs
curl -fsS https://fox.t42.pro/zorro.ipxe | sed -n '1p'
```

Se espera 200 en `/libro.html` por ambas familias, JavaScript en `rutas.mjs` y `#!ipxe` en la primera línea del menú. Comprobar también [las rutas](https://fox.t42.pro/index.html#rutas). Si se usa Certbot, revisar la renovación y la recarga de Nginx tras renovar.

Para retirar un alta nueva, mover únicamente el fichero de Fox fuera de `conf.d`, conservar la web y repetir la prueba antes de recargar. Si había una configuración anterior, restaurar su copia.

## Cinco páginas de entrada

En `enlaces.html` se puede copiar el párrafo de cada web junto a su contenido relacionado. Activar cuando Fox responda por HTTPS. El fragmento solo elige la dedicatoria de la primera página. Las elecciones se guardan en la pestaña, sin perfil compartido entre dominios. Para cambiar de web, copiar la clave de «Mi libro» y usar «Recuperar de iPXE».

| Web de origen | Lugar | Destino |
| --- | --- | --- |
| Kamala | Recorrido de laberintos | [El olmo](https://fox.t42.pro/libro.html#kamala) |
| AUX | Libro de recetas | [La guardia](https://fox.t42.pro/libro.html#aux) |
| AlaWise | Edipo rey | [El testigo](https://fox.t42.pro/libro.html#alawise) |
| T42 | El Laberinto | [La segunda taza](https://fox.t42.pro/libro.html#t42) |
| Ask Jeeves | Banco de modelos | [Dos versiones](https://fox.t42.pro/libro.html#jeeves) |

Las cinco invitaciones son propuestas para integrar en los proyectos correspondientes. La instalación de Fox no modifica sus páginas.
