"""Pestaña 1: identificación de la persona y evaluaciones anteriores."""
import tkinter as tk
from datetime import date
from tkinter import messagebox

from config.settings import (COLOR_ACENTO, COLOR_FONDO, COLOR_TARJETA,
                             COLOR_TEXTO_SEC, FONT_BOLD, FONT_NORMAL)
from database import db
from database.snapshot_loader import buscar_por_dni, buscar_por_sobre, mes_vigente
from ui.styles import ayuda, set_status, tarjeta

CAMPOS = (("apellido_nombre", "Apellido y nombre"), ("sobre", "Legajo"),
          ("dni", "DNI"), ("fecha_nacimiento", "Fecha de nacimiento"),
          ("edad", "Edad"), ("gerencia", "Gerencia"), ("zona", "Zona"),
          ("organizacion", "Organización"), ("puesto", "Puesto de trabajo"))


def crear(frame, st):
    frame.configure(bg=COLOR_FONDO)
    st.setdefault("vars", {})
    st["modo"] = tk.StringVar(value="nueva")
    st["lbl_modo"] = None

    barra = tk.Frame(frame, bg=COLOR_FONDO)
    barra.pack(fill="x", padx=12, pady=(8, 4))
    tk.Label(barra, text="Buscar", font=FONT_BOLD, bg=COLOR_FONDO,
             fg=COLOR_ACENTO).pack(side="left")
    st["vars"]["busqueda"] = tk.StringVar()
    entrada = tk.Entry(barra, textvariable=st["vars"]["busqueda"], width=22,
                       font=FONT_NORMAL)
    entrada.pack(side="left", padx=6)
    entrada.bind("<Return>", lambda e: buscar(st))
    tk.Button(barra, text="Por legajo o DNI", command=lambda: buscar(st),
              bg=COLOR_ACENTO, fg="white", bd=0, padx=10, pady=2,
              cursor="hand2").pack(side="left", padx=4)
    tk.Button(barra, text="Carga manual", command=lambda: modo_manual(st),
              bd=0, padx=10, pady=2).pack(side="left", padx=4)

    st["lbl_modo"] = tk.Label(barra, text="", bg=COLOR_FONDO, fg=COLOR_ACENTO,
                              font=("Segoe UI", 9, "bold"))
    st["lbl_modo"].pack(side="left", padx=12)

    ficha = tarjeta(frame, "Datos de la persona")
    ficha.pack(fill="x", padx=12, pady=6)
    for i, (clave, etiqueta) in enumerate(CAMPOS):
        tk.Label(ficha, text=etiqueta, bg=COLOR_TARJETA, width=18, anchor="w",
                 font=FONT_NORMAL).grid(row=i // 3, column=(i % 3) * 2,
                                        sticky="w", padx=(8, 4), pady=3)
        var = st["vars"].setdefault(clave, tk.StringVar())
        tk.Entry(ficha, textvariable=var, width=24).grid(
            row=i // 3, column=(i % 3) * 2 + 1, sticky="w", padx=(0, 18), pady=3)

    fecha = tarjeta(frame, "Entrevista")
    fecha.pack(fill="x", padx=12, pady=6)
    tk.Label(fecha, text="Fecha de la entrevista", bg=COLOR_TARJETA).grid(
        row=0, column=0, sticky="w", padx=8, pady=4)
    st["fecha_eval"] = tk.StringVar(value=date.today().strftime("%d/%m/%Y"))
    tk.Entry(fecha, textvariable=st["fecha_eval"], width=14).grid(
        row=0, column=1, sticky="w", padx=6)
    tk.Label(fecha, text="El certificado se emite con esta fecha.",
             bg=COLOR_TARJETA, fg=COLOR_TEXTO_SEC,
             font=("Segoe UI", 9)).grid(row=0, column=2, sticky="w", padx=8)

    previas = tarjeta(frame, "Evaluaciones anteriores")
    previas.pack(fill="both", expand=True, padx=12, pady=(6, 10))
    st["f_previas"] = previas
    ayuda(previas, "Al abrir una evaluación anterior, se puede consultar, "
                   "rectificar o reutilizar los resultados.").pack(anchor="w",
                                                                  padx=6)


def limpiar_previas(st):
    for w in st["f_previas"].winfo_children()[1:]:
        w.destroy()


def _fijar(st, datos):
    for clave, _ in CAMPOS:
        st["vars"].setdefault(clave, tk.StringVar()).set(datos.get(clave) or "")
    st["vars"]["mes_snapshot"] = getattr(st["vars"].get("mes_snapshot"),
                                         "set", lambda v: None)("")
    st.setdefault("mes_snapshot", tk.StringVar()).set(datos.get("mes_snapshot") or "")


def buscar(st):
    texto = st["vars"]["busqueda"].get().strip()
    if not texto:
        return
    mes = mes_vigente(date.today().strftime("%Y-%m"))
    try:
        datos = buscar_por_sobre(texto, mes) or buscar_por_dni(texto, mes)
    except RuntimeError as e:
        messagebox.showerror("Padrón", str(e))
        return
    if not datos:
        messagebox.showinfo(
            "Sin datos",
            f"No figura en el padrón del mes {mes}.\n"
            "Se puede cargar a mano con «Carga manual».")
        st["vars"]["busqueda"].set("")
        return
    for clave, _ in CAMPOS:
        st["vars"].setdefault(clave, tk.StringVar()).set(datos.get(clave) or "")
    st.setdefault("mes_snapshot", tk.StringVar()).set(datos.get("mes_snapshot") or "")
    st["modo"].set("padron")
    if st["lbl_modo"]:
        st["lbl_modo"].config(text="Datos del padrón · verificar el puesto")
    cargar_previas(st)
    set_status(st, f"{datos['apellido_nombre']} · legajo {datos['sobre']}")


def modo_manual(st):
    st["modo"].set("manual")
    if st["lbl_modo"]:
        st["lbl_modo"].config(text="Carga manual · no figura en el padrón")
    st["vars"]["busqueda"].set("")


def datos_persona(st):
    datos = {clave: st["vars"][clave].get().strip() for clave, _ in CAMPOS}
    datos["mes_snapshot"] = st.get("mes_snapshot", tk.StringVar()).get()
    datos["fecha_entrevista"] = st["fecha_eval"].get().strip()
    return datos


def poner_persona(st, datos):
    """Carga una evaluación existente en la pantalla."""
    for clave, _ in CAMPOS:
        st["vars"].setdefault(clave, tk.StringVar()).set(datos.get(clave) or "")
    st.setdefault("mes_snapshot", tk.StringVar()).set(datos.get("mes_snapshot") or "")
    st["fecha_eval"].set(datos.get("fecha_entrevista") or
                         date.today().strftime("%d/%m/%Y"))
    st["modo"].set("existente")
    if st["lbl_modo"]:
        st["lbl_modo"].config(text=f"Evaluación N°{datos['id']} · "
                                   f"{db.ETIQUETA_ESTADO.get(datos['estado'])}")


def cargar_previas(st):
    """Lista las evaluaciones anteriores de la persona identificada."""
    limpiar_previas(st)
    sobre = st["vars"]["sobre"].get().strip()
    dni = st["vars"]["dni"].get().strip()
    if not sobre and not dni:
        return
    filas = db.listar_evaluaciones(texto=sobre or dni, incluir_descartadas=False)
    filas = [f for f in filas
             if (sobre and (f.get("sobre") or "") == sobre)
             or (not sobre and dni and (f.get("dni") or "") == dni)]
    if not filas:
        ayuda(st["f_previas"], "Sin evaluaciones anteriores.").pack(
            anchor="w", padx=6)
        return
    for f in filas:
        fila = tk.Frame(st["f_previas"], bg=COLOR_TARJETA)
        fila.pack(fill="x", padx=4, pady=1)
        txt = (f"{f['fecha_entrevista']} · N°{f['id']} · "
               f"{db.ETIQUETA_ESTADO.get(f['estado'], f['estado'])} · "
               f"{len(f['solicitadas'])} habilitación(es)")
        tk.Label(fila, text=txt, bg=COLOR_TARJETA, font=FONT_NORMAL,
                 anchor="w").pack(side="left", fill="x", expand=True)
        tk.Button(fila, text="Abrir", bd=0, padx=8,
                  command=lambda i=f["id"]: abrir(st, i)).pack(side="left")
        tk.Button(fila, text="Rectificar", bd=0, padx=8,
                  command=lambda i=f["id"]: rectificar(st, i)).pack(side="left")


def abrir(st, evaluacion_id):
    ev = db.obtener_evaluacion(evaluacion_id)
    if not ev:
        return
    st["evaluacion_id"] = evaluacion_id
    st["rectifica_a"] = None
    poner_persona(st, ev)
    st["solicitadas"] = set(ev["solicitadas"])
    st["marcas"] = dict(ev["marcas"])
    st["cargado"] = True
    if st.get("al_cargar"):
        st["al_cargar"](ev)
    if st.get("notebook"):
        st["notebook"].select(1)
    set_status(st, f"Evaluación N°{evaluacion_id} cargada.")


def rectificar(st, evaluacion_id):
    ev = db.obtener_evaluacion(evaluacion_id)
    if not ev:
        return
    st["evaluacion_id"] = None
    st["rectifica_a"] = evaluacion_id
    poner_persona(st, ev)
    st["solicitadas"] = set(ev["solicitadas"])
    st["marcas"] = dict(ev["marcas"])
    st["fecha_eval"].set(date.today().strftime("%d/%m/%Y"))
    st["cargado"] = True
    if st.get("al_cargar"):
        st["al_cargar"](ev)
    if st.get("notebook"):
        st["notebook"].select(1)
    set_status(st, f"Rectificando la evaluación N°{evaluacion_id} "
                   f"(la anterior quedará descartada).")


def limpiar_todo(st):
    for var in st.get("vars", {}).values():
        var.set("")
    st["fecha_eval"].set(date.today().strftime("%d/%m/%Y"))
    st.setdefault("mes_snapshot", tk.StringVar()).set("")
    st["modo"].set("nueva")
    if st["lbl_modo"]:
        st["lbl_modo"].config(text="")
    st["evaluacion_id"] = None
    st["rectifica_a"] = None
    st["solicitadas"] = set()
    st["marcas"] = {}
    st["cargado"] = False
    limpiar_previas(st)

