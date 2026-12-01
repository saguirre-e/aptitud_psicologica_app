"""Acceso a la base del CePSO (SQLite): evaluaciones, seguimientos y eventos."""
import os
import shutil
import sqlite3
from datetime import date, datetime, timedelta

from config.settings import BACKUP_DIR, PSICO_DB
from utils.log import log

RETENCION_BACKUP_DIAS = 30

ESTADOS = ("PENDIENTE", "AUSENTE", "CERRADA", "DESCARTADA", "ELIMINADA")
ETIQUETA_ESTADO = {"PENDIENTE": "Pendiente", "AUSENTE": "Ausente",
                   "CERRADA": "Cerrada", "DESCARTADA": "Descartada",
                   "ELIMINADA": "Eliminada"}

ESQUEMA = """
CREATE TABLE IF NOT EXISTS evaluaciones (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    sobre TEXT, dni TEXT, apellido_nombre TEXT, fecha_nacimiento TEXT, edad TEXT,
    gerencia TEXT, zona TEXT, organizacion TEXT, puesto TEXT, mes_snapshot TEXT,
    fecha_entrevista TEXT NOT NULL,
    evaluador TEXT, matricula TEXT, usuario_windows TEXT,
    estado TEXT NOT NULL DEFAULT 'PENDIENTE',
    indicaciones TEXT, observaciones TEXT, observ_confidenciales TEXT,
    cerrado_en TEXT, creado_en TEXT NOT NULL,
    rectifica_a INTEGER, estado_previo TEXT,
    elim_motivo TEXT, elim_en TEXT
);
CREATE TABLE IF NOT EXISTS evaluacion_solicitadas (
    evaluacion_id INTEGER NOT NULL,
    habilitacion TEXT NOT NULL,
    PRIMARY KEY (evaluacion_id, habilitacion)
);
CREATE TABLE IF NOT EXISTS evaluacion_resultados (
    evaluacion_id INTEGER NOT NULL,
    nodo TEXT NOT NULL,
    letra TEXT NOT NULL,
    PRIMARY KEY (evaluacion_id, nodo)
);
CREATE TABLE IF NOT EXISTS seguimientos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    sobre TEXT NOT NULL, dni TEXT, apellido_nombre TEXT,
    abierto_en TEXT NOT NULL, cerrado_en TEXT, motivo TEXT,
    activo INTEGER NOT NULL DEFAULT 1
);
CREATE TABLE IF NOT EXISTS eventos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    seguimiento_id INTEGER, evaluacion_id INTEGER,
    sobre TEXT, dni TEXT, apellido_nombre TEXT,
    fecha TEXT NOT NULL, tipo TEXT NOT NULL, detalle TEXT,
    autor TEXT, usuario_windows TEXT, creado_en TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS evaluadores (
    usuario_windows TEXT PRIMARY KEY,
    nombre TEXT NOT NULL, matricula TEXT,
    actualizado_en TEXT
);
CREATE TABLE IF NOT EXISTS adjuntos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    evaluacion_id INTEGER NOT NULL,
    nombre TEXT NOT NULL, ruta TEXT NOT NULL, tamano INTEGER,
    subido_en TEXT, autor TEXT
);
CREATE INDEX IF NOT EXISTS idx_eval_sobre ON evaluaciones(sobre);
CREATE INDEX IF NOT EXISTS idx_eventos_sobre ON eventos(sobre);
CREATE INDEX IF NOT EXISTS idx_solic ON evaluacion_solicitadas(habilitacion);
"""


def conectar():
    conn = sqlite3.connect(PSICO_DB)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    os.makedirs(os.path.dirname(PSICO_DB) or ".", exist_ok=True)
    conn = conectar()
    try:
        conn.executescript(ESQUEMA)
        conn.commit()
    finally:
        conn.close()
    respaldar()


def respaldar():
    """Copia la base al iniciar, con retención de 30 días. Nunca borra la base."""
    try:
        os.makedirs(BACKUP_DIR, exist_ok=True)
        destino = os.path.join(BACKUP_DIR,
                               f"aptitud_psico_{date.today():%Y-%m-%d}.db")
        if not os.path.exists(destino):
            shutil.copy2(PSICO_DB, destino)
        limite = date.today() - timedelta(days=RETENCION_BACKUP_DIAS)
        for nombre in os.listdir(BACKUP_DIR):
            if not (nombre.startswith("aptitud_psico_") and
                    nombre.endswith(".db")):
                continue
            try:
                fecha = datetime.strptime(nombre[14:-3], "%Y-%m-%d").date()
            except ValueError:
                continue
            if fecha < limite:
                os.remove(os.path.join(BACKUP_DIR, nombre))
    except OSError as e:
        log(f"Respaldo: no se pudo respaldar la base: {e}", "ERROR")


# ------------------------------------------------------------- evaluaciones
def guardar_evaluacion(datos, solicitadas, marcas, evaluacion_id=None,
                       estado="PENDIENTE"):
    """Alta o actualización. Devuelve el id de la evaluación."""
    ahora = datetime.now().isoformat(timespec="seconds")
    conn = conectar()
    try:
        cur = conn.cursor()
        campos = ("sobre", "dni", "apellido_nombre", "fecha_nacimiento", "edad",
                  "gerencia", "zona", "organizacion", "puesto", "mes_snapshot",
                  "fecha_entrevista", "evaluador", "matricula", "usuario_windows",
                  "indicaciones", "observaciones", "observ_confidenciales")
        valores = [datos.get(c) or "" for c in campos]

        if evaluacion_id:
            sets = ", ".join(f"{c} = ?" for c in campos)
            cur.execute(f"UPDATE evaluaciones SET {sets}, estado = ? WHERE id = ?",
                        valores + [estado, evaluacion_id])
            nuevo = evaluacion_id
            cur.execute("DELETE FROM evaluacion_solicitadas WHERE evaluacion_id = ?",
                        (nuevo,))
            cur.execute("DELETE FROM evaluacion_resultados WHERE evaluacion_id = ?",
                        (nuevo,))
        else:
            cur.execute(
                f"INSERT INTO evaluaciones ({', '.join(campos)}, estado, "
                f"creado_en, rectifica_a) VALUES "
                f"({', '.join('?' for _ in campos)}, ?, ?, ?)",
                valores + [estado, ahora, datos.get("rectifica_a")])
            nuevo = cur.lastrowid
            if datos.get("rectifica_a"):
                cur.execute(
                    "UPDATE evaluaciones SET estado = 'DESCARTADA', "
                    "estado_previo = estado WHERE id = ? AND estado != 'ELIMINADA'",
                    (datos["rectifica_a"],))

        for clave in sorted(solicitadas):
            cur.execute("INSERT INTO evaluacion_solicitadas "
                        "(evaluacion_id, habilitacion) VALUES (?, ?)",
                        (nuevo, clave))
        for nodo, letra in sorted(marcas.items()):
            cur.execute("INSERT INTO evaluacion_resultados "
                        "(evaluacion_id, nodo, letra) VALUES (?, ?, ?)",
                        (nuevo, nodo, letra))
        if estado == "CERRADA":
            cur.execute("UPDATE evaluaciones SET cerrado_en = ? WHERE id = ?",
                        (ahora, nuevo))
        conn.commit()
        return nuevo
    finally:
        conn.close()


def obtener_evaluacion(evaluacion_id):
    conn = conectar()
    try:
        fila = conn.execute("SELECT * FROM evaluaciones WHERE id = ?",
                            (evaluacion_id,)).fetchone()
        if not fila:
            return None
        datos = dict(fila)
        datos["solicitadas"] = [r[0] for r in conn.execute(
            "SELECT habilitacion FROM evaluacion_solicitadas "
            "WHERE evaluacion_id = ? ORDER BY habilitacion", (evaluacion_id,))]
        datos["marcas"] = {r[0]: r[1] for r in conn.execute(
            "SELECT nodo, letra FROM evaluacion_resultados "
            "WHERE evaluacion_id = ?", (evaluacion_id,))}
        return datos
    finally:
        conn.close()


def _solicitadas_de(conn, ids):
    if not ids:
        return {}
    marcas = ",".join("?" * len(ids))
    out = {i: [] for i in ids}
    for eid, hab in conn.execute(
            f"SELECT evaluacion_id, habilitacion FROM evaluacion_solicitadas "
            f"WHERE evaluacion_id IN ({marcas})", tuple(ids)):
        out[eid].append(hab)
    return out


def listar_evaluaciones(texto="", estado="", habilitacion="", seguimiento=False,
                        incluir_eliminadas=False, incluir_descartadas=False):
    where, params = [], []
    if not incluir_eliminadas:
        where.append("estado != 'ELIMINADA'")
    if not incluir_descartadas:
        where.append("estado != 'DESCARTADA'")
    if estado:
        where.append("estado = ?")
        params.append(estado)
    if texto:
        where.append("(sobre LIKE ? OR dni LIKE ? OR apellido_nombre LIKE ?)")
        params += [f"%{texto}%"] * 3
    if habilitacion:
        claves = ([habilitacion] if isinstance(habilitacion, str)
                  else list(habilitacion))
        marcas = ",".join("?" * len(claves))
        where.append(f"id IN (SELECT evaluacion_id FROM evaluacion_solicitadas "
                     f"WHERE habilitacion IN ({marcas}))")
        params += claves
    sql = "SELECT * FROM evaluaciones"
    if where:
        sql += " WHERE " + " AND ".join(where)
    sql += " ORDER BY id DESC"
    conn = conectar()
    try:
        filas = [dict(r) for r in conn.execute(sql, params)]
        solics = _solicitadas_de(conn, [f["id"] for f in filas])
    finally:
        conn.close()
    for f in filas:
        f["solicitadas"] = solics.get(f["id"], [])
    if seguimiento:
        activos = {s["sobre"] for s in listar_seguimientos(solo_activos=True)}
        filas = [f for f in filas if (f.get("sobre") or "") in activos]
    return filas


def buscar_similar(sobre, fecha_entrevista):
    """Evaluaciones vigentes de la misma persona en la misma fecha."""
    conn = conectar()
    try:
        return [dict(r) for r in conn.execute(
            "SELECT * FROM evaluaciones WHERE sobre = ? AND fecha_entrevista = ? "
            "AND estado NOT IN ('ELIMINADA', 'DESCARTADA')",
            (str(sobre), fecha_entrevista))]
    finally:
        conn.close()


def cambiar_estado(evaluacion_id, estado):
    conn = conectar()
    try:
        conn.execute("UPDATE evaluaciones SET estado = ? WHERE id = ?",
                     (estado, evaluacion_id))
        if estado == "CERRADA":
            conn.execute("UPDATE evaluaciones SET cerrado_en = ? WHERE id = ?",
                         (datetime.now().isoformat(timespec="seconds"),
                          evaluacion_id))
        conn.commit()
    finally:
        conn.close()


def eliminar(evaluacion_id, motivo):
    conn = conectar()
    try:
        conn.execute("UPDATE evaluaciones SET estado = 'ELIMINADA', "
                     "elim_motivo = ?, elim_en = ? WHERE id = ?",
                     (motivo, datetime.now().isoformat(timespec="seconds"),
                      evaluacion_id))
        conn.commit()
    finally:
        conn.close()


def restaurar(evaluacion_id):
    conn = conectar()
    try:
        conn.execute("UPDATE evaluaciones SET estado = COALESCE(estado_previo, "
                     "'PENDIENTE'), elim_motivo = NULL, elim_en = NULL "
                     "WHERE id = ?", (evaluacion_id,))
        conn.commit()
    finally:
        conn.close()


# -------------------------------------------------------------- seguimiento
def seguimiento_activo(sobre):
    conn = conectar()
    try:
        fila = conn.execute(
            "SELECT * FROM seguimientos WHERE sobre = ? AND activo = 1 "
            "ORDER BY id DESC LIMIT 1", (str(sobre),)).fetchone()
        return dict(fila) if fila else None
    finally:
        conn.close()


def abrir_seguimiento(sobre, dni, nombre, motivo=""):
    existente = seguimiento_activo(sobre)
    if existente:
        return existente["id"]
    conn = conectar()
    try:
        cur = conn.cursor()
        cur.execute("INSERT INTO seguimientos (sobre, dni, apellido_nombre, "
                    "abierto_en, motivo) VALUES (?, ?, ?, ?, ?)",
                    (str(sobre), dni or "", nombre or "",
                     date.today().strftime("%d/%m/%Y"), motivo))
        conn.commit()
        return cur.lastrowid
    finally:
        conn.close()


def cerrar_seguimiento(seguimiento_id, motivo=""):
    conn = conectar()
    try:
        conn.execute("UPDATE seguimientos SET activo = 0, cerrado_en = ?, "
                     "motivo = COALESCE(NULLIF(?, ''), motivo) WHERE id = ?",
                     (date.today().strftime("%d/%m/%Y"), motivo, seguimiento_id))
        conn.commit()
    finally:
        conn.close()


def listar_seguimientos(solo_activos=True):
    sql = "SELECT * FROM seguimientos"
    if solo_activos:
        sql += " WHERE activo = 1"
    sql += " ORDER BY abierto_en DESC, id DESC"
    conn = conectar()
    try:
        return [dict(r) for r in conn.execute(sql)]
    finally:
        conn.close()


def agregar_evento(sobre, dni, nombre, fecha, tipo, detalle, autor="",
                   usuario_windows="", evaluacion_id=None, seguimiento_id=None):
    conn = conectar()
    try:
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO eventos (seguimiento_id, evaluacion_id, sobre, dni, "
            "apellido_nombre, fecha, tipo, detalle, autor, usuario_windows, "
            "creado_en) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (seguimiento_id, evaluacion_id, str(sobre), dni or "", nombre or "",
             fecha, tipo, detalle, autor, usuario_windows,
             datetime.now().isoformat(timespec="seconds")))
        conn.commit()
        return cur.lastrowid
    finally:
        conn.close()


def eventos_de(sobre):
    conn = conectar()
    try:
        return [dict(r) for r in conn.execute(
            "SELECT * FROM eventos WHERE sobre = ? ORDER BY id DESC",
            (str(sobre),))]
    finally:
        conn.close()


def listar_eventos(texto="", solo_con_seguimiento=False):
    where, params = [], []
    if texto:
        where.append("(sobre LIKE ? OR dni LIKE ? OR apellido_nombre LIKE ?)")
        params += [f"%{texto}%"] * 3
    sql = "SELECT * FROM eventos"
    if where:
        sql += " WHERE " + " AND ".join(where)
    sql += " ORDER BY id DESC"
    conn = conectar()
    try:
        filas = [dict(r) for r in conn.execute(sql, params)]
    finally:
        conn.close()
    if solo_con_seguimiento:
        activos = {s["sobre"] for s in listar_seguimientos(solo_activos=True)}
        filas = [f for f in filas if (f.get("sobre") or "") in activos]
    return filas


# ---------------------------------------------------------------- evaluador
def obtener_evaluador(usuario):
    conn = conectar()
    try:
        fila = conn.execute("SELECT * FROM evaluadores WHERE usuario_windows = ?",
                            (usuario,)).fetchone()
        return dict(fila) if fila else None
    finally:
        conn.close()


def guardar_evaluador(usuario, nombre, matricula):
    conn = conectar()
    try:
        conn.execute(
            "INSERT INTO evaluadores (usuario_windows, nombre, matricula, "
            "actualizado_en) VALUES (?, ?, ?, ?) "
            "ON CONFLICT(usuario_windows) DO UPDATE SET nombre = excluded.nombre, "
            "matricula = excluded.matricula, actualizado_en = excluded.actualizado_en",
            (usuario, nombre, matricula,
             datetime.now().isoformat(timespec="seconds")))
        conn.commit()
    finally:
        conn.close()


def listar_evaluadores():
    conn = conectar()
    try:
        return [dict(r) for r in conn.execute(
            "SELECT * FROM evaluadores ORDER BY nombre")]
    finally:
        conn.close()


# ----------------------------------------------------------------- adjuntos
def agregar_adjunto(evaluacion_id, nombre, ruta, tamano, autor=""):
    conn = conectar()
    try:
        conn.execute("INSERT INTO adjuntos (evaluacion_id, nombre, ruta, tamano, "
                     "subido_en, autor) VALUES (?, ?, ?, ?, ?, ?)",
                     (evaluacion_id, nombre, ruta, tamano,
                      datetime.now().isoformat(timespec="seconds"), autor))
        conn.commit()
    finally:
        conn.close()


def listar_adjuntos(evaluacion_id):
    conn = conectar()
    try:
        return [dict(r) for r in conn.execute(
            "SELECT * FROM adjuntos WHERE evaluacion_id = ? ORDER BY id",
            (evaluacion_id,))]
    finally:
        conn.close()


def borrar_adjunto(adjunto_id):
    conn = conectar()
    try:
        fila = conn.execute("SELECT ruta FROM adjuntos WHERE id = ?",
                            (adjunto_id,)).fetchone()
        conn.execute("DELETE FROM adjuntos WHERE id = ?", (adjunto_id,))
        conn.commit()
        return fila[0] if fila else None
    finally:
        conn.close()
