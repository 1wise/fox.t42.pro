# Timestamp: 2026-12-16 | Version: 0.4.0 | Author & Credits: https://www.alawise.es/1-s
"""Public hallway scenes. Every line comes from a closed, ASCII-only script."""
import json
from pathlib import Path

PAPELES = {
    "aparte": {
        "callar": None,
        "fuente": "Puck: Cuantos relojes habeis consultado, sin contar las citas?",
        "orden": "Puck: Que paso primero, la pregunta o las tres respuestas?",
    },
    "nota": {
        "te": "Mateo, 4.3: He dejado el taller abierto. Bajo a por te.",
        "pan": "Mateo, 4.3: He dejado el taller abierto. Bajo a por pan.",
    },
    "acuse": {
        "sello": "Taller de Mateo / CARI / Recibido. Queda anotado.",
        "libro": "Taller de Mateo / CARI / Consta en el libro de hoy.",
    },
}
BASE = dict(aparte="callar", nota="te", acuse="sello")


def cargar(ruta):
    # Model output may select a fixed line, never supply iPXE source.
    if not ruta:
        return BASE.copy()
    valores = json.loads(Path(ruta).read_text(encoding="utf8"))
    if (not isinstance(valores, dict) or valores.keys() != PAPELES.keys()
            or not all(isinstance(v, str) and v in PAPELES[k] for k, v in valores.items())):
        raise ValueError("Invalid prologue choices")
    return valores


def escena(paso, voces):
    if paso == "bloque":
        return "Marzo / Aviso de Guillermo", [
            ("", "En este bloque hay mas alumnos mios que sillas en el aula."),
            ("", "Doy Filosofia para servicios de seguridad, informatica incluida."),
            ("", "La biblioteca de AlaWise es mia. El cafe es de todos."),
            ("", "Avisos NTP, cortes de Wi-Fi, cosas raras con Bluetooth..."),
            ("", "Aqui la primera pregunta es siempre la misma."),
            ("", "De quien es la practica?"),
            ("", "Lo del ordenador de Mateo, del 4.3, va y viene."),
            ("", "Lo raro es que tres vecinos esten de acuerdo. Hasta el minuto."),
            ("", "Busco quien quiera revisar el parte conmigo. No sube nota."),
            ("vecinos", "Escuchar a los vecinos"),
            ("volver", "Volver a la convocatoria")]
    if paso in ("vecinos", "tres", "una"):
        filas = [("", "Ines: Puse las 07:39 porque lo lei en la nota de Guillermo."),
                 ("", "Pau: Yo copie la hora del mensaje de Ines."),
                 ("", "Luz: Pau me dicto el parte. Estaba haciendo cafe."),
                 ("", "Guillermo: Y yo copie la hora impresa en el recibo R17.")]
        if paso == "una":
            filas += [("", "Ines: Profesor, si duda de la hora, por que ordena por hora?"),
                      ("", "Guillermo: Se levanta la clase. Nos quedamos los voluntarios."),
                      ("", PAPELES["nota"][voces["nota"]]),
                      ("", PAPELES["acuse"][voces["acuse"]]),
                      ("", "Guillermo: Mateo llama cari a su ordenador Fedora."),
                      ("volver", "Ofrecerse para la caza")]
        else:
            if paso == "tres":
                filas.append(("", "Guillermo: Anotemos de donde saco cada cual el minuto."))
                aparte = PAPELES["aparte"][voces["aparte"]]
                if aparte:
                    filas.append(("", aparte))
            filas += [("", "Cuantas fuentes independientes hay para esa hora?"),
                      ("tres", "Tres. Cada vecino ha presentado un parte."),
                      ("una", "Una. Los tres partes remiten al mismo recibo."),
                      ("volver", "Volver a la convocatoria")]
        return "El rellano / 4.3", filas
    return None
