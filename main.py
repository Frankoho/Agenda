import json
import secrets
import sqlite3
import time
from datetime import date, datetime, timedelta
from typing import Literal, Optional

from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from starlette.middleware.sessions import SessionMiddleware

import calendario
import claves

def leer_secreto():
    """La clave que firma las sesiones. Se crea sola la primera vez y no va a Git."""
    ruta = calendario.CARPETA / "secreto.txt"
    if not ruta.exists():
        ruta.write_text(secrets.token_hex(32))
    return ruta.read_text().strip()

app = FastAPI(title="Mi agenda")
app.add_middleware(SessionMiddleware, secret_key=leer_secreto())
app.mount("/publico", StaticFiles(directory=calendario.CARPETA / "publico"))

class Evento(BaseModel):
    titulo: str
    tipo: Literal["turno", "clase", "entrega", "personal"]
    inicio: datetime
    fin: Optional[datetime] = None
    origen: Optional[str] = None
    repetir_hasta: Optional[date] = None

def texto(fecha):
    return fecha.strftime("%Y-%m-%d %H:%M") if fecha else None

@app.get("/", include_in_schema=False)
def pantalla(request: Request):
    if "usuario" not in request.session:
        return RedirectResponse("/entrar")
    return FileResponse(calendario.CARPETA / "index.html", headers={"Cache-Control": "no-cache"})

# El portero: solo deja pasar a quien ya entró
def exigir_entrada(request: Request):
    if "usuario" not in request.session:
        raise HTTPException(401, "Tienes que entrar primero")

@app.get("/eventos", dependencies=[Depends(exigir_entrada)])
def ver_eventos():
    return calendario.listar()

def validar(e: Evento):
    if e.tipo in ("turno", "clase") and e.fin is None:
        raise HTTPException(422, "Los turnos y las clases necesitan hora de fin")
    if e.fin and e.fin <= e.inicio:
        raise HTTPException(422, "El fin debe ser después del inicio")
    if e.repetir_hasta and e.repetir_hasta < e.inicio.date():
        raise HTTPException(422, "La fecha final debe ser después del inicio")

@app.post("/eventos", status_code=201, dependencies=[Depends(exigir_entrada)])
def crear_evento(e: Evento):
    validar(e)
    # Punto de partida
    inicio = e.inicio
    fin = e.fin
    hasta = e.repetir_hasta or e.inicio.date()
    creados = 0
    choques = []

    # Una vuelta por cada semana
    while inicio.date() <= hasta:
        try:
            choques += calendario.agregar(e.titulo, e.tipo, texto(inicio), texto(fin), e.origen)
            creados += 1
        except sqlite3.IntegrityError:
            pass
        inicio = inicio + timedelta(days=7)
        if fin:
            fin = fin + timedelta(days=7)

    # Respuesta final
    if creados == 0:
        raise HTTPException(409, "Ese evento ya está guardado")
    mensaje = f"Eventos guardados: {creados}"
    if choques:
        mensaje += ". Ojo: se cruza con " + ", ".join(sorted(set(choques)))
    return {"mensaje": mensaje, "choques": choques}

@app.put("/eventos/{id}", dependencies=[Depends(exigir_entrada)])
def editar_evento(id: int, e: Evento):
    validar(e)
    try:
        cambiados = calendario.editar(id, e.titulo, e.tipo, texto(e.inicio), texto(e.fin), e.origen)
    except sqlite3.IntegrityError:
        raise HTTPException(409, "Ya hay otro evento igual a esa hora")
    if cambiados == 0:
        raise HTTPException(404, "Ese evento no existe")
    return {"mensaje": "Cambios guardados", "choques": []}

@app.delete("/eventos/{id}", dependencies=[Depends(exigir_entrada)])
def borrar_evento(id: int):
    if calendario.borrar(id) == 0:
        raise HTTPException(404, "Ese evento no existe")
    return {"mensaje": "Borrado"}

@app.put("/eventos/{id}/hecho", dependencies=[Depends(exigir_entrada)])
def marcar_evento(id: int):
    if calendario.marcar(id) == 0:
        raise HTTPException(404, "Ese evento no existe")
    return {"mensaje": "Actualizado"}



class Entrada(BaseModel):
    usuario: str
    clave: str

@app.get("/entrar", include_in_schema=False)
def pantalla_entrar():
    return FileResponse(calendario.CARPETA / "entrar.html", headers={"Cache-Control": "no-cache"})

INTENTOS = 5
ESPERA = 60  # segundos
fallos = []

def demasiados_fallos():
    ahora = time.time()
    fallos[:] = [f for f in fallos if ahora - f < ESPERA]
    return len(fallos) >= INTENTOS

@app.post("/entrar")
def entrar(datos: Entrada, request: Request):
    if demasiados_fallos():
        raise HTTPException(429, "Demasiados intentos. Espera un minuto.")
    encontrado = calendario.buscar_usuario(datos.usuario)
    if encontrado is None or not claves.revisar(datos.clave, encontrado["clave"]):
        fallos.append(time.time())
        raise HTTPException(401, "Usuario o contraseña incorrectos")
    fallos.clear()
    request.session["usuario"] = encontrado["usuario"]
    return {"mensaje": "Bienvenido"}


@app.post("/salir")
def salir(request: Request):
    request.session.clear()
    return {"mensaje": "Hasta luego"}

# ---- Avisos al celular (los manda avisar.py) ----
class Celular(BaseModel):
    endpoint: str = Field(pattern="^https://", max_length=1000)
    keys: dict[str, str] = {}

@app.get("/sw.js", include_in_schema=False)
def segundo_plano():
    return FileResponse(calendario.CARPETA / "publico" / "sw.js", headers={"Cache-Control": "no-cache"})

@app.get("/avisos", dependencies=[Depends(exigir_entrada)])
def llave_avisos():
    ruta = calendario.CARPETA / "llaves_avisos.json"
    if not ruta.exists():
        raise HTTPException(503, "Los avisos todavía no están listos en el servidor")
    return {"publica": json.loads(ruta.read_text())["publica"]}

@app.post("/avisos", dependencies=[Depends(exigir_entrada)])
def activar_avisos(c: Celular):
    calendario.guardar_celular(c.endpoint, json.dumps({"endpoint": c.endpoint, "keys": c.keys}))
    return {"mensaje": "Avisos activados"}

@app.delete("/avisos", dependencies=[Depends(exigir_entrada)])
def apagar_avisos(c: Celular):
    calendario.quitar_celular(c.endpoint)
    return {"mensaje": "Avisos apagados"}
