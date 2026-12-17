# Timestamp: 2026-12-15 | Version: 0.3.0 | Author & Credits: https://www.alawise.es/1-s
"""Six ink colors, with a readable fallback on monochrome iPXE consoles."""

# The final two inks are narrative sources, never player categories.
TINTAS = (
    ("D", "Verde", "Data", 32),
    ("S", "Amarillo", "Systems", 33),
    ("M", "Azul", "Monitor", 34),
    ("P", "Rojo", "Penetration", 31),
    ("C", "Violeta", "Cronistas", 35),
    ("H", "Blanco", "Hechos de Mateo", 37),
)
# Order within each scene: observable fact, record, structure, time, test, witness.
ORDEN = (5, 0, 1, 2, 3, 4)
ESCENAS = (
    ("La taza del ausente",
     "Mateo sirve dos tazas de te. Solo hay una silla.",
     "El inventario cuenta dos tazas y una cucharilla.",
     "La segunda taza descansa sobre una carta cerrada.",
     "A las cinco y dos alguien retira la cucharilla.",
     "Gira el plato. En el reverso hay una inicial.",
     "He puesto falta al invitado. Ha venido su letra."),
    ("La factura",
     "Mateo deja la cuenta debajo del azucarero.",
     "Dos servicios de te. Un unico terron de azucar.",
     "La copia del recibo tiene un agujero de chincheta.",
     "La cuenta estaba pagada antes de pedir.",
     "Mira el otro lado del corcho. Alguien guardo la propina.",
     "La casa invita. Estoy averiguando a quien."),
    ("La cita del relojero",
     "Mateo adelanta el reloj del salon.",
     "El minutero gana cinco minutos. El agua sigue fria.",
     "La campanilla de la puerta cuelga de la misma cuerda.",
     "A cada campanada, el portero abre la puerta.",
     "Haz sonar la sexta. El portero trae una silla.",
     "Seis visitas en una hora. Todas del mismo mueble."),
    ("La lista de invitados",
     "Mateo repasa la lista con un lapiz.",
     "Hay dos columnas. Una de nombres y otra de excusas.",
     "Un pliegue oculta la cabecera de cada columna.",
     "Ayer solo estaba escrita la segunda.",
     "Dobla la lista al reves. Aparece un tercer comensal.",
     "He sentado a Disculpe junto a Llegare Tarde."),
    ("El mantel",
     "Mateo extiende el mantel de los domingos.",
     "Hay seis iniciales bordadas. Dos son iguales.",
     "Un hilo azul une dos esquinas de la misma servilleta.",
     "La ultima puntada es anterior a la primera mancha.",
     "Pon la tela a contraluz. Una inicial es un remiendo.",
     "He zurcido el arbol genealogico. Sobraba un primo."),
    ("La hora del pan",
     "Mateo cuelga el cartel de abierto y sale a por pan.",
     "El parte del dia dice abierto. Hay una llave en la mesa.",
     "El cartel depende del horario. La puerta depende de la llave.",
     "El horno abre diez minutos antes que el taller.",
     "Observa el reflejo. La puerta esta entornada.",
     "He anotado una barra como unidad de tiempo."),
    ("El hueco del retrato",
     "Mateo descuelga el retrato del comedor.",
     "Se ven dos clavos y una marca rectangular.",
     "El cordel del retrato llega hasta la campanilla.",
     "Al levantar el marco, alguien ha llamado a la puerta.",
     "Baja el marco. El visitante vuelve a llamar.",
     "Por fin ha venido alguien. Es preciso volver a colgarlo."),
)
HILOS = ("Cotejar las copias", "Seguir el enlace", "Ordenar las horas",
         "Ensayar una alternativa", "Leer a quien archivo", "Observar el taller")


def marca(i):
    letra, color, nombre, _ = TINTAS[i]
    return f"[{letra}] {nombre} / {color}"


def linea_color(i):
    return ("echo ${t42_esc:string}[1m${t42_esc:string}[" + str(TINTAS[i][3])
            + "m" + marca(i) + "${t42_esc:string}[0m")


def leyenda():
    return ["set t42_esc:hex 1b ||", "echo", "echo Cuatro oficios"] + [
        linea_color(i) for i in range(4)] + ["echo Dos voces del relato",
        linea_color(4), linea_color(5), "clear t42_esc ||",
        "prompt Pulsa una tecla para revisar tus preferencias ||"]


def avance(dia, hilo):
    return 1 + (hilo + dia // len(ESCENAS)) % (len(ESCENAS) - 1)


def pagina(dia, escena, hilo):
    # Apply ANSI styling only to echo output. Do not change the caller's palette.
    titulo, *frases = ESCENAS[escena]
    lineas = ["set t42_esc:hex 1b ||", "echo", f"echo t42 / Hoja {dia} - {titulo}"]
    if hilo >= 0:
        salto = avance(dia-1, hilo)
        anterior = ESCENAS[(escena-salto) % len(ESCENAS)]
        lineas += ["echo Hilo elegido: " + HILOS[hilo],
                   "echo Del folio anterior: " + anterior[0],
                   "echo ... " + anterior[1 + ORDEN.index(hilo)]]
    # Reopen the next scene in the chosen voice and preserve the last clue.
    orden = (hilo,) + tuple(i for i in ORDEN if i != hilo) if hilo >= 0 else ORDEN
    for i in orden:
        frase = frases[ORDEN.index(i)]
        lineas.append(linea_color(i))
        lineas.append("echo ... " + frase)
    lineas += ["clear t42_esc ||", "prompt Pulsa una tecla para continuar ||"]
    return lineas


def relato(db, equipo, op, listo):
    # Store one shared bookmark per team. A retry cannot advance it twice.
    db.execute("INSERT OR IGNORE INTO relatos(equipo) VALUES(?)", (equipo,))
    dia, escena, hilo = db.execute(
        "SELECT dia,escena,hilo FROM relatos WHERE equipo=?", (equipo,)).fetchone()
    if listo and op in {f"hoja{dia}_{i}" for i in ORDEN}:
        hilo = int(op[-1])
        # The choice determines the next anecdote. Defer repeats of this page.
        salto = avance(dia, hilo)
        escena = (escena + salto) % len(ESCENAS)
        dia += 1
        db.execute("UPDATE relatos SET dia=?,escena=?,hilo=? WHERE equipo=?",
                   (dia, escena, hilo, equipo))
    filas = [("", "Lectura comun. Cualquier jugador listo puede elegir el hilo.")]
    if listo:
        filas += [(f"hoja{dia}_{i}", marca(i) + " - " + HILOS[i]) for i in ORDEN]
    filas += [("relato", "Releer la hoja actual"), ("ver", "Regresar al equipo")]
    return f"Seis tintas / Hoja {dia}", filas, pagina(dia, escena, hilo)
