# Timestamp: 2026-12-16 | Version: 0.4.1 | Author & Credits: https://www.alawise.es/1-s
"""Generate the solo iPXE edition from the same moves used by the AUX lobby."""
from collections import deque
from pathlib import Path
import sys
import zorro
import pluma

CABECERA = """#!ipxe
# Timestamp: 2026-12-16 | Version: 0.4.1 | Author & Credits: https://www.alawise.es/1-s
__LIBRO__
:portada
menu t42 / La saga del Laberinto     *     La caza del zorro
item --gap
item --gap Maitre Corbeau, sur un arbre perche,
item --gap Tenait en son bec un fromage.                 Jean de La Fontaine
item --gap
item --gap Puck: En la fabula ya sabemos lo que hiciste con el queso.
item --gap       Me interesa lo que haras con los cuatro que vienen por ti.
item --gap
item --gap Mateo, 4.3: He dejado el taller abierto. Bajo a por te.
item --gap Libro de guardia: Recibido. Queda anotado.
item --gap
item --key 1 s0      [1] Jugar a solas / sin red
item --key 2 reglas  [2] Leer las reglas
item --key 3 equipo  [3] Entrar en un vestibulo AUX / requiere red y t42d
item --key 0 lzvolver [0] Volver a mi libro
choose t42_ir || goto lzvolver
goto ${t42_ir}

:reglas
menu t42 / El zorro mueve primero
item --gap Tu ficha es Z. Alcanza la fila 8 en diagonal.
item --gap Avanza o retrocede una casilla libre. No hay saltos.
item --gap Una sola de las cuatro guardias (+) baja tras cada jugada.
item --gap Si no pueden bajar, escapas. Si te cercan, puedes repetir.
item --gap Las teclas numericas eligen una salida disponible.
item --gap La version en red permite examinar cruces y formar equipos.
item --key 1 s0 [1] Entrar en el jardin
item --key 0 portada [0] Volver
choose t42_ir || goto portada
goto ${t42_ir}

:equipo
echo El vestibulo compartido requiere un servidor t42d accesible.
echo Escribe la URL completa del menu .ipxe o pulsa Esc para regresar.
set t42_sala https://pxe.t42.pro/t42.ipxe
read t42_sala || goto portada
isset ${t42_sala} || goto portada
dhcp || goto sinred
chain --autofree ${t42_sala} || goto sinred
goto portada
:sinred
prompt Sala no disponible. Pulsa una tecla para volver al jardin. ||
goto portada

:cerco
menu t42 / Cerco
item --gap Puck: Quieto. Esta vez tu sombra ha llegado antes que tu.
item --gap La verja sigue abierta para otra carrera.
item --key 1 s0 [1] Repetir la caza
item --key 0 portada [0] Volver
choose t42_ir || goto portada
goto ${t42_ir}

:escapa
menu t42 / Fin de guardia
item --gap Puck: Alto. Se suspende la caza.
item --gap El zorro mira atras. Los cuatro siguen en sus puestos.
item --gap Puck: Ahora guardamos tu camino de vuelta.
item --gap El cuervo baja al muro. Todavia tiene el queso.
item --key 1 cantar [1] Pedirle una cancion
item --key 2 plato [2] Poner un plato en el muro
item --key 3 callar [3] Guardar silencio
choose t42_ir || goto escapa
goto ${t42_ir}
:cantar
set t42_miga El cuervo deja el queso en el muro y se aclara la voz.
goto anden
:plato
set t42_miga El cuervo parte el queso en dos. Acerca la mitad al zorro.
goto anden
:callar
set t42_miga El cuervo guarda silencio tambien. Ahora se oye la persiana.
__TICKET_OFFICE__
:parte
menu t42 / El caso de la persiana
item --gap ${t42_billete}
item --gap 07:36 / B17 / Manana, antes de abrir, cierra la de arriba.
item --gap 07:39 / R17 / Recibido. Referencia B17. Campo pie.
item --key 1 cotejo [1] Volver a mirar
choose t42_ir || goto portada
goto ${t42_ir}
:cotejo
menu t42 / El recibo
item --gap 07:36 / B17 / Pie de foto: Manana, antes de abrir...
item --gap 07:39 / R17 / Recibido. Referencia B17. Campo pie.
item --gap 07:42 / P22 / Pie corregido: El lunes por la manana...
item --gap Que consta que se recibio a las 07:39?
item --key 1 volver [1] La fotografia de P22
item --key 2 taller [2] El pie del borrador B17
item --key 3 volver [3] Una respuesta personal de Mateo
choose t42_ir || goto parte
goto ${t42_ir}
:volver
prompt Guillermo: Que campo identifica el acuse? Pulsa una tecla. ||
goto cotejo
:taller
menu t42 / T-02 / Que receta servia para la prueba?
item --gap Ensayo en x86_64. 512 MB de RAM, sin disco, musl y BusyBox ash.
item --gap La ultima retirada aun figura en el menu de AUX.
item --key 1 disco [1] AUX-R1   Debian Netboot / glibc / disco
item --key 2 acta  [2] AUX-R2   Alpine Virt / musl y ash / RAM
item --key 3 dash  [3] AUX-R3   Void Live / musl y dash / 768 MB
choose t42_ir || goto cotejo
goto ${t42_ir}
:disco
prompt Puck: Has traido el disco? Aqui solo hay memoria. ||
goto taller
:dash
prompt Puck: Vuelve a calcular la memoria que necesita esa imagen. ||
goto taller
:acta
menu t42 / Acta del taller
item --gap ${t42_miga}
item --gap ${t42_billete}
item --gap B17 y R17 cotejados. Receta AUX-R2 identificada.
item --gap Mateo: Deja la taza donde estaba, por favor.
item --gap Libro de guardia: Cuento dos tazas. Solo veo una silla.
item --gap
item --gap Continuacion web en labyrinth.t42.pro / La Pasarela
item --key 1 s0 [1] Volver a jugar
item --key 0 portada [0] Regresar al comienzo
choose t42_ir || goto portada
goto ${t42_ir}
:terminar
clear t42_ir ||
clear t42_miga ||
clear t42_billete ||
clear t42_sala ||
exit 0
"""


def taquilla():
    # Use the same story text for the local station and the network lobby.
    def pagina(etiqueta, titulo, texto, opciones):
        yield ":" + etiqueta
        yield "menu t42 / " + titulo
        if etiqueta == "anden":
            yield "item --gap ${t42_miga}"
        if etiqueta in zorro.BILLETES:
            yield "set t42_billete " + zorro.BILLETES[etiqueta][-1]
        for linea in texto:
            yield "item --gap " + linea
        for i, (dest, nombre) in enumerate(opciones, 1):
            yield f"item --key {i} {dest} [{i}] {nombre}"
        yield "choose t42_ir || goto " + etiqueta
        yield "goto ${t42_ir}"
    yield from pagina("anden", "La Marmota", zorro.ANDEN, [
        ("vagon", "Saltar al vagon"), ("mano", "Tenderle la mano a la Marmota")])
    yield from pagina("vagon", "El vagon", zorro.VAGON, [
        ("freno", "Tirar del cordon"), ("golpes", "Dar cuatro golpes")])
    for llave, (titulo, *texto) in zorro.BILLETES.items():
        yield from pagina(llave, titulo, texto[:-1], [("parte", "Abrir el expediente")])


def generar():
    # A finite directed graph fits in one initrd. Sorting equivalent guards
    # removes redundant states without changing any legal destination.
    inicio = (zorro.INICIO, tuple(zorro.GUARDIA))
    ids = {inicio: "s0"}
    cola = deque([inicio])
    yield CABECERA.replace("__LIBRO__", "\n".join(pluma.menu())).replace("__TICKET_OFFICE__", "\n".join(taquilla()))
    while cola:
        pos, guardia = estado = cola.popleft()
        turno = 1 + sum(8 - int(g[1]) for g in guardia)
        yield ":" + ids[estado]
        yield f"menu t42 / La caza del zorro    Turno {turno}    Z en {pos}    Meta: fila 8"
        yield "item --gap X : a b c d e f g h"
        for fila in range(8, 0, -1):
            casillas = [col + str(fila) for col in zorro.COLUMNAS]
            marcas = ["Z" if c == pos else "+" if c in guardia else "." for c in casillas]
            yield f"item --gap {fila} : " + " ".join(marcas)
        yield "item --gap Z Zorro / + Guardia"
        for n, dest in enumerate(zorro.vecinos(pos, guardia), 1):
            paso = zorro.respuesta(dest, list(guardia))
            if dest[1] == "8" or not paso:
                enlace = "escapa"
            else:
                orig, fin = paso
                sig = tuple(sorted(fin if c == orig else c for c in guardia))
                clave = (dest, sig)
                if not any(zorro.vecinos(dest, sig)):
                    enlace = "cerco"
                else:
                    if clave not in ids:
                        ids[clave] = "s" + str(len(ids))
                        cola.append(clave)
                    enlace = ids[clave]
            yield f"item --key {n} {enlace} [{n}] Mover a {dest}"
        yield "item --key 0 portada [0] Portada"
        yield "choose t42_ir || goto portada"
        yield "goto ${t42_ir}"


if __name__ == "__main__":
    Path(sys.argv[1]).write_text("\n".join(generar()) + "\n", encoding="ascii")
