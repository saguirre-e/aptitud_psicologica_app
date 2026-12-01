"""Log simple en app.log (INFO / ERROR con fecha)."""
from datetime import datetime

from config.settings import LOG_PATH


def log(msg, nivel="INFO"):
    try:
        with open(LOG_PATH, "a", encoding="utf-8") as f:
            f.write(f"{datetime.now():%Y-%m-%d %H:%M:%S} [{nivel}] {msg}\n")
    except OSError:
        pass
