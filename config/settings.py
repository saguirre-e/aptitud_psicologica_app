"""Configuración general. Rutas portables: junto al .exe (frozen) o al proyecto."""
import configparser
import os
import sys

if getattr(sys, "frozen", False):
    BASE_DIR = os.path.dirname(sys.executable)
else:
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# La aplicación del CePSO usa su propia carpeta de datos: nunca lee ni escribe
# en la carpeta de Medicina. psico.ini es un override opcional junto al exe
# (sección [rutas], claves snapshot_db y psico_db).
SNAPSHOT_LOCAL = os.path.join(BASE_DIR, "empleados_snapshot.db")
SNAPSHOT_DB = SNAPSHOT_LOCAL
PSICO_LOCAL = os.path.join(BASE_DIR, "aptitud_psico.db")
PSICO_DB = PSICO_LOCAL
_INI = os.path.join(BASE_DIR, "psico.ini")
if os.path.exists(_INI):
    _cfg = configparser.ConfigParser()
    try:
        _cfg.read(_INI, encoding="utf-8-sig")
        SNAPSHOT_DB = _cfg.get("rutas", "snapshot_db", fallback=SNAPSHOT_LOCAL)
        PSICO_DB = _cfg.get("rutas", "psico_db", fallback=PSICO_LOCAL)
    except configparser.Error:
        pass  # ini inválido: se usan las rutas locales

DB_DIR = os.path.dirname(os.path.abspath(PSICO_DB)) or BASE_DIR
CERT_DIR = os.path.join(DB_DIR, "certificados")
BACKUP_DIR = os.path.join(DB_DIR, "backups")
ADJUNTOS_DIR = os.path.join(DB_DIR, "adjuntos")

LOG_PATH = os.path.join(BASE_DIR, "app.log")
ICON_PATH = os.path.join(getattr(sys, "_MEIPASS", BASE_DIR), "icono.ico")

WINDOW_WIDTH = 1180
WINDOW_HEIGHT = 730

FONT_NORMAL = ("Segoe UI", 10)
FONT_BOLD = ("Segoe UI", 10, "bold")
FONT_TITLE = ("Segoe UI", 13, "bold")
FONT_SUB = ("Segoe UI", 9)
FONT_BADGE = ("Segoe UI", 11, "bold")
FONT_NODO = ("Segoe UI", 9, "bold")
FONT_NODO_CHICO = ("Segoe UI", 8)

COLOR_A = "#1e8e3e"            # verde explícito
COLOR_A_DERIVADO = "#cfe9d6"   # verde por propagación
COLOR_NA = "#d32f2f"           # rojo explícito
COLOR_NA_DERIVADO = "#f5cfcf"  # rojo por propagación
COLOR_NEUTRO = "#e8eaed"       # indeterminado

COLOR_FONDO = "#f1f3f4"
COLOR_TARJETA = "#ffffff"
COLOR_ACENTO = "#1a5276"
COLOR_TEXTO_SEC = "#5f6368"
COLOR_BORDE = "#dadce0"
COLOR_AVISO = "#f9ab00"        # ámbar: pendiente
COLOR_AUSENTE = "#8d6e63"      # marrón: ausente
COLOR_EVENTO = "#fff4d6"       # fondo de fila de evento
COLOR_SEGUIMIENTO = "#e6f4ea"

