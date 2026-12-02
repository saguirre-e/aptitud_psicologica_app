"""Pestaña 1: identificación de la persona y evaluaciones anteriores."""
import tkinter as tk
from datetime import date
from tkinter import messagebox, ttk

from config.settings import (COLOR_ACENTO, COLOR_EVENTO, COLOR_FONDO,
                             COLOR_TARJETA, FONT_BOLD, FONT_NORMAL)
from database import db
from database.snapshot_loader import buscar_por_dni, buscar_por_sobre, mes_vigente
from dominio.catalogo import nombre_corto
from ui.styles import ayuda, set_status, tarjeta

CAMPOS = (
    (("apellido_nombre", "Apellido y nombre", 38),
     ("sobre", "Legajo", 12), ("dni", "DNI", 14)),
    (("fecha_nacimiento", "Fecha de nacimiento", 14), ("edad", "Edad", 6)),
    (("gerencia", "Gerencia", 48), ("zona", "Zona", 18)),
    (("organizacion", "Organización", 48),
     ("puesto", "Puesto de trabajo", 48)),
)

# lista plana de campos, para leer y escribir los datos de la persona
CAMPOS_PLANOS = [(clave, etiqueta, ancho)
                 for fila in CAMPOS for clave, etiqueta, ancho in fila]


def fecha_visible(valor):
    """Convierte 1988-08-20 (padrón) a 20/08/1988 (uso local)."""
    valor = (valor or "").strip()
    if len(valor) == 10 and valor[4] == "-" and valor[7] == "-":
        return f"{valor[8:10]}/{valor[5:7]}/{valor[0:4]}"
    return valor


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
    for fila in CAMPOS:
        linea = tk.Frame(ficha, bg=COLOR_TARJETA)
        linea.pack(fill="x", anchor="w", pady=3)
        for clave, etiqueta, ancho in fila:
            grupo = tk.Frame(linea, bg=COLOR_TARJETA)
            grupo.pack(side="left", padx=(8, 22))
            tk.Label(grupo, text=etiqueta, bg=COLOR_TARJETA, anchor="w",
                     font=FONT_NORMAL).pack(side="left", padx=(0, 6))
            var = st["vars"].setdefault(clave, tk.StringVar())
            tk.Entry(grupo, textvariable=var, width=ancho).pack(side="left")

    fecha = tarjeta(frame, "Entrevista")
    fecha.pack(fill="x", padx=12, pady=6)
    tk.Label(fecha, text="Fecha de la evaluación", bg=COLOR_TARJETA).grid(
        row=0, column=0, sticky="w", padx=8, pady=4)
    st["fecha_eval"] = tk.StringVar(value=date.today().strftime("%d/%m/%Y"))
    tk.Entry(fecha, textvariable=st["fecha_eval"], width=14).grid(
        row=0, column=1, sticky="w", padx=6)

    previas = tarjeta(frame, "Historial de la persona")
    previas.pack(fill="x", padx=12, pady=(6, 10))
    st["f_previas"] = previas
    st["arbol_previas"] = ttk.Treeview(
        previas, columns=("fecha", "tipo", "detalle", "habilitaciones"),
        show="headings", height=4)
    for col, titulo, ancho in (("fecha", "Fecha", 90), ("tipo", "Tipo", 90),
                               ("detalle", "Estado / evento", 160),
                               ("habilitaciones", "Habilitaciones", 520)):
        st["arbol_previas"].heading(col, text=titulo)
        st["arbol_previas"].column(col, width=ancho, anchor="w")
    st["arbol_previas"].pack(fill="x", pady=(2, 4))
    st["arbol_previas"].bind("<Double-1>", lambda e: ver_detalle(st))
    st["arbol_previas"].tag_configure("evento", background=COLOR_EVENTO)
    st["_previas"] = {}
    tk.Button(previas, text="Ver detalle", bd=0, cursor="hand2",
              command=lambda: ver_detalle(st)).pack(side="left")
    tk.Button(previas, text="Ver historial completo", bd=0, cursor="hand2",
              command=lambda: st["notebook"].select(3)).pack(side="left",
                                                             padx=8)


def limpiar_previas(st):
    arbol = st.get("arbol_previas")
    if arbol is not None:
        arbol.delete(*arbol.get_children())
    vacio = st.pop("lbl_previas_vacio", None)
    if vacio is not None:
        vacio.destroy()
    st["_previas"] = {}


def _fijar(st, datos):
    for clave, _etiqueta, _ancho in CAMPOS_PLANOS:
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
    for clave, _etiqueta, _ancho in CAMPOS_PLANOS:
        st["vars"].setdefault(clave, tk.StringVar()).set(datos.get(clave) or "")
    st["vars"]["fecha_nacimiento"].set(
        fecha_visible(st["vars"]["fecha_nacimiento"].get()))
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
    datos = {clave: st["vars"][clave].get().strip()
             for clave, _etiqueta, _ancho in CAMPOS_PLANOS}
    datos["mes_snapshot"] = st.get("mes_snapshot", tk.StringVar()).get()
    datos["fecha_entrevista"] = st["fecha_eval"].get().strip()
    return datos


def poner_persona(st, datos):
    """Carga una evaluación existente en la pantalla."""
    for clave, _etiqueta, _ancho in CAMPOS_PLANOS:
        st["vars"].setdefault(clave, tk.StringVar()).set(datos.get(clave) or "")
    st["vars"]["fecha_nacimiento"].set(
        fecha_visible(st["vars"]["fecha_nacimiento"].get()))
    st.setdefault("mes_snapshot", tk.StringVar()).set(datos.get("mes_snapshot") or "")
    st["fecha_eval"].set(datos.get("fecha_entrevista") or
                         date.today().strftime("%d/%m/%Y"))
    st["modo"].set("existente")
    if st["lbl_modo"]:
        st["lbl_modo"].config(text=f"Evaluación N°{datos['id']} · "
                                   f"{db.ETIQUETA_ESTADO.get(datos['estado'])}")


def cargar_previas(st):
    """Historial de solo lectura: evaluaciones y eventos de la persona."""
    limpiar_previas(st)
    sobre = st["vars"]["sobre"].get().strip()
    dni = st["vars"]["dni"].get().strip()
    if not sobre and not dni:
        return
    filas = db.listar_evaluaciones(texto=sobre or dni, incluir_descartadas=False)
    filas = [f for f in filas
             if (sobre and (f.get("sobre") or "") == sobre)
             or (not sobre and dni and (f.get("dni") or "") == dni)]
    orden = []
    for f in filas:
        orden.append({
            "fecha": f["fecha_entrevista"],
            "valores": (f["fecha_entrevista"], "Evaluación",
                        db.ETIQUETA_ESTADO.get(f["estado"], f["estado"]),
                        ", ".join(nombre_corto(c) for c in f["solicitadas"])),
            "detalle": {"tipo": "evaluacion", "id": f["id"]},
            "tags": (),
        })
    if sobre:
        for e in db.eventos_de(sobre):
            orden.append({
                "fecha": e["fecha"],
                "valores": (e["fecha"], "Evento", e["tipo"],
                            (e.get("detalle") or "").replace("\n", " ")[:120]),
                "detalle": {"tipo": "evento", "id": e["id"]},
                "tags": ("evento",),
            })
    orden.sort(key=lambda r: (r["fecha"][-4:], r["fecha"][3:5], r["fecha"][:2]),
               reverse=True)
    for r in orden:
        iid = st["arbol_previas"].insert("", "end", values=r["valores"],
                                        tags=r["tags"])
        st["_previas"][iid] = r["detalle"]
    if not st["_previas"]:
        st["lbl_previas_vacio"] = ayuda(
            st["f_previas"], "Sin evaluaciones ni eventos anteriores.")
        st["lbl_previas_vacio"].pack(anchor="w", padx=6, pady=(2, 4))


def ver_detalle(st):
    """Modal de solo lectura con el detalle de la fila elegida."""
    sel = st["arbol_previas"].selection()
    if not sel:
        messagebox.showinfo("Historial", "Seleccione una fila.")
        return
    ref = st["_previas"].get(sel[0])
    if not ref:
        return
    from ui import dialogs
    if ref["tipo"] == "evento":
        dialogs.detalle_evento(st["root"], ref["id"])
    else:
        dialogs.detalle_evaluacion(st["root"], ref["id"])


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

