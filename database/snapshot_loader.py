"""Lectura del snapshot mensual de empleados (solo lectura)."""
import sqlite3

from config.settings import SNAPSHOT_DB


def _connect():
    try:
        conn = sqlite3.connect(SNAPSHOT_DB)
        conn.execute("SELECT 1 FROM snapshot_empleados LIMIT 1").fetchone()
        return conn
    except sqlite3.Error as e:
        raise RuntimeError(
            "Sin acceso al snapshot de empleados.\n"
            f"Ruta esperada: {SNAPSHOT_DB}\n"
            "Copie empleados_snapshot.db junto al exe o revise el archivo."
        ) from e


def buscar_por_sobre(sobre, mes):
    return _buscar("sobre = ?", (str(sobre).strip(),), mes)


def buscar_por_dni(dni, mes):
    return _buscar("dni = ?", (str(dni).strip(),), mes)


def meses_disponibles():
    conn = _connect()
    try:
        rows = conn.execute(
            "SELECT DISTINCT mes_snapshot FROM snapshot_empleados "
            "ORDER BY mes_snapshot").fetchall()
        return [r[0] for r in rows]
    finally:
        conn.close()


def mes_vigente(mes_examen):
    """Último mes de snapshot <= mes de la entrevista (formato YYYY-MM)."""
    meses = [m for m in meses_disponibles() if m <= mes_examen]
    return max(meses) if meses else None


def _buscar(cond, params, mes):
    conn = _connect()
    try:
        row = conn.execute(
            "SELECT sobre, dni, apellido_nombre, fecha_nacimiento, edad, "
            "gerencia_actual, zona_edificio, organizacion_actual, cargo_cobro, "
            "mes_snapshot FROM snapshot_empleados "
            "WHERE mes_snapshot = ? AND " + cond, (mes,) + tuple(params)).fetchone()
    finally:
        conn.close()
    if not row:
        return None
    keys = ("sobre", "dni", "apellido_nombre", "fecha_nacimiento", "edad",
            "gerencia", "zona", "organizacion", "puesto", "mes_snapshot")
    return dict(zip(keys, row))
