"""Manda al celular los avisos de entregas. Lo corre GitHub cada mañana.

Baja la base de datos del servidor, mira qué entregas pendientes faltan
7 días, 2 días o son hoy, y manda una notificación.

El repositorio es público y sus registros también: aquí nunca se imprime
el título de una entrega ni los datos de un celular.
"""
import json
import os
import sqlite3
import sys
from datetime import datetime
from zoneinfo import ZoneInfo

import requests
from cryptography.hazmat.primitives import serialization
from py_vapid import Vapid, b64urlencode
from pywebpush import WebPushException, webpush

USUARIO = os.environ["USUARIO"]
SERVIDOR = os.environ.get("SERVIDOR", "https://www.pythonanywhere.com")
CARPETA = f"{SERVIDOR}/api/v0/user/{USUARIO}/files/path/home/{USUARIO}/agenda/"
PERMISO = {"Authorization": f"Token {os.environ['TOKEN']}"}
CUANDO = {0: "Hoy", 2: "En 2 días", 7: "En 7 días"}

def bajar(nombre):
    r = requests.get(CARPETA + nombre, headers=PERMISO, timeout=60)
    if r.status_code == 404:
        return None
    r.raise_for_status()
    return r.content

def leer_llaves():
    """Las llaves que identifican a la app ante el celular. Se crean una sola vez."""
    guardadas = bajar("llaves_avisos.json")
    if guardadas:
        return json.loads(guardadas)
    v = Vapid()
    v.generate_keys()
    privada = v.private_key.private_numbers().private_value.to_bytes(32, "big")
    publica = v.public_key.public_bytes(
        serialization.Encoding.X962, serialization.PublicFormat.UncompressedPoint)
    llaves = {"privada": b64urlencode(privada), "publica": b64urlencode(publica)}
    r = requests.post(CARPETA + "llaves_avisos.json", headers=PERMISO, timeout=60,
                      files={"content": json.dumps(llaves).encode()})
    r.raise_for_status()
    print("Llaves creadas.")
    return llaves

def buscar_entregas(db, hoy):
    """Textos de las entregas pendientes que toca avisar hoy."""
    avisos = []
    filas = db.execute(
        "SELECT titulo, inicio FROM eventos WHERE tipo = 'entrega' AND hecho = 0 ORDER BY inicio")
    for titulo, inicio in filas:
        fecha = datetime.strptime(inicio, "%Y-%m-%d %H:%M")
        faltan = (fecha.date() - hoy).days
        if faltan in CUANDO:
            avisos.append(f"{CUANDO[faltan]}: {titulo} ({fecha:%H:%M})")
    return avisos

def main():
    llaves = leer_llaves()
    contenido = bajar("agenda.db")
    if contenido is None:
        sys.exit("No encontré agenda.db en el servidor.")
    with open("copia.db", "wb") as f:
        f.write(contenido)
    db = sqlite3.connect("copia.db")
    try:
        celulares = [json.loads(fila[0]) for fila in db.execute("SELECT datos FROM celulares")]
    except sqlite3.OperationalError:
        celulares = []   # todavía nadie activó los avisos
    avisos = buscar_entregas(db, datetime.now(ZoneInfo("America/Bogota")).date())
    db.close()

    if avisos:
        mensaje = {"titulo": "Entregas pendientes", "texto": "\n".join(avisos)}
    elif os.environ.get("PRUEBA") == "si":
        mensaje = {"titulo": "¡Los avisos funcionan!", "texto": "El elefante no se olvida de nada."}
    else:
        print("Hoy no hay nada que avisar.")
        return

    enviados = fallos = 0
    for celular in celulares:
        try:
            webpush(celular, json.dumps(mensaje), vapid_private_key=llaves["privada"],
                    vapid_claims={"sub": f"https://{USUARIO.lower()}.pythonanywhere.com"},
                    ttl=12 * 3600, timeout=30)
            enviados += 1
        except WebPushException as e:
            codigo = e.response.status_code if e.response is not None else "sin respuesta"
            if codigo in (404, 410):
                print("Un celular ya no tiene los avisos activos.")
            else:
                fallos += 1
                print("No se pudo enviar. Código:", codigo)
    print("Celulares registrados:", len(celulares), "- avisos enviados:", enviados)
    if fallos:
        sys.exit(1)

if __name__ == "__main__":
    main()
