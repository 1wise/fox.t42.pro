# Timestamp: 2026-12-16 | Version: 0.4.0 | Author & Credits: https://www.alawise.es/1-s
"""Deterministic fox board and optional, session-scoped play preferences."""
from itertools import permutations
if __package__:
    from .tintas import marca
else:
    from tintas import marca

NOMBRES = ("Lince", "Nutria", "Buho", "Liebre", "Mirlo", "Gato", "Erizo", "Tejon")
ROLES = ("Data", "Systems", "Monitor", "Penetration")
ACCIONES = ("Cotejar dos partes", "Ver conexiones del cruce",
            "Consultar el ultimo cambio", "Ensayar un desvio en el tablero")
CUERVO = {
    "cantar": "El cuervo deja el queso en el muro y se aclara la voz.",
    "plato": "El cuervo parte el queso en dos. Acerca la mitad al zorro.",
    "callar": "El cuervo guarda silencio tambien. Ahora se oye la persiana.",
}
# These interludes are independent of ranking, preferences and the shared case.
ANDEN = ("Detras del muro hay una via. La Marmota asoma por la taquilla.",
         "Marmota: Vendo billetes para ir adonde os de la gana!",
         "Zorro: Pero si estan en blanco.",
         "Marmota: Pues claro! Escribe deprisa, que ya nos vamos!")
VAGON = ("Por fin en marcha. El zorro se rie, con el viento en las orejas.",
         "En la curva se cierra la puerta. El tirador se ha quedado fuera.",
         "A oscuras, un cordon le roza la frente.",
         "Al otro lado de la pared se oye respirar a alguien.")
BILLETES = {
    "mano": ("Dos billetes", "La Marmota cierra la taquilla de golpe. Salta.",
             "Pasan dos estaciones antes de que diga nada.",
             "Llevo media vida vendiendo estos billetes. Es la primera vez",
             "que alguien me dice: vienes?",
             "Dos destinos en el billete, cada uno con su propia letra."),
    "freno": ("A peticion del viajero", "El tren se detiene en mitad de un prado.",
              "La Marmota llega corriendo, con los zapatos en la mano.",
              "Aqui nunca habia una parada! Y, encantada,",
              "clava en la hierba el cartel de la taquilla.",
              "El billete nombra una estacion que ayer no existia."),
    "golpes": ("Cuatro golpes", "El zorro da cuatro golpes. Desde fuera le contestan cuatro.",
               "Se corre el cerrojo y entra el sol.",
               "Los cuatro guardias llevan un buen rato sentados en el estribo.",
               "Le han dejado sitio.",
               "Cuatro agujeros en el billete. A contraluz parecen una ventana."),
}
INICIO = "e1"
GUARDIA = ["b8", "d8", "f8", "h8"]
COLUMNAS = "abcdefgh"


def nueva():
    return dict(etapa="entrada", nombre=0, rev=0, elegidos=0, ayuda=False)


def vecinos(pos, ocupadas, perseguidor=False):
    col, fila = COLUMNAS.index(pos[0]), int(pos[1])
    for y in ([fila-1] if perseguidor else [fila+1, fila-1]):
        for x in (col-1, col+1):
            if 0 <= x < 8 and 1 <= y <= 8:
                dest = COLUMNAS[x] + str(y)
                if dest not in ocupadas:
                    yield dest


def respuesta(pos, guardia):
    # Keep all four adversaries deterministic and blind to observation mode.
    candidatas = []
    for orig in guardia:
        for dest in vecinos(orig, guardia + [pos], True):
            distancia = abs(ord(dest[0])-ord(pos[0])) + abs(int(dest[1])-int(pos[1]))
            candidatas.append((-int(orig[1]), distancia, orig, dest))
    return min(candidatas)[2:] if candidatas else None


def clasificar(cuentas, lineas):
    # Exploratory rule: abstain unless six distinct squares support one
    # dominant choice or a balanced pair. Screen position alone is not evidence.
    if sum(cuentas) != 6:
        return 0
    pareja = sorted(cuentas) == [0, 0, 3, 3]
    candidatos = [i for i, n in enumerate(cuentas) if n >= 5 or (pareja and n == 3)]
    if any(lineas[i].bit_count() < 2 for i in candidatos):
        return 0
    return sum(1 << i for i in candidatos)


def mover(f, dest):
    f["pos"] = dest
    f["turno"] += 1
    f["ultimo"] = "Zorro a " + dest
    jugada = respuesta(dest, f["guardia"])
    if dest[1] == "8" or not jugada:
        f["etapa"] = "revision"
    else:
        orig, fin = jugada
        f["guardia"][f["guardia"].index(orig)] = fin
        f["ultimo"] += " / guardia " + orig + " a " + fin
        if not list(vecinos(dest, f["guardia"])):
            f["etapa"] = "cerco"
    if f["etapa"] == "revision":
        # Keep a closing tableau, stripped of the optional consultation history.
        f["acta"] = [f["turno"], f["pos"], *f["guardia"]]
    if f["etapa"] != "tablero":
        # Drop live board fields and the sampled squares before the private review.
        if f["etapa"] == "revision" and f["ayuda"]:
            f["elegidos"] = clasificar(f["cuentas"], f["lineas"])
            f["motivo"] = ("Sugerencia: " + rotulo(f["elegidos"]) if f["elegidos"]
                           else "Sin patron suficiente. Eleccion libre.")
            f["resumen"] = "Primeras consultas D/S/M/P: " + "/".join(map(str,f["cuentas"]))
        for k in ("pos", "guardia", "ultimo", "turno", "vistas", "lineas", "cuentas"):
            f.pop(k, None)


def iniciar(f, ayuda):
    f.update(etapa="tablero", pos=INICIO, guardia=GUARDIA.copy(), turno=0,
             ultimo="Turno inicial. Zorro en e1.", ayuda=ayuda, elegidos=0)
    if ayuda:
        f.update(vistas=[], lineas=[0]*4, cuentas=[0]*4)


def olvidar(f):
    f.update(ayuda=False, elegidos=0)
    for k in ("vistas", "lineas", "cuentas", "motivo", "resumen"):
        f.pop(k, None)


def orden(f):
    # Rotate the four tools, so the first line is not always the same role.
    return [(i + f["turno"]) % 4 for i in range(4)]


def consultar(f, i):
    pos, guardia = f["pos"], f["guardia"]
    if f["ayuda"] and pos not in f["vistas"] and len(f["vistas"]) < 6:
        f["vistas"].append(pos)
        f["cuentas"][i] += 1
        f["lineas"][i] |= 1 << orden(f).index(i)
    salidas = list(vecinos(pos, guardia))
    if i == 0:
        return ["Parte inicial: " + " ".join(GUARDIA),
                "Parte vigente: " + " ".join(guardia),
                "Columnas libres: " + " ".join(c for c in COLUMNAS
                                                if all(p[0] != c for p in guardia))]
    if i == 1:
        return [p + " enlaza con " + " ".join(vecinos(p, guardia)) for p in salidas]
    if i == 2:
        return [f["ultimo"], "Guardias en fila mas baja: " +
                " ".join(g for g in guardia if g[1] == min(p[1] for p in guardia))]
    resultado = []
    for dest in salidas:
        jugada = respuesta(dest, guardia)
        if dest[1] == "8" or not jugada:
            resultado.append(dest + " permite salir.")
        else:
            orig, fin = jugada
            sig = [fin if p == orig else p for p in guardia]
            resultado.append(f"{dest} deja {len(list(vecinos(dest, sig)))} salidas tras la respuesta.")
    return resultado


def rotulo(mascara):
    return " ".join(n for i, n in enumerate(ROLES) if mascara & (1 << i)) or "Sin preferencia"


def revisar(f):
    filas = [("", "Los angelitos pasan a tu lado. Elige uno o varios oficios."),
             ("", "Se usaran tus elecciones para sugerir plazas. Puedes omitirlo.")]
    if f["ayuda"]:
        filas += [("", f["resumen"]), ("", f["motivo"]),
                  ("", "Preferencias de juego. No miden capacidad ni personalidad.")]
    else:
        filas.append(("", "Eleccion manual. Las consultas no se usan para proponer."))
    if "acta" in f:
        turno, pos, *guardia = f["acta"]
        filas.append(("", f"Acta de {NOMBRES[f['nombre']]} / {turno} turnos / Z en {pos}"))
        filas.append(("", "Puck: Ahora guardamos tu vuelta. " + " ".join(guardia)))
        if f.get("cuervo") in CUERVO:
            filas.append(("", CUERVO[f["cuervo"]]))
        else:
            filas.append(("cuervo", "El cuervo del jardin / escena opcional"))
    for i in range(len(ROLES)):
        estado = "[x]" if f["elegidos"] & (1 << i) else "[ ]"
        filas.append((f"rol{i}", f"{estado} {marca(i)} / {ACCIONES[i]}"))
    filas.extend([("seguir", "Confirmar seleccion y pasar a equipos"),
                  ("omitir", "Pasar a equipos sin preferencias")])
    if f.get("billete") in BILLETES:
        filas.append(("", BILLETES[f["billete"]][-1]))
    else:
        filas.append(("anden", "La taquilla de la Marmota / escena opcional"))
    if f["ayuda"]:
        filas.append(("borrar", "Olvidar sugerencias y elegir a mano"))
    return "1/2 - Revision privada", filas


def tablero(f, angel):
    pos, guardia = f["pos"], f["guardia"]
    filas = [("", "Z = zorro / 1-4 = guardias / alcanza la fila 8"),
             ("", "X | a b c d e f g h")]
    for y in range(8, 0, -1):
        def ficha(x):
            p = x + str(y)
            return "Z" if p == pos else str(guardia.index(p)+1) if p in guardia else "."
        filas.append(("", str(y)+" | "+" ".join(map(ficha, COLUMNAS))))
    filas += [("", f["ultimo"]), ("consultar", "Examinar el cruce sin mover (opcional)")]
    filas += [("m"+p, "Mover a "+p) for p in vecinos(pos, guardia)]
    if f.get("billete") in BILLETES:
        filas.append(("", BILLETES[f["billete"]][-1]))
    else:
        filas.append(("anden", "La taquilla de la Marmota / escena opcional"))
    if f["ayuda"]:
        filas.append(("borrar", "Olvidar consultas y continuar sin perfil"))
    if f["ayuda"]:
        filas[0] = ("", f"Z = zorro / 1-4 = guardias / fila 8 / consultas {len(f['vistas'])}/6")
    return f"1/2 - Zorro {pos} / {NOMBRES[f['nombre']]} / {angel} / turno {f['turno']+1}", filas


def elegir_operacion(f, op, angel):
    # Each screen has a revision. Retries and stale POSTs must not replay a move.
    prefijo = f"z{f['rev']}_"
    paso = op[len(prefijo):] if op.startswith(prefijo) else ""
    etapa = f["etapa"]
    aviso = f.pop("aviso", False) if paso else False
    if paso:
        f["rev"] += 1
    if etapa == "entrada":
        if paso == "nombre":
            return "1/2 - Seudonimo", [(f"n{i}", n) for i, n in enumerate(NOMBRES)]
        if paso in {f"n{i}" for i in range(len(NOMBRES))}:
            f["nombre"] = int(paso[1])
        if paso == "aviso":
            f["aviso"] = True
            return "1/2 - Ayuda privada opcional", [
                ("", "Solo en partida individual. En terminal comun elige manual."),
                ("", "Cuenta la primera consulta en 6 casillas distintas."),
                ("", "Propone con 5 de 6 o 3+3 en varias posiciones del menu."),
                ("", "Sin tiempos, voz, claves, modelos remotos ni estudio externo."),
                ("", "Recuentos hasta confirmar, olvidar o caducar."),
                ("", "Preferencias elegidas: hasta salir o 15 min sin actividad."),
                ("", "Caducidad al siguiente acceso. Puedes olvidar y corregir."),
                ("", "Mismo tablero, ayudas, acceso y premio en ambos modos."),
                ("manual", "Jugar sin recoger consultas"),
                ("adaptar", "Acepto la ayuda para esta caza individual"),
                ("volver", "Volver a la entrada")]
        if paso == "manual" or (paso == "adaptar" and aviso):
            iniciar(f, paso == "adaptar")
    elif etapa == "cerco" and paso == "otra":
        iniciar(f, f["ayuda"])
    elif etapa == "tablero":
        if paso == "borrar":
            olvidar(f)
        if paso == "consultar":
            opciones = [(f"c{i}", ACCIONES[i]) for i in orden(f)]
            return "Consultar en " + f["pos"], [("", "Cada consulta es gratuita. Se pueden ver las cuatro.")] + opciones + [("volver", "Volver al tablero")]
        if paso in ("c0", "c1", "c2", "c3"):
            i = int(paso[1])
            datos = consultar(f, i)
            return marca(i), [("", s) for s in datos] + [
                ("consultar", "Consultar otra herramienta"), ("volver", "Volver al tablero")]
        if paso in {"m"+p for p in vecinos(f["pos"], f["guardia"])}:
            mover(f, paso[1:])
    elif etapa == "revision":
        if paso == "anden":
            return "La Marmota", [("", t) for t in ANDEN] + [
                ("vagon", "Saltar al vagon"), ("mano", "Tenderle la mano a la Marmota"),
                ("volver", "Volver al acta")]
        if paso == "vagon":
            return "El vagon", [("", t) for t in VAGON] + [
                ("freno", "Tirar del cordon"), ("golpes", "Dar cuatro golpes")]
        if paso in BILLETES:
            f["billete"] = paso
            titulo, *texto = BILLETES[paso]
            return titulo, [("", t) for t in texto] + [("volver", "Guardar el billete")]
        if paso == "cuervo":
            return "El cuervo del jardin", [
                ("", "El cuervo baja al muro. Todavia tiene el queso."),
                ("cantar", "Pedirle una cancion"), ("plato", "Poner un plato en el muro"),
                ("callar", "Guardar silencio"), ("volver", "Volver al acta")]
        if paso in CUERVO:
            f["cuervo"] = paso
        if paso == "borrar":
            olvidar(f)
        if paso in ("rol0", "rol1", "rol2", "rol3"):
            f["elegidos"] ^= 1 << int(paso[-1])
        if paso in ("seguir", "omitir"):
            if paso == "omitir":
                olvidar(f)
            f.pop("motivo", None)
            f.pop("resumen", None)
            f.pop("acta", None)
            f.pop("cuervo", None)
            f.pop("billete", None)
            f.update(etapa="equipos", ayuda=False)
            return None
    if f["etapa"] == "entrada":
        return "1/2 - La caza del zorro", [
            ("", "MARZO / En este bloque estas cosas pasan a menudo."),
            ("", "Guillermo: El ordenador de Mateo, el del 4.3, vuelve a dar senales."),
            ("", "Tres vecinos dicen que fue a las 07:39. Busco voluntarios."),
            ("bloque", "Leer la convocatoria y escuchar a los vecinos"),
            ("", "Escapa por la fila 8. Cada movimiento provoca una respuesta."),
            ("", "Al quedar cercado puedes repetir. Despues formareis equipo."),
            ("", "Puck: Al cuervo ya le pediste que cantara. Y a los cuatro?"),
            ("nombre", "Seudonimo: "+NOMBRES[f["nombre"]]), ("angel", "Angelito: "+angel),
            ("manual", "Jugar sin perfil automatico / terminal compartida"),
            ("aviso", "Leer como se proponen oficios y decidir"),
            ("tintas", "Prologo en seis colores")]
    if f["etapa"] == "tablero":
        return tablero(f, angel)
    if f["etapa"] == "cerco":
        if paso == "borrar":
            olvidar(f)
        return "Cerco - nueva oportunidad", [("", "Consultas descartadas. Misma oportunidad de salir."),
                                               ("otra", "Repetir la caza"), ("borrar", "Desactivar sugerencias")]
    return revisar(f)


def proponer(miembros, perfiles, cupo):
    # Match confirmed preferences to open seats. Never move a reserved player.
    libres = sorted(set(range(cupo)) - {u["plaza"] for u in miembros})
    pendientes = [u["sid"] for u in miembros if u["plaza"] is None]
    mascaras = (3, 12) if cupo == 2 else (1, 2, 4, 8)
    def valor(plan):
        puntos = [(perfiles.get(sid, 0) & mascaras[p]).bit_count()
                  for sid, p in zip(pendientes, plan)]
        return sum(bool(n) for n in puntos), sum(puntos)
    mejor = max(permutations(libres, len(pendientes)), key=valor)
    return {sid: p for sid, p in zip(pendientes, mejor)
            if perfiles.get(sid, 0) & mascaras[p]}
