#!/usr/bin/env python3
# Timestamp: 2026-12-16 | Version: 0.4.0 | Author & Credits: https://www.alawise.es/1-s
"""t42 iPXE lobby and first narrative checkpoint."""
import argparse
import json
from contextlib import closing
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import os
import re
import secrets
import sqlite3
import time
from urllib.parse import parse_qs

if __package__:
    from . import rellano, tintas, zorro
else:
    import rellano, tintas, zorro

ROLES = {
    2: ["I [D] Verde + [S] Amarillo", "II [M] Azul + [P] Rojo"],
    4: [tintas.marca(i) for i in range(4)],
}
CRONISTAS = ["t42", "Gemini", "Claude", "Meta Llama", "Grok"]
# Preserve stored seat numbers while keeping the cast off the public menu.
ANGELES = ["Puck", "Puck", "Confucio", "Puck", "Cyrano"]
GUIAS = (0, 2, 4)
AVISOS = {
    "ocupado": "Plaza ocupada. Elige otra.",
    "error": "Codigo incorrecto o equipo caducado.",
    "lleno": "Equipo completo.",
    "espera": "Cada participante debe elegir plaza y confirmar.",
    "sector": "Elige una plaza antes de confirmar.",
    "pista": "Guillermo pregunta: que campo identifica el acuse R17?",
    "ok": "Preferencia guardada.",
}


def inicializar(ruta):
    with closing(sqlite3.connect(ruta)) as db:
        db.executescript("""
        CREATE TABLE IF NOT EXISTS equipos(
            codigo TEXT PRIMARY KEY, cupo INTEGER, lider TEXT,
            cronista INTEGER DEFAULT 0, fase INTEGER DEFAULT 0,
            actividad INTEGER
        );
        CREATE TABLE IF NOT EXISTS usuarios(
            sid TEXT PRIMARY KEY, equipo TEXT REFERENCES equipos(codigo)
            ON DELETE CASCADE, plaza INTEGER, listo INTEGER DEFAULT 0,
            angel INTEGER DEFAULT 0, actividad INTEGER,
            UNIQUE(equipo, plaza)
        );
        CREATE TABLE IF NOT EXISTS zorros(
            sid TEXT PRIMARY KEY REFERENCES usuarios(sid) ON DELETE CASCADE,
            estado TEXT NOT NULL, actividad INTEGER NOT NULL
        );
        CREATE TABLE IF NOT EXISTS relatos(
            equipo TEXT PRIMARY KEY REFERENCES equipos(codigo) ON DELETE CASCADE,
            dia INTEGER DEFAULT 1, escena INTEGER DEFAULT 0, hilo INTEGER DEFAULT -1
        );
        -- Keep the old schema valid for existing 0.1.1 teams.
        CREATE TABLE IF NOT EXISTS expedientes(
            equipo TEXT PRIMARY KEY REFERENCES equipos(codigo) ON DELETE CASCADE,
            partida TEXT UNIQUE NOT NULL
        );
        """)


def pantalla(sid, titulo, filas, intro=()):
    # Only server-defined strings go into executable iPXE source.
    lineas = ["#!ipxe", "# Timestamp: 2026-12-16 | Version: 0.4.0 | Author & Credits: https://www.alawise.es/1-s",
              f"set t42_sid {sid}", *intro, "menu t42 / " + titulo]
    n_mov = 0
    for clave, texto in filas + [("volver", "Volver a AUX/PXE")]:
        # Direct movement keys work on the serial console as well as in a VM.
        if re.fullmatch(r"z[0-9]+_m[a-h][1-8]", clave):
            n_mov += 1
            lineas.append(f"item --key {n_mov} {clave} [{n_mov}] {texto}")
        else:
            lineas.append(f"item {clave or '--gap'} {texto}")
    lineas.extend([
        "choose t42_op || exit 0",
        "iseq ${t42_op} volver && exit 0 ||",
        "params || goto fallo",
        f"param sid {sid} || goto fallo",
        "param op ${t42_op} || goto fallo",
        "iseq ${t42_op} unir || goto enviar",
        "echo Codigo de equipo (8 caracteres)",
        "clear t42_cod ||",
        "read t42_cod || goto cancelar",
        "isset ${t42_cod} || goto cancelar",
        "param codigo ${t42_cod} || goto fallo",
        "clear t42_cod ||",
        ":enviar",
        "chain --autofree --replace t42.ipxe##params || goto fallo",
        "exit 0",
        ":cancelar",
        "params --delete ||",
        "exit 0",
        ":fallo",
        "echo t42: comprueba red y soporte PARAM_CMD.",
        "prompt Pulsa una tecla para volver ||",
        "exit 1",
    ])
    return "\n".join(lineas) + "\n"


def origen_web(valor):
    # iPXE interprets URLs as script text. Accept only a configured origin.
    if not re.fullmatch(r"(?:https://[A-Za-z0-9.-]+|http://127[.]0[.](?:10|0)[.]1)(?::[0-9]{1,5})?", valor):
        raise argparse.ArgumentTypeError("Use an HTTPS origin without a path or local http://127.0.10.1:port")
    return valor


def ficha(db, equipo, origen):
    # A public story identifier must never double as a lobby credential.
    db.execute("INSERT INTO expedientes(equipo,partida) VALUES(?,?) ON CONFLICT(equipo) DO NOTHING",
               (equipo, secrets.token_hex(16)))
    partida = db.execute("SELECT partida FROM expedientes WHERE equipo=?", (equipo,)).fetchone()[0]
    return f"""#!ipxe
# Timestamp: 2026-12-16 | Version: 0.4.0 | Author & Credits: https://www.alawise.es/1-s
chain --autofree --replace {origen}/t42.ipxe?step=acuse_r17&session={partida} || goto fallo
exit 0
:fallo
echo No se pudo cargar la ficha T-02. Vuelve al equipo desde AUX.
prompt Pulsa una tecla ||
exit 1
"""


def guardar(db, sid, estado, ahora):
    db.execute("""INSERT INTO zorros(sid,estado,actividad) VALUES(?,?,?)
        ON CONFLICT(sid) DO UPDATE SET estado=excluded.estado,actividad=excluded.actividad""",
        (sid, json.dumps(estado, separators=(",", ":")), ahora))


def revisar_preseleccion(db, sid, estado, op, ahora, angel, voces):
    # Keep executable iPXE labels separate from all player-supplied data.
    prefijo = f"z{estado['rev']}_"
    etapa = estado["etapa"]
    if etapa == "entrada":
        if op.startswith(prefijo):
            escena = rellano.escena(op[len(prefijo):], voces)
            if escena:
                estado["rev"] += 1
                guardar(db, sid, estado, ahora)
                titulo, filas = escena
                return pantalla(sid, titulo, [
                    (f"z{estado['rev']}_{k}" if k else "", v) for k, v in filas]
                    + [("cerrar", "Cerrar sesion y borrar ficha")])
        if op == prefijo+"angel":
            return pantalla(sid, "Angelito de ensayo", [
                (prefijo+"a"+str(i), nombre) for i, nombre in enumerate(ANGELES) if i in GUIAS])
        if op in {prefijo+"a"+str(i) for i in GUIAS}:
            angel = int(op[-1])
            db.execute("UPDATE usuarios SET angel=? WHERE sid=?", (angel, sid))
    vista = zorro.elegir_operacion(estado, op, ANGELES[angel])
    guardar(db, sid, estado, ahora)
    if vista:
        titulo, filas = vista
        intro = tintas.pagina(1, 0, -1) if op == prefijo+"tintas" and estado["etapa"] == "entrada" else ()
        if etapa == "tablero" and estado["etapa"] == "revision":
            intro = ["echo Puck: Alto. Se suspende la caza.",
                     "echo " + rellano.PAPELES["nota"][voces["nota"]],
                     "echo " + rellano.PAPELES["acuse"][voces["acuse"]], *tintas.leyenda()]
        return pantalla(sid, titulo, [
            (f"z{estado['rev']}_{k}" if k else "", v) for k, v in filas] + [("cerrar", "Cerrar sesion y borrar ficha")], intro)
    return None


def perfiles_sala(db, equipo):
    return {fila["sid"]: json.loads(fila["estado"])
            for fila in db.execute("""SELECT usuarios.sid,estado FROM usuarios
                JOIN zorros USING(sid) WHERE equipo=?""", (equipo,))}


def procesar(db, sid, op, codigo="", origen="", voces=None):
    ahora = int(time.time())
    # Serialize membership, last-seat races and shared story transitions.
    db.execute("BEGIN IMMEDIATE")
    db.execute("DELETE FROM equipos WHERE actividad < ?", (ahora - 21600,))
    db.execute("DELETE FROM usuarios WHERE equipo IS NULL AND actividad < ?", (ahora - 900,))
    db.execute("DELETE FROM zorros WHERE actividad < ?", (ahora - 900,))
    usr = db.execute("SELECT * FROM usuarios WHERE sid=?", (sid,)).fetchone()
    aviso = ""
    if usr is None:
        sid = secrets.token_hex(24)
        db.execute("INSERT INTO usuarios(sid,actividad) VALUES(?,?)", (sid, ahora))
        op = "inicio"
    equipo = usr["equipo"] if usr else None
    db.execute("UPDATE usuarios SET actividad=? WHERE sid=?", (ahora, sid))
    registro = db.execute("SELECT estado FROM zorros WHERE sid=?", (sid,)).fetchone()
    estado = json.loads(registro[0]) if registro else zorro.nueva()
    if equipo and not registro:
        # Existing teams and returning players retain their seats without a profile.
        estado.update(etapa="equipos")
    if not equipo and op == "cerrar":
        db.execute("DELETE FROM usuarios WHERE sid=?", (sid,))
        return pantalla(sid, "Sesion cerrada", [("inicio", "Nueva partida")])
    if estado["etapa"] != "equipos":
        menu = revisar_preseleccion(db, sid, estado, op, ahora, usr["angel"] if usr else 0, voces or rellano.BASE)
        if menu:
            return menu
    if op == "olvidar":
        zorro.olvidar(estado)
    if op == "editar" or op in {f"pref{m}" for m in range(16)}:
        if op != "editar":
            estado["elegidos"] = int(op[4:])
        guardar(db, sid, estado, ahora)
        mascara = estado["elegidos"]
        return pantalla(sid, "Preferencias privadas", [
            (f"pref{mascara ^ (1 << i)}", ("[x] " if mascara & (1 << i) else "[ ] ") + tintas.marca(i))
            for i in range(4)] + [("olvidar", "Olvidar todas"), ("ver", "Volver")])
    guardar(db, sid, estado, ahora)
    if not equipo:
        if op in ("duo", "cuatro"):
            equipo = secrets.token_hex(4).upper()
            db.execute("INSERT INTO equipos(codigo,cupo,lider,actividad) VALUES(?,?,?,?)",
                       (equipo, 2 if op == "duo" else 4, sid, ahora))
        elif op == "unir":
            candidato = db.execute("SELECT * FROM equipos WHERE codigo=?", (codigo.upper(),)).fetchone()
            if not candidato:
                aviso = "error"
            elif db.execute("SELECT count(*) FROM usuarios WHERE equipo=?",
                            (candidato["codigo"],)).fetchone()[0] >= candidato["cupo"]:
                aviso = "lleno"
            else:
                equipo = candidato["codigo"]
        if not equipo:
            filas = [("", AVISOS[aviso])] if aviso else []
            return pantalla(sid, "2/2 - Formar equipo", filas + [
                ("", "Alias: " + zorro.NOMBRES[estado["nombre"]]),
                ("", "Se comparten alias, plaza y disponibilidad. El perfil es privado."),
                ("", "Puedes comenzar a solas y recibir comodines mas tarde."),
                ("editar", "Preferencias: " + zorro.rotulo(estado["elegidos"])),
                ("olvidar", "Olvidar preferencias"),
                ("duo", "Crear duo / dos sectores"), ("cuatro", "Crear cuarteto / cuatro oficios"),
                ("unir", "Entrar con codigo"), ("cerrar", "Cerrar mi sesion")])
        db.execute("UPDATE usuarios SET equipo=? WHERE sid=?", (equipo, sid))
        op = "ver"

    db.execute("UPDATE equipos SET actividad=? WHERE codigo=?", (ahora, equipo))
    grupo = db.execute("SELECT * FROM equipos WHERE codigo=?", (equipo,)).fetchone()
    lider = grupo["lider"] == sid
    roles = ROLES[grupo["cupo"]]
    fase = grupo["fase"]
    if op == "relato" or op.startswith("hoja"):
        return pantalla(sid, *tintas.relato(db, equipo, op, usr["listo"]))
    if op == "ficha" and origen and fase == 3 and usr["listo"]:
        return ficha(db, equipo, origen)
    if op == "salir":
        db.execute("DELETE FROM usuarios WHERE sid=?", (sid,))
        nuevo = db.execute("SELECT sid FROM usuarios WHERE equipo=? ORDER BY rowid LIMIT 1",
                           (equipo,)).fetchone()
        if not nuevo:
            db.execute("DELETE FROM equipos WHERE codigo=?", (equipo,))
        elif lider:
            db.execute("UPDATE equipos SET lider=? WHERE codigo=?", (nuevo[0], equipo))
        return pantalla(sid, "Has salido del equipo", [("inicio", "Volver al vestibulo")])

    if op in ("cronista", "angel") and (op == "angel" or lider):
        opciones = CRONISTAS if op == "cronista" else ANGELES
        return pantalla(sid, op, [(op + str(i), nombre) for i, nombre in enumerate(opciones) if op == "cronista" or i in GUIAS]
                        + [("ver", "Volver al equipo")])
    if lider and re.fullmatch("cronista[0-4]", op):
        db.execute("UPDATE equipos SET cronista=? WHERE codigo=?", (int(op[-1]), equipo))
        aviso = "ok"
    if re.fullmatch("angel[024]", op):
        db.execute("UPDATE usuarios SET angel=? WHERE sid=?", (int(op[-1]), sid))
        aviso = "ok"
    if op in [f"rol{i}" for i in range(len(roles))]:
        try:
            db.execute("UPDATE usuarios SET plaza=?, listo=0 WHERE sid=? AND plaza IS NOT ?",
                       (int(op[-1]), sid, int(op[-1])))
        except sqlite3.IntegrityError:
            aviso = "ocupado"
    if op == "listo":
        if usr["plaza"] is None:
            aviso = "sector"
        else:
            db.execute("UPDATE usuarios SET listo=1 WHERE sid=?", (sid,))
    miembros = db.execute("SELECT * FROM usuarios WHERE equipo=? ORDER BY rowid", (equipo,)).fetchall()
    actual = next(u for u in miembros if u["sid"] == sid)
    if op == "iniciar" and lider and fase == 0:
        if all(u["listo"] for u in miembros):
            fase = 1
        else:
            aviso = "espera"
    if fase and actual["listo"] and op in ("iniciar", "caso", "mirar", "b17", "p22"):
        if fase == 1 and op == "mirar":
            fase = 2
        elif fase == 2 and op == "b17":
            fase = 3
        elif fase == 2 and op == "p22":
            aviso = "pista"
        db.execute("UPDATE equipos SET fase=? WHERE codigo=?", (fase, equipo))
        if fase == 1:
            filas = [("", "07:39  R17 recibido. Documento B17. Campo: pie."),
                     ("", "Pendientes / Manana, antes de abrir, cierra la de arriba."),
                     ("mirar", "Volver a mirar")]
        elif fase == 2:
            filas = [("", "07:36  B17  Borrador: Manana, antes de abrir..."),
                     ("", "07:39  R17  Recibido: B17, campo pie."),
                     ("", "07:42  P22  Publicacion: El lunes, antes de abrir..."),
                     ("", "Que recibio la instalacion a las 07:39?"),
                     ("p22", "La fotografia publicada P22"), ("b17", "El pie del borrador B17")]
        else:
            filas = [("", "Pagina recuperada: la de arriba."),
                     ("", "Guillermo: recibir no significa leer.")]
            if origen:
                filas.append(("ficha", "Pedir acuse R17 y continuar con las recetas AUX de Ei"))
            else:
                filas.append(("", "Fin del ensayo local. Enlace a Ei desactivado."))
        if aviso:
            filas.insert(0, ("", AVISOS[aviso]))
        return pantalla(sid, "La pasarela", filas + [("caso", "Actualizar"), ("ver", "Equipo")])

    plazas = {u["plaza"]: u for u in miembros}
    filas = [("", AVISOS[aviso])] if aviso else []
    fichas = perfiles_sala(db, equipo)
    propuesta = zorro.proponer(miembros, {k: v["elegidos"] for k, v in fichas.items()}, len(roles))
    if len(roles) == 2:
        filas.append(("", "I Data + Systems / II Monitor + Penetration"))
    for i, rol in enumerate(roles):
        u = plazas.get(i)
        estado = "Sugerida para ti" if propuesta.get(sid) == i else "Libre"
        if u:
            alias = zorro.NOMBRES[fichas[u["sid"]]["nombre"]] if u["sid"] in fichas else "Participante"
            estado = "Tu plaza" if u["sid"] == sid else "Ocupada / "+alias
            if u["listo"]:
                estado += " / listo"
        filas.append((f"rol{i}" if not u else "", f"{rol} - {estado}"))
    cronista = db.execute("SELECT cronista FROM equipos WHERE codigo=?", (equipo,)).fetchone()[0]
    filas.extend([("cronista" if lider else "", "Cronista: " + CRONISTAS[cronista]),
                  ("angel", "Mi angelito: " + ANGELES[actual["angel"]]),
                  ("listo", "Confirmar disponibilidad"), ("ver", "Actualizar equipo"),
                  ("editar", "Ver, cambiar u olvidar preferencias"),
                  ("relato", "Historia en seis colores")])
    if fase:
        filas.append(("caso" if actual["listo"] else "", "Continuar caso B17" if actual["listo"] else "Confirma tu plaza para entrar"))
    elif lider:
        filas.append(("iniciar", "Iniciar caso B17 con los presentes"))
    filas.append(("salir", "Dejar equipo y liberar plaza"))
    return pantalla(sid, f"Equipo {equipo} ({len(miembros)}/{len(roles)})", filas)


class Pasarela(BaseHTTPRequestHandler):
    # Only the local launcher may configure the second service.
    origen = ""
    voces = rellano.BASE

    def log_message(self, formato, *args):
        # Never copy client addresses, request lines or player actions to stderr.
        return

    def responder(self, sid="", op="inicio", codigo=""):
        if self.path not in ("/t42.ipxe", "/labyrinth.ipxe"):
            return self.send_error(404)
        with closing(sqlite3.connect(self.server.ruta)) as db:
            db.row_factory = sqlite3.Row
            db.execute("PRAGMA foreign_keys=ON")
            with db:
                guion = procesar(db, sid, op, codigo, self.origen, self.voces)
                if self.command == "GET":
                    # Restore the seat on return from the parent AUX menu.
                    guion = guion.replace("set t42_sid ", """isset ${t42_sid} || goto nuevo
params || goto fallo
param sid ${t42_sid} || goto fallo
param op ver || goto fallo
chain --replace --autofree t42.ipxe##params || goto fallo
:nuevo
set t42_sid """, 1)
                cuerpo = guion.encode("ascii")
        self.send_response(200)
        self.send_header("Content-Type", "text/plain")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(cuerpo)))
        self.end_headers()
        self.wfile.write(cuerpo)

    def do_GET(self):
        self.responder()

    def do_POST(self):
        self.connection.settimeout(5)
        try:
            largo = int(self.headers.get("Content-Length", "0"))
            if not 0 < largo <= 512:
                raise ValueError
            datos = parse_qs(self.rfile.read(largo).decode("ascii"), strict_parsing=True,
                             max_num_fields=3)
            if set(datos) - {"sid", "op", "codigo"} or any(len(v) != 1 for v in datos.values()):
                raise ValueError
            self.responder(datos["sid"][0], datos["op"][0], datos.get("codigo", [""])[0])
        except (ValueError, KeyError, TimeoutError):
            self.send_error(400)


if __name__ == "__main__":
    os.umask(0o077)
    parser = argparse.ArgumentParser()
    parser.add_argument("--host", choices=("127.0.10.1", "127.0.0.1"), default="127.0.10.1")
    parser.add_argument("--port", type=int, default=8042)
    parser.add_argument("--db", default="t42.sqlite3")
    parser.add_argument("--web-origin", type=origen_web, help="Enable the optional Ei handoff")
    parser.add_argument("--voces", help="Optional local JSON with three approved cue IDs")
    args = parser.parse_args()
    Pasarela.voces = rellano.cargar(args.voces)
    Pasarela.origen = args.web_origin or ""
    inicializar(args.db)
    with ThreadingHTTPServer((args.host, args.port), Pasarela) as servidor:
        servidor.ruta = args.db
        servidor.serve_forever()
