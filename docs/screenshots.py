"""Capturas de la aplicación del CePSO para la guía (datos ficticios).

Uso:  py docs/screenshots.py
Genera las imágenes en docs/img/ y usa una base temporal (no toca datos reales).
"""
import os
import sys
import time
import tkinter as tk
from tkinter import messagebox

APP_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, APP_DIR)

DOCS_DIR = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(DOCS_DIR, "img")
os.makedirs(OUT, exist_ok=True)

import PIL.Image as Image  # noqa: E402
import win32con  # noqa: E402
import win32gui  # noqa: E402
import win32ui  # noqa: E402

from database import db  # noqa: E402

DB_GUIA = os.path.join(DOCS_DIR, "psico_guia.db")
for _f in (DB_GUIA, DB_GUIA + "-wal", DB_GUIA + "-shm"):
    try:
        os.remove(_f)
    except OSError:
        pass
db.PSICO_DB = DB_GUIA
db.BACKUP_DIR = os.path.join(DOCS_DIR, "backups")
db.init_db()

from reports import certificado_pdf  # noqa: E402

certificado_pdf.CERT_DIR = os.path.join(DOCS_DIR, "cert_guia")
os.makedirs(certificado_pdf.CERT_DIR, exist_ok=True)

messagebox.showinfo = lambda *a, **k: None
messagebox.showwarning = lambda *a, **k: None
messagebox.showerror = lambda *a, **k: None
messagebox.askyesno = lambda *a, **k: True


def recortar_borde(img):
    """Quita el borde de un color uniforme (fondo de la ventana o blanco)."""
    rgb = img.convert("RGB")
    ancho, alto = rgb.size
    fondo = rgb.getpixel((1, alto - 2))
    pix = rgb.load()

    def fila_uniforme(y):
        return all(pix[x, y] == fondo for x in range(0, ancho, 3))

    def col_uniforme(x):
        return all(pix[x, y] == fondo for y in range(0, alto, 3))

    arriba, abajo, izq, der = 0, alto - 1, 0, ancho - 1
    while abajo > 0 and fila_uniforme(abajo):
        abajo -= 1
    while arriba < abajo and fila_uniforme(arriba):
        arriba += 1
    while der > 0 and col_uniforme(der):
        der -= 1
    while izq < der and col_uniforme(izq):
        izq += 1
    if abajo - arriba < 50 or der - izq < 50:
        return img
    return img.crop((izq, arriba, der + 1, abajo + 1))


def capturar(widget, nombre):
    """Captura BitBlt de un widget mapeado."""
    raiz.update()
    raiz.update_idletasks()
    time.sleep(0.25)
    w, h = widget.winfo_width(), widget.winfo_height()
    hwnd = widget.winfo_id()
    wDC = win32gui.GetWindowDC(hwnd)
    dcObj = win32ui.CreateDCFromHandle(wDC)
    memDC = dcObj.CreateCompatibleDC()
    bmp = win32ui.CreateBitmap()
    bmp.CreateCompatibleBitmap(dcObj, w, h)
    memDC.SelectObject(bmp)
    win32gui.BitBlt(memDC.GetSafeHdc(), 0, 0, w, h, dcObj.GetSafeHdc(), 0, 0,
                    win32con.SRCCOPY)
    info = bmp.GetInfo()
    img = Image.frombytes("RGB", (info["bmWidth"], info["bmHeight"]),
                          bmp.GetBitmapBits(True), "raw", "BGRX")
    bbox = img.getbbox()
    if bbox:
        img = img.crop(bbox)
    img = recortar_borde(img)
    img.save(os.path.join(OUT, nombre))
    win32gui.DeleteObject(bmp.GetHandle()); memDC.DeleteDC(); dcObj.DeleteDC()
    win32gui.ReleaseDC(hwnd, wDC)
    print(f"  {nombre} -> {img.size}")


# --- datos de ejemplo ---------------------------------------------------
PERSONA = {
    "sobre": "24581", "dni": "30111222",
    "apellido_nombre": "Pérez, Juan Manuel",
    "fecha_nacimiento": "14/03/1988", "edad": "38",
    "gerencia": "Gerencia de Operaciones",
    "zona": "Zona Centro", "organizacion": "Distribución",
    "puesto": "Electricista especializado", "mes_snapshot": "2026-10",
}
BASE = dict(PERSONA, evaluador="Dolce, Santiago", matricula="454545",
            usuario_windows="saguirre", rectifica_a=None, indicaciones="",
            observaciones="", observ_confidenciales="")

db.guardar_evaluador("saguirre", "Dolce, Santiago", "454545")

id_cerrada = db.guardar_evaluacion(
    dict(BASE, fecha_entrevista="02/12/2026",
         indicaciones="Mantener disponibilidad y comunicación abierta con el "
                      "CePSO: presentarse a las entrevistas a las que sea "
                      "convocado, responder a las comunicaciones y prestar "
                      "colaboración con las instancias de seguimiento.",
         observaciones="Se adjunta planilla de resultados de la batería "
                       "aplicada. Sin observaciones clínicas relevantes.",
         observ_confidenciales="Antecedente familiar mencionado en la entrevista."),
    {"atj1", "ato", "sala", "eor", "grua", "autoelevador"},
    {"atj1": "A"}, None, "CERRADA")
id_pendiente = db.guardar_evaluacion(
    dict(BASE, fecha_entrevista="01/12/2026", sobre="24582", apellido_nombre="Gómez, Ana"),
    {"bt1", "bt2"}, {}, None, "PENDIENTE")
id_ausente = db.guardar_evaluacion(
    dict(BASE, fecha_entrevista="30/11/2026", sobre="24583", apellido_nombre="Ruiz, Pablo"),
    {"sala"}, {}, None, "AUSENTE")
id_desc = db.guardar_evaluacion(
    dict(BASE, fecha_entrevista="28/11/2026", sobre="24584", apellido_nombre="Sosa, Mariela"),
    {"grua"}, {"grua": "A"}, None, "CERRADA")
db.eliminar(id_desc, "Carga duplicada")
db.abrir_seguimiento("24581", "30111222", "Pérez, Juan Manuel",
                     "Acompañamiento por situación personal")
db.agregar_evento("24581", "30111222", "Pérez, Juan Manuel", "01/12/2026",
                  "Comunicación", "Se comunicó por teléfono; continúa el "
                  "seguimiento.", "Dolce, Santiago", "saguirre")

# --- ventana ------------------------------------------------------------
raiz = tk.Tk()
raiz.withdraw()
tk.Tk = lambda *a, **k: raiz
raiz.mainloop = lambda: None

import ui.ui as app  # noqa: E402

app.iniciar_app()
raiz.deiconify()
raiz.lift()
raiz.geometry("1180x800+40+20")
raiz.update()

st = app.st
nb = st["notebook"]

from ui.tabs import evaluacion, historial, resultado  # noqa: E402

# --- pantalla 1 ---------------------------------------------------------
for clave, valor in PERSONA.items():
    if clave in st["vars"]:
        st["vars"][clave].set(valor)
st["fecha_eval"].set("02/12/2026")
st["cargado"] = True
st["_persona"] = dict(PERSONA)
from ui.tabs import identificacion  # noqa: E402

identificacion.cargar_previas(st)
nb.select(0)
capturar(nb.nametowidget(nb.tabs()[0]), "01_identificacion.png")

# --- pantalla 2 ---------------------------------------------------------
st["solicitadas"] = {"atj1", "ato", "sala", "eor", "grua", "autoelevador"}
st["marcas"] = {"atj1": "A"}
st["nodo_abierto"] = "pt15"
evaluacion._refrescar_todo(st)
evaluacion._panel_items(st)
nb.select(1)
capturar(nb.nametowidget(nb.tabs()[1]), "02_arbol.png")

# --- pantalla 3 ---------------------------------------------------------
# Cargar la evaluación ya guardada, para mostrar el estado cerrado.
historial.refrescar(st)
for iid, fila in st["_hist"].items():
    if not fila["evento"] and fila["id"] == id_cerrada:
        st["arbol_hist"].selection_set(iid)
        historial.abrir_seleccion(st)
        break
resultado.refrescar(st)
nb.select(2)
capturar(nb.nametowidget(nb.tabs()[2]), "03_resultado.png")

# --- certificado --------------------------------------------------------
ruta = certificado_pdf.generar_pdf(id_cerrada)
print("  certificado:", ruta)
if ruta:
    import fitz  # noqa: E402

    pdf = fitz.open(ruta)
    pix = pdf[0].get_pixmap(dpi=125)
    pix.save(os.path.join(OUT, "04_certificado.png"))
    print("  04_certificado.png ->", (pix.width, pix.height))
    _cert = Image.open(os.path.join(OUT, "04_certificado.png"))
    recortar_borde(_cert).save(os.path.join(OUT, "04_certificado.png"))

# --- pantalla 4 ---------------------------------------------------------
nb.select(3)
historial.refrescar(st)
capturar(nb.nametowidget(nb.tabs()[3]), "05_historial.png")

# --- diálogo de evento --------------------------------------------------
original = tk.Toplevel.wait_window


def captura_y_cierra(self):
    self.update()
    self.update_idletasks()
    time.sleep(0.2)
    capturar(self, "06_evento.png")
    self.destroy()


tk.Toplevel.wait_window = captura_y_cierra
try:
    from ui import dialogs  # noqa: E402

    dialogs.dialogo_evento(raiz, st, sobre="24581", dni="30111222",
                           nombre="Pérez, Juan Manuel",
                           autor="Dolce, Santiago", usuario="saguirre")
except Exception as e:  # el diálogo ya se cerró: no es un error de la app
    print("  evento: no se pudo capturar:", e)
finally:
    tk.Toplevel.wait_window = original

raiz.destroy()
print("LISTO")
