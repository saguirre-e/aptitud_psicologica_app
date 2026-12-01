"""Pestaña 2: árbol de habilitaciones solicitadas y árbol de resultados."""
import tkinter as tk
from datetime import date
from tkinter import messagebox

from config.settings import (COLOR_A, COLOR_A_DERIVADO, COLOR_ACENTO,
                             COLOR_BORDE, COLOR_FONDO, COLOR_NA,
                             COLOR_NA_DERIVADO, COLOR_NEUTRO, COLOR_TARJETA,
                             COLOR_TEXTO_SEC, FONT_NODO, FONT_NODO_CHICO,
                             FONT_NORMAL)
from database import db
from dominio.catalogo import (FILAS, NODOS, estado_nodos, conflicto,
                              informadas_de)
from ui.styles import ayuda, set_status, tarjeta


def crear(frame, st):
    frame.configure(bg=COLOR_FONDO)
    st.setdefault("solicitadas", set())
    st.setdefault("marcas", {})
    st.setdefault("evaluacion_id", None)
    st.setdefault("rectifica_a", None)

    barra = tk.Frame(frame, bg=COLOR_FONDO)
    barra.pack(fill="x", padx=12, pady=(8, 2))
    tk.Label(barra, text="Lo que pidió Desarrollo Humano", font=("Segoe UI", 10, "bold"),
             bg=COLOR_FONDO, fg=COLOR_ACENTO).pack(side="left")
    st["lbl_resumen"] = tk.Label(barra, text="", bg=COLOR_FONDO,
                                 fg=COLOR_TEXTO_SEC, font=("Segoe UI", 9))
    st["lbl_resumen"].pack(side="left", padx=12)
    tk.Button(barra, text="Limpiar marcas", bd=0, bg=COLOR_FONDO,
              fg=COLOR_ACENTO, cursor="hand2",
              command=lambda: limpiar_marcas(st)).pack(side="right", padx=4)

    cuerpo = tk.Frame(frame, bg=COLOR_FONDO)
    cuerpo.pack(fill="both", expand=True, padx=10, pady=4)
    cuerpo.columnconfigure(0, weight=1, uniform="col")
    cuerpo.columnconfigure(1, weight=1, uniform="col")
    cuerpo.rowconfigure(0, weight=1)

    izquierda = tarjeta(cuerpo, "1 · Solicitadas")
    izquierda.grid(row=0, column=0, sticky="nsew", padx=(0, 5))
    st["arbol_izq"] = tk.Frame(izquierda, bg=COLOR_TARJETA)
    st["arbol_izq"].pack(fill="x", pady=(2, 4))
    st["panel_items"] = tk.Frame(izquierda, bg=COLOR_TARJETA)
    st["panel_items"].pack(fill="both", expand=True)
    ayuda(izquierda, "Clic en un nodo para incluirlo. PT15 e Izaje abren su lista "
                     "de habilitaciones.", wraplength=520).pack(anchor="w",
                                                               pady=(4, 0))

    derecha = tarjeta(cuerpo, "2 · Resultado por nodo")
    derecha.grid(row=0, column=1, sticky="nsew", padx=(5, 0))
    st["arbol_der"] = tk.Frame(derecha, bg=COLOR_TARJETA)
    st["arbol_der"].pack(fill="x", pady=(2, 4))
    _leyenda(derecha)

    pie = tk.Frame(frame, bg=COLOR_FONDO)
    pie.pack(fill="x", padx=12, pady=(2, 8))
    tk.Button(pie, text="Guardar como pendiente", bd=0, padx=12, pady=4,
              command=lambda: guardar(st, "PENDIENTE")).pack(side="left")
    tk.Button(pie, text="Marcar ausente", bd=0, padx=12, pady=4,
              command=lambda: marcar_ausente(st)).pack(side="left", padx=6)
    tk.Button(pie, text="Cerrar evaluación", bg=COLOR_ACENTO, fg="white", bd=0,
              padx=14, pady=4,
              command=lambda: guardar(st, "CERRADA")).pack(side="left", padx=6)
    st["lbl_estado_eval"] = tk.Label(pie, text="", bg=COLOR_FONDO,
                                     fg=COLOR_TEXTO_SEC)
    st["lbl_estado_eval"].pack(side="right")

    _refrescar_todo(st)

# ------------------------------------------------------------------ dibujo
def _boton_nodo(parent, nodo, texto, color_fondo, color_texto, comando,
                fila, columna, columnspan=1):
    b = tk.Button(parent, text=texto, bg=color_fondo, fg=color_texto,
                  activebackground=color_fondo, activeforeground=color_texto,
                  bd=1, relief="solid", font=FONT_NODO, justify="center",
                  wraplength=230, cursor="hand2", command=comando)
    b.grid(row=fila, column=columna, columnspan=columnspan, sticky="nsew",
           padx=3, pady=3, ipady=3)
    return b


def _arbol(parent, modo, st):
    for w in parent.winfo_children():
        w.destroy()
    parent.columnconfigure(0, weight=1, uniform="n")
    parent.columnconfigure(1, weight=1, uniform="n")
    estados = estado_nodos(st["marcas"])
    for i, (izq, der) in enumerate(FILAS):
        for j, nodo in enumerate((izq, der)):
            if not nodo:
                continue
            if modo == "izq":
                color, texto = _aspecto_solicitado(st, nodo)
                tinta = "white" if color == COLOR_ACENTO else "#1f1f1f"
                _boton_nodo(parent, nodo, texto, color, tinta,
                            lambda n=nodo: clic_solicitada(st, n), i, j,
                            columnspan=2 if (izq and not der) else 1)
            else:
                letra = estados[nodo]["letra"]
                derivado = letra and st["marcas"].get(nodo) != letra
                if not letra:
                    color, tinta = COLOR_NEUTRO, "#5f6368"
                elif letra == "A":
                    color, tinta = ((COLOR_A_DERIVADO, "#1e5c31") if derivado
                                    else (COLOR_A, "white"))
                else:
                    color, tinta = ((COLOR_NA_DERIVADO, "#8a1f1f") if derivado
                                    else (COLOR_NA, "white"))
                texto = NODOS[nodo]["nombre"]
                if letra:
                    texto += f"  ·  {letra}" + (" prop." if derivado else "")
                    if estados[nodo].get("conflicto"):
                        texto += " ⚠"
                    texto += ""
                else:
                    texto += "  ·  —"
                _boton_nodo(parent, nodo, texto, color, tinta,
                            lambda n=nodo: ciclar(st, n), i, j,
                            columnspan=2 if (izq and not der) else 1)


def _nodos_solicitados(st):
    """Nodos con al menos una habilitación solicitada."""
    pedidas = st["solicitadas"]
    return {nodo for nodo in NODOS
            if any(i[0] in pedidas for i in informadas_de(nodo))}


def _aspecto_solicitado(st, nodo):
    items = informadas_de(nodo)
    marcadas = [i for i in items if i[0] in st["solicitadas"]]
    texto = NODOS[nodo]["nombre"]
    if len(items) > 1:
        texto += f"  {len(marcadas)}/{len(items)}"
    if marcadas:
        return COLOR_ACENTO, texto + ("  ✓" if len(items) == 1 else "")
    return COLOR_TARJETA, texto


def _leyenda(parent):
    marco = tk.Frame(parent, bg=COLOR_TARJETA)
    marco.pack(fill="x", pady=(6, 0))
    for color, texto in ((COLOR_A, "Apto"), (COLOR_A_DERIVADO, "Apto por propagación"),
                         (COLOR_NA, "No apto"), (COLOR_NA_DERIVADO, "No apto por propagación"),
                         (COLOR_NEUTRO, "Indeterminado")):
        tk.Label(marco, text="  ", bg=color, bd=1, relief="solid").pack(side="left")
        tk.Label(marco, text=texto, bg=COLOR_TARJETA, fg=COLOR_TEXTO_SEC,
                 font=FONT_NODO_CHICO).pack(side="left", padx=(2, 8))
    ayuda(parent, "Clic: verde → rojo → sin marcar. El verde baja y el rojo sube; "
                  "si hay contradicción, se pide quitar la marca que la provoca.",
          wraplength=520).pack(anchor="w", pady=(4, 0))


def _refrescar_todo(st):
    _arbol(st["arbol_izq"], "izq", st)
    _arbol(st["arbol_der"], "der", st)
    _panel_items(st)
    pedidas = len(st["solicitadas"])
    con = sum(1 for n in _nodos_solicitados(st)
              if estado_nodos(st["marcas"])[n]["letra"])
    st["lbl_resumen"].config(text=f"{pedidas} habilitación(es) solicitada(s) · "
                                  f"{con} de {len(_nodos_solicitados(st))} "
                                  f"nodo(s) con resultado")
    ev = st.get("evaluacion_id")
    st["lbl_estado_eval"].config(
        text=(f"Evaluación N°{ev} guardada" if ev else "Sin guardar"))


def _panel_items(st):
    for w in st["panel_items"].winfo_children():
        w.destroy()
    st["chk_items"] = {}
    seleccionado = st.get("nodo_abierto")
    if not seleccionado:
        nodos = [n for n in NODOS if len(informadas_de(n)) > 1]
        ayuda(st["panel_items"],
              "Las habilitaciones de " + ", ".join(NODOS[n]["nombre"] for n in nodos)
              + " se eligen al hacer clic en el nodo.").pack(anchor="w", padx=6,
                                                            pady=(6, 0))
        return
    tk.Label(st["panel_items"],
             text=f"Habilitaciones de {NODOS[seleccionado]['nombre']}",
             bg=COLOR_TARJETA, fg=COLOR_ACENTO,
             font=("Segoe UI", 9, "bold")).pack(anchor="w", padx=6, pady=(4, 2))
    for clave, nombre, _rol in informadas_de(seleccionado):
        var = tk.BooleanVar(value=clave in st["solicitadas"])
        chk = tk.Checkbutton(st["panel_items"], text=nombre, variable=var,
                             bg=COLOR_TARJETA, anchor="w", font=FONT_NORMAL,
                             command=lambda c=clave, v=var: _marcar_item(st, c,
                                                                         v.get()))
        chk.pack(anchor="w", padx=12)
        st["chk_items"][clave] = var


# ------------------------------------------------------------------ clics
def clic_solicitada(st, nodo):
    items = informadas_de(nodo)
    if len(items) == 1:
        clave = items[0][0]
        if clave in st["solicitadas"]:
            st["solicitadas"].discard(clave)
            st["nodo_abierto"] = None
        else:
            st["solicitadas"].add(clave)
        _refrescar_todo(st)
        return
    st["nodo_abierto"] = None if st.get("nodo_abierto") == nodo else nodo
    _refrescar_todo(st)


def _marcar_item(st, clave, activo):
    if activo:
        st["solicitadas"].add(clave)
    else:
        st["solicitadas"].discard(clave)
    _refrescar_todo(st)
    set_status(st, f"{len(st['solicitadas'])} habilitación(es) solicitada(s).")


def ciclar(st, nodo):
    marcas = st["marcas"]
    estado = estado_nodos(marcas)[nodo]
    letra = estado["letra"]
    if not letra:
        marcas[nodo] = "A"
    elif letra == "A":
        if marcas.get(nodo) == "A":
            marcas[nodo] = "NA"
        else:
            origen = estado["origen"]
            if not messagebox.askyesno(
                    "Propagación",
                    f"El Apto de {NODOS[nodo]['nombre']} viene de "
                    f"{NODOS[origen]['nombre']}.\n\n"
                    f"Para marcarlo No apto hay que quitar el Apto de "
                    f"{NODOS[origen]['nombre']}. ¿Continuar?", parent=st["root"]):
                return
            marcas.pop(origen, None)
            marcas[nodo] = "NA"
    else:
        if marcas.get(nodo) == "NA":
            marcas.pop(nodo, None)
        else:
            origen = estado["origen"]
            if not messagebox.askyesno(
                    "Propagación",
                    f"El No apto de {NODOS[nodo]['nombre']} viene de "
                    f"{NODOS[origen]['nombre']}.\n\n"
                    f"Para dejarlo sin marcar hay que quitar el No apto de "
                    f"{NODOS[origen]['nombre']}. ¿Continuar?", parent=st["root"]):
                return
            marcas.pop(origen, None)
            marcas.pop(nodo, None)

    choque = conflicto(marcas)
    if choque:
        arriba, abajo = choque
        marcas.pop(abajo, None) if marcas.get(arriba) == "A" else marcas.pop(arriba, None)
        messagebox.showwarning(
            "Contradicción",
            f"No se puede tener Apto en {NODOS[arriba]['nombre']} y No apto en "
            f"{NODOS[abajo]['nombre']}: el primero exige más requisitos.",
            parent=st["root"])
    _refrescar_todo(st)


def limpiar_marcas(st):
    if not st["marcas"]:
        return
    if messagebox.askyesno("Limpiar", "¿Quitar todas las marcas de resultado?",
                           parent=st["root"]):
        st["marcas"].clear()
        _refrescar_todo(st)


refrescar = _refrescar_todo


# ----------------------------------------------------------------- guardar
def _validar_persona(st):
    datos = st["datos_persona"]() if st.get("datos_persona") else {}
    if not (datos.get("sobre") or datos.get("dni")):
        messagebox.showwarning("Falta la identificación",
                               "Complete el legajo o el DNI en la pestaña 1.")
        return None
    if not datos.get("apellido_nombre"):
        messagebox.showwarning("Falta el nombre",
                               "Complete el apellido y nombre en la pestaña 1.")
        return None
    try:
        date(*reversed([int(x) for x in datos["fecha_entrevista"].split("/")]))
    except Exception:
        messagebox.showwarning("Fecha",
                               "La fecha de la entrevista debe ser dd/mm/aaaa.")
        return None
    return datos


def guardar(st, estado):
    datos = _validar_persona(st)
    if not datos:
        return
    if not st["solicitadas"]:
        messagebox.showwarning("Solicitadas",
                               "Marque al menos una habilitación solicitada.")
        return
    if estado == "CERRADA":
        faltan = [n for n in _nodos_solicitados(st)
                  if not estado_nodos(st["marcas"])[n]["letra"]]
        if faltan:
            messagebox.showwarning(
                "Falta el resultado",
                "Para cerrar, todos los nodos solicitados tienen que tener "
                "resultado. Falta:\n\n" +
                "\n".join("· " + NODOS[n]["nombre"] for n in sorted(faltan)) +
                "\n\nSi falta información, guárdela como pendiente.")
            return

    # duplicado del mismo día
    if not st.get("evaluacion_id") and not st.get("rectifica_a"):
        similares = db.buscar_similar(datos["sobre"], datos["fecha_entrevista"])
        if similares:
            otra = similares[0]
            if messagebox.askyesno(
                    "Evaluación repetida",
                    f"Ya hay una evaluación de esta persona en la misma fecha "
                    f"(N°{otra['id']}).\n\n¿Es una rectificación? La anterior "
                    f"quedará descartada.", parent=st["root"]):
                st["rectifica_a"] = otra["id"]
            else:
                return

    datos["evaluador"] = st.get("evaluador_nombre", "")
    datos["matricula"] = st.get("evaluador_matricula", "")
    datos["usuario_windows"] = st.get("usuario", "")
    datos["indicaciones"] = st.get("indicaciones", tk.StringVar()).get().strip()
    datos["observaciones"] = st.get("observaciones", tk.StringVar()).get().strip()
    datos["observ_confidenciales"] = st.get(
        "observ_confidenciales", tk.StringVar()).get().strip()
    datos["rectifica_a"] = st.get("rectifica_a")

    try:
        nuevo = db.guardar_evaluacion(datos, st["solicitadas"], st["marcas"],
                                      st.get("evaluacion_id"), estado)
    except Exception as e:
        messagebox.showerror("Base de datos", f"No se pudo guardar:\n{e}")
        return
    st["evaluacion_id"] = nuevo
    if st.get("al_guardar"):
        st["al_guardar"](nuevo, estado)
    _refrescar_todo(st)
    etiqueta = db.ETIQUETA_ESTADO.get(estado, estado).lower()
    set_status(st, f"Evaluación N°{nuevo} guardada como {etiqueta}.")
    if estado == "CERRADA" and st.get("notebook"):
        st["notebook"].select(2)


def marcar_ausente(st):
    datos = _validar_persona(st)
    if not datos:
        return
    if not messagebox.askyesno(
            "Marcar ausente",
            "¿Confirmar que la persona no se presentó?\n\n"
            "Queda registrada como ausente, para la métrica de presentismo.",
            parent=st["root"]):
        return
    datos["evaluador"] = st.get("evaluador_nombre", "")
    datos["matricula"] = st.get("evaluador_matricula", "")
    datos["usuario_windows"] = st.get("usuario", "")
    datos["rectifica_a"] = None
    try:
        nuevo = db.guardar_evaluacion(datos, st["solicitadas"], st["marcas"],
                                      st.get("evaluacion_id"), "AUSENTE")
    except Exception as e:
        messagebox.showerror("Base de datos", f"No se pudo guardar:\n{e}")
        return
    st["evaluacion_id"] = nuevo
    _refrescar_todo(st)
    set_status(st, f"Evaluación N°{nuevo} marcada como ausente.")




