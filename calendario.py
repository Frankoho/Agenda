import sqlite3
from pathlib import Path

CARPETA = Path(__file__).parent

def conectar():
    db = sqlite3.connect(CARPETA / "agenda.db")
    db.row_factory = sqlite3.Row
    db.execute("""
    CREATE TABLE IF NOT EXISTS eventos (
        id      INTEGER PRIMARY KEY,
        titulo  TEXT NOT NULL,
        tipo    TEXT NOT NULL CHECK (tipo IN ('turno', 'clase', 'entrega', 'personal')),
        inicio  TEXT NOT NULL,
        fin     TEXT,
        origen  TEXT,
        hecho   INTEGER NOT NULL DEFAULT 0,
        UNIQUE (titulo, inicio)
    )
    """)
    db.execute("""
    CREATE TABLE IF NOT EXISTS usuarios (
        id      INTEGER PRIMARY KEY,
        usuario TEXT NOT NULL UNIQUE,
        clave   TEXT NOT NULL
    )
    """)
    db.execute("""
    CREATE TABLE IF NOT EXISTS celulares (
        direccion TEXT PRIMARY KEY,
        datos     TEXT NOT NULL
    )
    """)
    return db

def agregar(titulo, tipo, inicio, fin=None, origen=None):
    db = conectar()
    try:
        # Las entregas no chocan con nada. Un evento sin hora de fin cuenta solo por su inicio.
        choques = [] if tipo == "entrega" else db.execute(
            """SELECT titulo FROM eventos
               WHERE tipo != 'entrega'
               AND ((inicio < ? AND COALESCE(fin, inicio) > ?) OR inicio = ?)""",
            (fin or inicio, inicio, inicio),
        ).fetchall()
        db.execute(
            "INSERT INTO eventos (titulo, tipo, inicio, fin, origen) VALUES (?, ?, ?, ?, ?)",
            (titulo, tipo, inicio, fin, origen),
        )
        db.commit()
        return [fila["titulo"] for fila in choques]
    finally:
        db.close()

def listar():
    db = conectar()
    try:
        filas = db.execute("SELECT * FROM eventos ORDER BY inicio").fetchall()
        return [dict(fila) for fila in filas]
    finally:
        db.close()
def editar(id, titulo, tipo, inicio, fin=None, origen=None):
    db = conectar()
    try:
        cursor = db.execute(
            "UPDATE eventos SET titulo = ?, tipo = ?, inicio = ?, fin = ?, origen = ? WHERE id = ?",
            (titulo, tipo, inicio, fin, origen, id),
        )
        db.commit()
        return cursor.rowcount
    finally:
        db.close()

def borrar(id):
    db = conectar()
    try:
        cursor = db.execute("DELETE FROM eventos WHERE id = ?", (id,))
        db.commit()
        return cursor.rowcount
    finally:
        db.close()

def marcar(id):
    db = conectar()
    try:
        cursor = db.execute("UPDATE eventos SET hecho = 1 - hecho WHERE id = ?", (id,))
        db.commit()
        return cursor.rowcount
    finally:
        db.close()

def crear_usuario(usuario, clave):
    db = conectar()
    try:
        db.execute("INSERT INTO usuarios (usuario, clave) VALUES (?, ?)", (usuario, clave))
        db.commit()
    finally:
        db.close()

def buscar_usuario(usuario):
    db = conectar()
    try:
        return db.execute("SELECT * FROM usuarios WHERE usuario = ?", (usuario,)).fetchone()
    finally:
        db.close()

def guardar_celular(direccion, datos):
    db = conectar()
    try:
        db.execute("INSERT OR REPLACE INTO celulares (direccion, datos) VALUES (?, ?)", (direccion, datos))
        db.commit()
    finally:
        db.close()

def quitar_celular(direccion):
    db = conectar()
    try:
        db.execute("DELETE FROM celulares WHERE direccion = ?", (direccion,))
        db.commit()
    finally:
        db.close()
