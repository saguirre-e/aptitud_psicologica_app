"""Pestaña 4: historial de evaluaciones y eventos, con filtros combinables."""
import tkinter as tk
from tkinter import messagebox, ttk

from config.settings import (COLOR_FONDO, COLOR_TARJETA, FONT_BOLD,
                             FONT_NORMAL)
from database import db
from dominio.catalogo import GRUPOS_FILTRO, nombre_corto
from ui import dialogs
from ui.styles import ayuda, set_status, tarjeta
from ui.tabs import identificacion

HABILITACIONES_FILTRO = [("Todas", [])] + [
    (etiqueta, claves) for etiqueta, claves in GRUPOS_FILTRO]

def crear(frame, st):
    frame.configure(bg=COLOR_FONDO)

    filtros = tarjeta(frame, "Filtros")
    filtros.pack(fill="x", padx=12, pady=(8, 4))
    tk.Label(filtros, text="Buscar", bg=COLOR_TARJETA).grid(
        row=0, column=0, sticky="w", padx=(8, 4))
    st["h_texto"] = tk.StringVar()
    entrada = tk.Entry(filtros, textvariable=st["h_texto"], width=24)
    entrada.grid(row=0, column=1, sticky="w")
    entrada.bind("<Return>", lambda e: refrescar(st))

    tk.Label(filtros, text="Estado", bg=COLOR_TARJETA).grid(
        row=0, column=2, sticky="w", padx=(14, 4))
    st["h_estado"] = tk.StringVar()
    ttk.Combobox(filtros, textvariable=st["h_estado"], state="readonly",
                 width=14,
                 values=["", "PENDIENTE", "AUSENTE", "CERRADA", "DESCARTADA",
                         "ELIMINADA"]).grid(row=0, column=3, sticky="w")

    tk.Label(filtros, text="Tipo", bg=COLOR_TARJETA).grid(
        row=0, column=4, sticky="w", padx=(14, 4))
    st["h_tipo"] = tk.StringVar(value="Todo")
    ttk.Combobox(filtros, textvariable=st["h_tipo"], state="readonly", width=12,
                 values=["Todo", "Evaluaciones", "Eventos"]).grid(
        row=0, column=5, sticky="w")

    tk.Label(filtros, text="Habilitación", bg=COLOR_TARJETA).grid(
        row=0, column=6, sticky="w", padx=(14, 4))
    st["h_hab"] = tk.StringVar(value="")
    combo = ttk.Combobox(filtros, state="readonly", width=42,
                         values=[e for e, _c in HABILITACIONES_FILTRO])
    combo.set("Todas")
    combo.grid(row=0, column=7, sticky="w")
    st["h_combo_hab"] = combo

    st["h_seg"] = tk.BooleanVar()
    tk.Checkbutton(filtros, text="Sólo con seguimiento activo",
                   variable=st["h_seg"], bg=COLOR_TARJETA).grid(
        row=1, column=0, columnspan=3, sticky="w", padx=(8, 4), pady=(4, 2))
    st["h_desc"] = tk.BooleanVar()
    tk.Checkbutton(filtros, text="Incluir descartadas y eliminadas",
                   variable=st["h_desc"], bg=COLOR_TARJETA).grid(
        row=1, column=3, columnspan=3, sticky="w", padx=(4, 4), pady=(4, 2))
    tk.Button(filtros, text="Limpiar", bd=0, cursor="hand2",
              command=lambda: limpiar_filtros(st)).grid(row=0, column=8)

    marco = tk.Frame(frame, bg=COLOR_FONDO)
    marco.pack(fill="both", expand=True, padx=12, pady=4)
    columnas = ("fecha", "tipo", "legajo", "nombre", "detalle", "solicitadas",
                "seg")
    arbol = ttk.Treeview(marco, columns=columnas, show="headings", height=14)
    for col, titulo, ancho in (("fecha", "Fecha", 90), ("tipo", "Tipo", 90),
                               ("legajo", "Legajo", 80),
                               ("nombre", "Apellido y nombre", 240),
                               ("detalle", "Estado / evento", 150),
                               ("solicitadas", "Habilitaciones", 400),
                               ("seg", "Seguim.", 70)):
        arbol.heading(col, text=titulo)
        arbol.column(col, width=ancho, anchor="w")
    barra = ttk.Scrollbar(marco, orient="vertical", command=arbol.yview)
    arbol.configure(yscrollcommand=barra.set)
    arbol.pack(side="left", fill="both", expand=True)
    barra.pack(side="right", fill="y")
    arbol.tag_configure("evento", background="#e8f0fa")
    arbol.tag_configure("pendiente", background="#fff4ce")
    arbol.tag_configure("ausente", background="#fbe3e2",
                        foreground="#a01b1b")
    arbol.tag_configure("descartada", background="#ededed",
                        foreground="#808080")
    arbol.tag_configure("eliminada", background="#e2e2e2",
                        foreground="#808080")
    arbol.bind("<Double-1>", lambda e: abrir_seleccion(st))
    st["arbol_hist"] = arbol

    pie = tk.Frame(frame, bg=COLOR_FONDO)
    pie.pack(fill="x", padx=12, pady=(0, 8))
    for texto, comando in (("Abrir", lambda: abrir_seleccion(st)),
                           ("Rectificar", lambda: rectificar_seleccion(st)),
                           ("Reutilizar resultados",
                            lambda: reutilizar_seleccion(st)),
                           ("Evento", lambda: evento_seleccion(st)),
                           ("Reabrir", lambda: reabrir_seleccion(st)),
                           ("Eliminar", lambda: eliminar_seleccion(st)),
                           ("Restaurar", lambda: restaurar_seleccion(st))):
        tk.Button(pie, text=texto, bd=0, padx=10, pady=4,
                  cursor="hand2", command=comando).pack(side="left", padx=3)
    ayuda(pie, "Amarillo: pendiente · Rojo: ausente · Gris: descartada o "
               "eliminada · Azul: evento · Blanco: cerrada.").pack(side="right")

    # Los filtros se aplican solos: al escribir o al elegir una opción.
    for var in (st["h_texto"], st["h_estado"], st["h_tipo"], st["h_seg"],
                st["h_desc"]):
        var.trace_add("write", lambda *_: refrescar(st))


def limpiar_filtros(st):
    st["h_texto"].set("")
    st["h_estado"].set("")
    st["h_tipo"].set("Todo")
    st["h_combo_hab"].set("Todas")
    st["h_seg"].set(False)
    st["h_desc"].set(False)
    refrescar(st)


def _habilitacion_elegida(st):
    nombre = st["h_combo_hab"].get()
    for etiqueta, claves in HABILITACIONES_FILTRO:
        if etiqueta == nombre:
            return claves
    return []


def refrescar(st):
    arbol = st["arbol_hist"]
    arbol.delete(*arbol.get_children())
    st["_hist"] = {}
    hab = _habilitacion_elegida(st)
    incluir = st["h_desc"].get()
    tipo = st["h_tipo"].get()
    evaluaciones = db.listar_evaluaciones(
        texto=st["h_texto"].get().strip(), estado=st["h_estado"].get(),
        habilitacion=hab, seguimiento=st["h_seg"].get(),
        incluir_descartadas=incluir, incluir_eliminadas=incluir)
    con_seg = {s["sobre"] for s in db.listar_seguimientos(solo_activos=True)}

    filas = []
    if tipo != "Eventos":
        for ev in evaluaciones:
            filas.append({
                "orden": ev["creado_en"] or "",
                "tipo": "Evaluación", "id": ev["id"],
                "estado": ev["estado"],
                "fecha": ev["fecha_entrevista"],
                "legajo": ev.get("sobre") or ev.get("dni") or "",
                "nombre": ev.get("apellido_nombre") or "",
                "detalle": db.ETIQUETA_ESTADO.get(ev["estado"], ev["estado"]),
                "solicitadas": ", ".join(nombre_corto(c)
                                         for c in ev["solicitadas"]),
                "seguimiento": (ev.get("sobre") or "") in con_seg,
                "evento": False,
            })
    if tipo != "Evaluaciones":
        if not st["h_estado"].get() or st["h_estado"].get() == "":
            for ev in db.listar_eventos(texto=st["h_texto"].get().strip(),
                                        solo_con_seguimiento=st["h_seg"].get()):
                if hab:
                    continue
                filas.append({
                    "orden": ev["creado_en"] or "",
                    "tipo": "Evento", "id": ev["id"], "estado": "",
                    "fecha": ev["fecha"],
                    "legajo": ev.get("sobre") or "",
                    "nombre": ev.get("apellido_nombre") or "",
                    "detalle": ev["tipo"],
                    "solicitadas": (ev.get("detalle") or "").replace("\n", " ")[:160],
                    "seguimiento": (ev.get("sobre") or "") in con_seg,
                    "evento": True,
                })
    filas.sort(key=lambda f: (f["fecha"][-4:], f["fecha"][3:5], f["fecha"][:2]),
               reverse=True)
    for f in filas:
        iid = arbol.insert("", "end", values=(
            f["fecha"], f["tipo"], f["legajo"], f["nombre"], f["detalle"],
            f["solicitadas"], "Sí" if f["seguimiento"] else ""),
            tags=[t for t in (_etiqueta(f),) if t])
        st["_hist"][iid] = f


def _etiqueta(fila):
    """Color de la fila según el estado; el evento tiene el suyo."""
    if fila["evento"]:
        return "evento"
    return {
        "PENDIENTE": "pendiente",
        "AUSENTE": "ausente",
        "DESCARTADA": "descartada",
        "ELIMINADA": "eliminada",
    }.get(fila["estado"], "")


def _seleccion(st):
    sel = st["arbol_hist"].selection()
    if not sel:
        messagebox.showinfo("Historial", "Seleccione una fila.")
        return None
    return st["_hist"].get(sel[0])


def abrir_seleccion(st):
    f = _seleccion(st)
    if not f:
        return
    if f["evento"]:
        _ver_evento(st, f)
        return
    identificacion.abrir(st, f["id"])


def _ver_evento(st, f):
    dialogs.detalle_evento(st["root"], f["id"])


def rectificar_seleccion(st):
    f = _seleccion(st)
    if not f or f["evento"]:
        return
    identificacion.rectificar(st, f["id"])


def reutilizar_seleccion(st):
    f = _seleccion(st)
    if not f or f["evento"]:
        return
    ev = db.obtener_evaluacion(f["id"])
    if not ev:
        return
    if not messagebox.askyesno(
            "Reutilizar resultados",
            f"Se abrirá una evaluación nueva con los resultados de la N°{ev['id']} "
            f"y su misma fecha de entrevista.\n\nSirve para emitir un certificado "
            f"por una habilitación nueva que ya está cubierta por esa evaluación.",
            parent=st["root"]):
        return
    st["evaluacion_id"] = None
    st["rectifica_a"] = None
    st["solicitadas"] = set(ev["solicitadas"])
    st["marcas"] = dict(ev["marcas"])
    identificacion.poner_persona(st, ev)
    st["cargado"] = True
    if st.get("al_cargar"):
        st["al_cargar"](ev)
    if st.get("notebook"):
        st["notebook"].select(1)
    set_status(st, f"Resultados de la N°{ev['id']} cargados en una evaluación "
                   f"nueva. Agregue las habilitaciones que falten.")


def evento_seleccion(st):
    f = _seleccion(st)
    datos = st.get("datos_persona", lambda: {})()
    sobre = f["legajo"] if f else datos.get("sobre", "")
    nombre = f["nombre"] if f else datos.get("apellido_nombre", "")
    dialogs.dialogo_evento(st["root"], st, sobre=sobre or "",
                           dni=datos.get("dni", ""), nombre=nombre or "",
                           autor=st.get("evaluador_nombre", ""),
                           usuario=st.get("usuario", ""))
    refrescar(st)


def reabrir_seleccion(st):
    f = _seleccion(st)
    if not f or f["evento"]:
        return
    ev = db.obtener_evaluacion(f["id"])
    if not ev:
        return
    if ev["estado"] not in ("AUSENTE", "CERRADA"):
        messagebox.showinfo("Reabrir", "Sólo se puede reabrir una evaluación "
                                       "ausente o cerrada.")
        return
    if not messagebox.askyesno(
            "Reabrir",
            f"La evaluación N°{ev['id']} vuelve a quedar pendiente, para "
            f"completarla o corregirla. ¿Continuar?", parent=st["root"]):
        return
    db.cambiar_estado(f["id"], "PENDIENTE")
    refrescar(st)
    set_status(st, f"Evaluación N°{f['id']} reabierta como pendiente.")


def eliminar_seleccion(st):
    f = _seleccion(st)
    if not f or f["evento"]:
        return
    ev = db.obtener_evaluacion(f["id"])
    if not ev:
        return
    motivo = dialogs.motivo_eliminacion(st["root"], ev)
    if not motivo:
        return
    db.eliminar(f["id"], motivo)
    refrescar(st)


def restaurar_seleccion(st):
    f = _seleccion(st)
    if not f or f["evento"]:
        return
    ev = db.obtener_evaluacion(f["id"])
    if not ev or ev["estado"] != "ELIMINADA":
        messagebox.showinfo("Restaurar", "La evaluación seleccionada no está "
                                         "eliminada.")
        return
    db.restaurar(f["id"])
    refrescar(st)
    set_status(st, f"Evaluación N°{f['id']} restaurada.")

