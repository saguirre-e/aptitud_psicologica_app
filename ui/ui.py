"""Ventana principal: encabezado, pestañas y barra de estado."""
import getpass
import os
import sqlite3
import tkinter as tk
from tkinter import messagebox, ttk

from config.settings import (COLOR_ACENTO, COLOR_FONDO, COLOR_TARJETA,
                             COLOR_TEXTO_SEC, DB_DIR, FONT_NORMAL, FONT_SUB,
                             FONT_TITLE, ICON_PATH, PSICO_DB, WINDOW_HEIGHT,
                             WINDOW_WIDTH)
from database import db
from ui import dialogs
from ui.styles import aplicar_tema
from ui.tabs import evaluacion, historial, identificacion, resultado
from utils.log import log

st = {}


def _usuario_windows():
    return (os.environ.get("USERNAME") or getpass.getuser() or "desconocido").lower()


def _abrir_base(root):
    while True:
        try:
            db.init_db()
            return True
        except sqlite3.Error as e:
            log(f"No se pudo abrir la base {PSICO_DB}: {e}", "ERROR")
            if not messagebox.askretrycancel(
                    "Base de datos",
                    f"No se pudo abrir la base de datos:\n\n{PSICO_DB}\n\n{e}\n\n"
                    "Verifique la carpeta y reintente.", parent=root):
                return False


def iniciar_app():
    root = tk.Tk()
    root.withdraw()
    if not _abrir_base(root):
        root.destroy()
        return None

    st["root"] = root
    st["usuario"] = _usuario_windows()
    st["estado_eval"] = ""
    st["solicitadas"] = set()
    st["marcas"] = {}
    st["evaluacion_id"] = None
    st["rectifica_a"] = None

    perfil = db.obtener_evaluador(st["usuario"])
    if perfil is None:
        perfil = dialogs.perfil_evaluador(root, st["usuario"])
        if perfil is None:
            root.destroy()
            return None
    st["evaluador_nombre"] = perfil["nombre"]
    st["evaluador_matricula"] = perfil.get("matricula") or ""

    log(f"Inicio de aplicación · usuario {st['usuario']}")
    root.title("CePSO · Aptitud Psicológica")
    ancho = min(WINDOW_WIDTH, root.winfo_screenwidth() - 40)
    alto = min(WINDOW_HEIGHT, root.winfo_screenheight() - 45)
    root.geometry(f"{ancho}x{alto}+10+5")
    if os.path.exists(ICON_PATH):
        try:
            root.iconbitmap(ICON_PATH)
        except tk.TclError:
            pass
    aplicar_tema(root)
    root.columnconfigure(0, weight=1)
    root.rowconfigure(1, weight=1)

    header = tk.Frame(root, bg=COLOR_ACENTO, padx=14, pady=8)
    header.grid(row=0, column=0, sticky="ew")
    tk.Label(header, text="CePSO · Aptitud Psicológica", font=FONT_TITLE,
             bg=COLOR_ACENTO, fg="white").pack(side="left")
    tk.Label(header, text="Evaluación del psicólogo evaluador · habilitaciones "
                          "solicitadas y certificado", font=FONT_SUB,
             bg=COLOR_ACENTO, fg="#cfe3ef").pack(side="left", padx=14)

    st["lbl_evaluador"] = tk.Label(header, text="", font=FONT_SUB,
                                   bg=COLOR_ACENTO, fg="#cfe3ef")
    st["lbl_evaluador"].pack(side="right", padx=(8, 0))
    tk.Button(header, text="Mis datos", font=FONT_SUB, bg="white",
              fg=COLOR_ACENTO, bd=0, padx=10, pady=3, cursor="hand2",
              command=lambda: _editar_perfil()).pack(side="right", padx=4)
    tk.Button(header, text="Nuevo evento", font=FONT_SUB, bg="white",
              fg=COLOR_ACENTO, bd=0, padx=10, pady=3, cursor="hand2",
              command=lambda: _nuevo_evento()).pack(side="right", padx=4)
    tk.Button(header, text="+ Nueva evaluación", font=FONT_SUB, bg="white",
              fg=COLOR_ACENTO, bd=0, padx=10, pady=3, cursor="hand2",
              command=lambda: _nueva()).pack(side="right", padx=4)

    status = tk.Frame(root, bg=COLOR_TARJETA, padx=10, pady=6,
                      highlightbackground="#dadce0", highlightthickness=1)
    status.grid(row=2, column=0, sticky="ew", padx=10, pady=(0, 8))
    st["status_var"] = tk.StringVar(value="Listo. Busque por legajo o DNI.")
    tk.Label(status, textvariable=st["status_var"], font=FONT_NORMAL,
             bg=COLOR_TARJETA, fg=COLOR_TEXTO_SEC, anchor="w").pack(
        side="left", fill="x", expand=True)
    tk.Button(status, text="Abrir carpeta", font=FONT_SUB, bg=COLOR_TARJETA,
              fg=COLOR_ACENTO, bd=0, cursor="hand2",
              command=_abrir_carpeta).pack(side="right", padx=(8, 0))
    tk.Label(status, text=f"Datos: {DB_DIR}", font=FONT_SUB,
             bg=COLOR_TARJETA, fg=COLOR_TEXTO_SEC).pack(side="right", padx=(8, 0))

    contenedor = tk.Frame(root, bg=COLOR_FONDO)
    contenedor.grid(row=1, column=0, sticky="nsew", padx=10, pady=(8, 4))
    contenedor.grid_propagate(False)
    contenedor.grid_rowconfigure(0, weight=1)
    contenedor.grid_columnconfigure(0, weight=1)

    nb = ttk.Notebook(contenedor)
    nb.grid(row=0, column=0, sticky="nsew")
    st["notebook"] = nb

    f1 = tk.Frame(nb, bg=COLOR_FONDO)
    f2 = tk.Frame(nb, bg=COLOR_FONDO)
    f3 = tk.Frame(nb, bg=COLOR_FONDO)
    f4 = tk.Frame(nb, bg=COLOR_FONDO)
    nb.add(f1, text="1 · Identificación")
    nb.add(f2, text="2 · Evaluación")
    nb.add(f3, text="3 · Resultado y certificado")
    nb.add(f4, text="4 · Historial")

    identificacion.crear(f1, st)
    evaluacion.crear(f2, st)
    resultado.crear(f3, st)
    historial.crear(f4, st)

    st["datos_persona"] = lambda: identificacion.datos_persona(st)
    st["al_guardar"] = lambda nuevo, estado: _al_guardar(nuevo, estado)
    st["al_cargar"] = lambda ev: _al_cargar(ev)
    _actualizar_encabezado()

    def _cambio_pestana(_e):
        try:
            idx = nb.index(nb.select())
        except tk.TclError:
            return
        if idx == 2 and st.get("al_mostrar"):
            st["al_mostrar"]()
        elif idx == 3:
            historial.refrescar(st)
        elif idx == 0:
            identificacion.cargar_previas(st)

    nb.bind("<<NotebookTabChanged>>", _cambio_pestana)

    root.deiconify()
    root.mainloop()


def _actualizar_encabezado():
    mat = st["evaluador_matricula"]
    texto_mp = mat if mat.upper().startswith("MP") else f"MP {mat}"
    st["lbl_evaluador"].config(
        text=f"{st['evaluador_nombre']} · {texto_mp}")


def _editar_perfil():
    datos = dialogs.perfil_evaluador(
        st["root"], st["usuario"],
        {"nombre": st["evaluador_nombre"],
         "matricula": st["evaluador_matricula"]})
    if datos:
        st["evaluador_nombre"] = datos["nombre"]
        st["evaluador_matricula"] = datos["matricula"]
        _actualizar_encabezado()


def _nueva():
    if st.get("solicitadas") or st.get("marcas") or st.get("evaluacion_id"):
        if not messagebox.askyesno(
                "Nueva evaluación",
                "Se descarta lo que haya cargado sin guardar. ¿Continuar?",
                parent=st["root"]):
            return
    identificacion.limpiar_todo(st)
    resultado.limpiar(st)
    evaluacion.refrescar(st)
    st["_textos_de"] = "vacio"
    resultado.refrescar(st)
    st["notebook"].select(0)
    st["status_var"].set("Nueva evaluación. Busque por legajo o DNI.")


def _nuevo_evento():
    dialogs.dialogo_evento(st["root"], st,
                           autor=st["evaluador_nombre"], usuario=st["usuario"])
    historial.refrescar(st)


def _al_guardar(nuevo, estado):
    st["evaluacion_id"] = nuevo
    st["estado_eval"] = estado
    resultado.refrescar(st)


def _al_cargar(ev):
    st["estado_eval"] = ev["estado"]
    st["_textos_de"] = "vacio"
    evaluacion.refrescar(st)
    resultado.refrescar(st)


def _abrir_carpeta():
    try:
        os.startfile(DB_DIR)
    except OSError as e:
        log(f"abrir carpeta de datos: {e}", "ERROR")
