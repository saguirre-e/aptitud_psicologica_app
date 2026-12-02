"""Pestaña 3: resultado, indicaciones, observaciones, adjuntos y certificado."""
import os
import tkinter as tk
from tkinter import messagebox

from config.settings import (COLOR_A, COLOR_ACENTO, COLOR_FONDO, COLOR_NA,
                             COLOR_NEUTRO, COLOR_TARJETA, COLOR_TEXTO_SEC,
                             FONT_BOLD, FONT_NORMAL)
from database import db
from dominio.catalogo import INFORMADAS, estado_nodos, nombre_certificado
from ui import dialogs
from ui.styles import ayuda, set_status, tarjeta

INDICACION_SEGUIMIENTO = ("Mantener disponibilidad y comunicación abierta con el "
                          "CePSO: presentarse a las entrevistas a las que sea "
                          "convocado, responder a las llamadas y comunicaciones "
                          "que se le cursen y prestar colaboración con las "
                          "instancias de seguimiento que el CePSO disponga.")


def crear(frame, st):
    frame.configure(bg=COLOR_FONDO)
    cuerpo = tk.Frame(frame, bg=COLOR_FONDO)
    cuerpo.pack(fill="both", expand=True, padx=10, pady=6)
    cuerpo.columnconfigure(0, weight=3, uniform="c")
    cuerpo.columnconfigure(1, weight=4, uniform="c")
    cuerpo.rowconfigure(0, weight=1)

    izq = tarjeta(cuerpo, "Resultado")
    izq.grid(row=0, column=0, sticky="nsew", padx=(0, 5))
    st["f_resultado"] = tk.Frame(izq, bg=COLOR_TARJETA)
    st["f_resultado"].pack(fill="x")
    st["lbl_estado"] = tk.Label(izq, text="", bg=COLOR_TARJETA,
                                fg=COLOR_ACENTO, font=FONT_BOLD)
    st["lbl_estado"].pack(anchor="w", pady=(8, 2))

    seg = tk.Frame(izq, bg=COLOR_TARJETA)
    seg.pack(fill="x", pady=(8, 2))
    st["seg_var"] = tk.BooleanVar()
    tk.Checkbutton(seg, text="Requiere seguimiento", variable=st["seg_var"],
                   bg=COLOR_TARJETA, font=FONT_NORMAL,
                   command=lambda: _marcar_seguimiento(st)).pack(side="left")
    tk.Button(seg, text="Agregar evento", bd=0, fg=COLOR_ACENTO,
              bg=COLOR_TARJETA, cursor="hand2",
              command=lambda: _evento(st)).pack(side="left", padx=8)
    st["lbl_seg"] = tk.Label(izq, text="", bg=COLOR_TARJETA, fg=COLOR_TEXTO_SEC,
                             font=("Segoe UI", 9), wraplength=380,
                             justify="left")
    st["lbl_seg"].pack(anchor="w")

    adj = tk.Frame(izq, bg=COLOR_TARJETA)
    adj.pack(fill="both", expand=True, pady=(10, 2))
    tk.Label(adj, text="Documentación adjunta", bg=COLOR_TARJETA,
             fg=COLOR_ACENTO, font=FONT_BOLD).pack(anchor="w")
    st["lista_adj"] = tk.Listbox(adj, height=5, font=("Segoe UI", 9),
                                 activestyle="none")
    st["lista_adj"].pack(fill="both", expand=True, pady=2)
    fila_adj = tk.Frame(adj, bg=COLOR_TARJETA)
    fila_adj.pack(fill="x")
    tk.Button(fila_adj, text="Adjuntar", bd=0, cursor="hand2",
              command=lambda: _adjuntar(st)).pack(side="left")
    tk.Button(fila_adj, text="Abrir", bd=0, cursor="hand2",
              command=lambda: _abrir_adjunto(st)).pack(side="left", padx=6)
    tk.Button(fila_adj, text="Quitar", bd=0, cursor="hand2",
              command=lambda: _quitar_adjunto(st)).pack(side="left")

    der = tarjeta(cuerpo, "Indicaciones y observaciones")
    der.grid(row=0, column=1, sticky="nsew", padx=(5, 0))
    fila_ind = tk.Frame(der, bg=COLOR_TARJETA)
    fila_ind.pack(fill="x", pady=(6, 0))
    tk.Label(fila_ind, text="Indicaciones (van al certificado)",
             bg=COLOR_TARJETA, fg=COLOR_ACENTO,
             font=("Segoe UI", 9, "bold")).pack(side="left")
    tk.Button(fila_ind, text="+ Seguimiento", bd=0, fg=COLOR_ACENTO,
              bg=COLOR_TARJETA, cursor="hand2",
              command=lambda: _insertar_seguimiento(st)).pack(side="right")
    st["txt_indic"] = _area(der, height=6)
    st["txt_obs"] = _bloque(der, "Observaciones internas (no van al certificado)")
    st["txt_conf"] = _bloque(der,
                             "Observaciones confidenciales (sólo el CePSO)")

    pie = tk.Frame(frame, bg=COLOR_FONDO)
    pie.pack(fill="x", padx=12, pady=(0, 8))
    st["btn_cert"] = tk.Button(pie, text="Generar certificado", bg=COLOR_ACENTO,
                               fg="white", bd=0, padx=14, pady=4,
                               command=lambda: generar_certificado(st))
    st["btn_cert"].pack(side="left")
    st["btn_ver"] = tk.Button(pie, text="Abrir certificado", bd=0, padx=12,
                              pady=4, command=lambda: abrir_certificado(st))
    st["btn_ver"].pack(side="left")
    st["btn_ver"].config(state="disabled")

    st["al_mostrar"] = lambda: refrescar(st)
    refrescar(st)


def _area(parent, height=5):
    texto = tk.Text(parent, height=height, wrap="word", font=FONT_NORMAL)
    texto.pack(fill="both", expand=True)
    return texto


def _bloque(parent, titulo):
    tk.Label(parent, text=titulo, bg=COLOR_TARJETA, fg=COLOR_ACENTO,
             font=("Segoe UI", 9, "bold")).pack(anchor="w", pady=(6, 2))
    return _area(parent)


def _insertar_seguimiento(st):
    actual = st["txt_indic"].get("1.0", "end").strip()
    if INDICACION_SEGUIMIENTO in actual:
        return
    if actual:
        st["txt_indic"].insert("end", "\n" + INDICACION_SEGUIMIENTO)
    else:
        st["txt_indic"].insert("1.0", INDICACION_SEGUIMIENTO)


def _textos(st):
    return {"indicaciones": st["txt_indic"].get("1.0", "end").strip(),
            "observaciones": st["txt_obs"].get("1.0", "end").strip(),
            "observ_confidenciales": st["txt_conf"].get("1.0", "end").strip()}


def textos_actuales(st):
    """Los textos de esta pestaña, para guardarlos con la evaluación."""
    try:
        return _textos(st)
    except Exception:
        return {}


def refrescar(st):
    for w in st["f_resultado"].winfo_children():
        w.destroy()
    solicitadas = st.get("solicitadas") or set()
    estados = estado_nodos(st.get("marcas") or {})
    if not solicitadas:
        ayuda(st["f_resultado"], "Sin habilitaciones solicitadas todavía.",
              wraplength=380).pack(anchor="w", pady=4)
    for nodo, items in INFORMADAS.items():
        for clave, nombre, _rol in items:
            if clave not in solicitadas:
                continue
            letra = estados.get(nodo, {}).get("letra", "")
            color = {"A": COLOR_A, "NA": COLOR_NA}.get(letra, "#5f6368")
            fila = tk.Frame(st["f_resultado"], bg=COLOR_TARJETA)
            fila.pack(fill="x", pady=1)
            tk.Label(fila, text="■", fg=color, bg=COLOR_TARJETA,
                     font=("Segoe UI", 11)).pack(side="left")
            tk.Label(fila, text=nombre_certificado(clave), bg=COLOR_TARJETA,
                     anchor="w", justify="left", wraplength=300,
                     font=FONT_NORMAL).pack(side="left", fill="x", expand=True)
            tk.Label(fila, text=letra or "—", fg=color, bg=COLOR_TARJETA,
                     font=FONT_BOLD, width=4).pack(side="right")

    estado = st.get("estado_eval") or ""
    st["lbl_estado"].config(
        text=f"Estado: {db.ETIQUETA_ESTADO.get(estado, 'sin guardar')}",
        fg=COLOR_ACENTO)
    activo = db.seguimiento_activo(_sobre(st)) if _sobre(st) else None
    pendiente = st.get("seg_pendiente")
    if pendiente is None:
        st["seg_var"].set(bool(activo))
    else:
        st["seg_var"].set(bool(pendiente))
    if not _sobre(st):
        texto = "Identifique a la persona primero."
    elif pendiente is True and not activo:
        texto = "Se activará el seguimiento al guardar la evaluación."
    elif pendiente is False and activo:
        texto = "Se cerrará el seguimiento al guardar la evaluación."
    elif activo:
        texto = (f"Seguimiento abierto el {activo['abierto_en']}. Los eventos se "
                 "consultan en el historial de la persona.")
    else:
        texto = "Sin seguimiento activo."
    st["lbl_seg"].config(text=texto)
    _cargar_textos(st)
    _cargar_adjuntos(st)
    puede = estado == "CERRADA"
    st["btn_cert"].config(state="normal" if puede else "disabled")
    existe = _ruta_certificado(st)
    st["btn_ver"].config(state="normal" if (puede and os.path.isfile(existe))
                         else "disabled")


def _sobre(st):
    try:
        return st["datos_persona"]().get("sobre", "")
    except Exception:
        return ""


def _cargar_textos(st):
    ev = st.get("evaluacion_id")
    if st.get("_textos_de", "inicial") == ev:
        return
    st["_textos_de"] = ev
    datos = db.obtener_evaluacion(ev) if ev else None
    for clave, widget in (("indicaciones", st["txt_indic"]),
                          ("observaciones", st["txt_obs"]),
                          ("observ_confidenciales", st["txt_conf"])):
        widget.delete("1.0", "end")
        if datos and datos.get(clave):
            widget.insert("1.0", datos[clave])


def _cargar_adjuntos(st):
    st["lista_adj"].delete(0, "end")
    st["_adj"] = []
    ev = st.get("evaluacion_id")
    if not ev:
        return
    for a in db.listar_adjuntos(ev):
        st["_adj"].append(a)
        st["lista_adj"].insert("end", f"{a['nombre']}  ({a['subido_en'][:10]})")


def _adjuntar(st):
    ev = st.get("evaluacion_id")
    if dialogs.adjuntar(st["root"], ev, st.get("evaluador_nombre", "")):
        _cargar_adjuntos(st)


def _abrir_adjunto(st):
    sel = st["lista_adj"].curselection()
    if not sel:
        return
    ruta = st["_adj"][sel[0]]["ruta"]
    if os.path.isfile(ruta):
        os.startfile(ruta)
    else:
        messagebox.showwarning("Adjuntos", "El archivo ya no está en la carpeta.")


def _quitar_adjunto(st):
    sel = st["lista_adj"].curselection()
    if not sel:
        return
    adj = st["_adj"][sel[0]]
    if not messagebox.askyesno("Adjuntos", f"¿Quitar «{adj['nombre']}»?",
                               parent=st["root"]):
        return
    ruta = db.borrar_adjunto(adj["id"])
    if ruta and os.path.isfile(ruta):
        try:
            os.remove(ruta)
        except OSError:
            pass
    _cargar_adjuntos(st)


def _marcar_seguimiento(st):
    """Sólo marca la intención: se aplica al guardar la evaluación."""
    if not _sobre(st):
        st["seg_var"].set(False)
        messagebox.showwarning("Seguimiento", "Identifique a la persona primero.")
        return
    st["seg_pendiente"] = bool(st["seg_var"].get())
    refrescar(st)


def aplicar_seguimiento(st):
    """Aplica el cambio pendiente del checkbox. Se llama al guardar."""
    if st.get("seg_pendiente") is None:
        return
    sobre = _sobre(st)
    activo = db.seguimiento_activo(sobre)
    if st["seg_pendiente"] and not activo:
        datos = st["datos_persona"]()
        db.abrir_seguimiento(sobre, datos.get("dni"), datos.get("apellido_nombre"),
                             motivo="Marcado en la evaluación")
    elif not st["seg_pendiente"] and activo:
        db.cerrar_seguimiento(activo["id"], "Sin necesidad de seguimiento")
    st["seg_pendiente"] = None


def _evento(st):
    datos = st["datos_persona"]()
    dialogs.dialogo_evento(st["root"], st, sobre=datos.get("sobre", ""),
                           dni=datos.get("dni", ""),
                           nombre=datos.get("apellido_nombre", ""),
                           autor=st.get("evaluador_nombre", ""),
                           usuario=st.get("usuario", ""))
    refrescar(st)


def guardar_campos(st):
    if not st.get("evaluacion_id"):
        messagebox.showinfo("Guardar", "Guarde primero la evaluación en la "
                                       "pestaña 2.")
        return
    datos = st["datos_persona"]()
    datos.update(_textos(st))
    datos["evaluador"] = st.get("evaluador_nombre", "")
    datos["matricula"] = st.get("evaluador_matricula", "")
    datos["usuario_windows"] = st.get("usuario", "")
    estado = st.get("estado_eval") or "PENDIENTE"
    db.guardar_evaluacion(datos, st.get("solicitadas") or set(),
                          st.get("marcas") or {}, st["evaluacion_id"], estado)
    st["_textos_de"] = st["evaluacion_id"]
    set_status(st, "Indicaciones y observaciones guardadas.")


def _ruta_certificado(st):
    from config.settings import CERT_DIR
    ev = st.get("evaluacion_id")
    if not ev:
        return ""
    datos = st["datos_persona"]()
    base = datos.get("sobre") or datos.get("dni")
    return os.path.join(CERT_DIR, f"certificado_{base}_{ev}.pdf")


def generar_certificado(st):
    ev = st.get("evaluacion_id")
    if not ev:
        return
    guardar_campos(st)
    from reports.certificado_pdf import generar_pdf
    ruta = generar_pdf(ev)
    if ruta:
        refrescar(st)
        set_status(st, f"Certificado generado: {ruta}")
        try:
            os.startfile(ruta)
        except OSError:
            pass


def abrir_certificado(st):
    ruta = _ruta_certificado(st)
    if ruta and os.path.isfile(ruta):
        os.startfile(ruta)


def limpiar(st):
    for widget in (st.get("txt_indic"), st.get("txt_obs"), st.get("txt_conf")):
        if widget is not None:
            widget.delete("1.0", "end")
    st["_textos_de"] = None
    st["estado_eval"] = ""
    st["seg_pendiente"] = None
    refrescar(st)

