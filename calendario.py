import sqlite3

def conectar():
    db = sqlite3.connect("agenda.db")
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
    return db

def agregar(titulo, tipo, inicio, fin=None, origen=None):
    db = conectar()
    try:
        choques = db.execute(
            "SELECT titulo FROM eventos WHERE inicio < ? AND fin > ?",
            (fin, inicio),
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
