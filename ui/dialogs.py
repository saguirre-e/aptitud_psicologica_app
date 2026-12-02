"""Ventanas secundarias: perfil del evaluador, motivo de baja, evento y adjuntos."""
import os
import tkinter as tk
from datetime import date
from tkinter import filedialog, messagebox, ttk

from config.settings import ADJUNTOS_DIR, COLOR_ACENTO, COLOR_TARJETA
from database import db
from database.snapshot_loader import buscar_por_dni, buscar_por_sobre, mes_vigente
from ui.styles import tarjeta

MOTIVOS_ELIMINACION = ["Carga de prueba", "Persona equivocada", "Cargado por error",
                       "Duplicado", "Otro"]
TIPOS_EVENTO = ["Comunicación", "Entrevista", "Suceso o noticia", "Nota", "Otro"]


def _campo(parent, etiqueta, fila, valor="", ancho=34):
    tk.Label(parent, text=etiqueta, bg=COLOR_TARJETA).grid(
        row=fila, column=0, sticky="w", padx=10, pady=3)
    var = tk.StringVar(value=valor or "")
    tk.Entry(parent, textvariable=var, width=ancho).grid(
        row=fila, column=1, sticky="w", padx=6, pady=3)
    return var


def perfil_evaluador(parent, usuario, actual=None):
    """Nombre y matrícula del profesional. Devuelve {'nombre','matricula'} o None."""
    top = tk.Toplevel(parent)
    top.title("Datos del profesional")
    top.grab_set()
    marco = tarjeta(top, "Quién firma los certificados")
    marco.pack(padx=12, pady=10, fill="both")
    tk.Label(marco, text=f"Usuario de Windows: {usuario}", bg=COLOR_TARJETA,
             fg="#5f6368", font=("Segoe UI", 9)).grid(
        row=0, column=0, columnspan=2, sticky="w", padx=10, pady=(2, 6))
    nombre = _campo(marco, "Nombre y apellido", 1, (actual or {}).get("nombre"))
    matricula = _campo(marco, "Matrícula profesional", 2,
                       (actual or {}).get("matricula"))
    tk.Label(marco, text="Se guarda en la base para este usuario. Se puede "
                         "corregir cuando haga falta.", bg=COLOR_TARJETA,
             fg="#5f6368", font=("Segoe UI", 9), wraplength=380,
             justify="left").grid(row=3, column=0, columnspan=2, sticky="w",
                                  padx=10, pady=(4, 2))
    res = {"datos": None}

    def aceptar():
        if not nombre.get().strip() or not matricula.get().strip():
            messagebox.showwarning("Advertencia",
                                   "Complete el nombre y la matrícula.",
                                   parent=top)
            return
        db.guardar_evaluador(usuario, nombre.get().strip(), matricula.get().strip())
        res["datos"] = {"nombre": nombre.get().strip(),
                        "matricula": matricula.get().strip()}
        top.destroy()

    botones = tk.Frame(top)
    botones.pack(pady=(0, 10))
    tk.Button(botones, text="Guardar", bg=COLOR_ACENTO, fg="white", bd=0,
              padx=14, pady=4, command=aceptar).pack(side="left", padx=6)
    if actual:
        tk.Button(botones, text="Cancelar", command=top.destroy).pack(
            side="left", padx=6)
    top.wait_window()
    return res["datos"]


def motivo_eliminacion(parent, ev):
    res = {"motivo": None}
    top = tk.Toplevel(parent)
    top.title("Eliminar evaluación")
    top.grab_set()
    tk.Label(top, text=(f"Se marcará como eliminada la evaluación N°{ev['id']} "
                        f"({ev.get('apellido_nombre') or '-'}, "
                        f"legajo {ev.get('sobre') or '-'})."),
             font=("Segoe UI", 10), wraplength=420, justify="left").pack(
        padx=12, pady=(10, 2))
    tk.Label(top, text="Los datos quedan en la base y se pueden restaurar.",
             font=("Segoe UI", 9), fg="#5f6368",
             wraplength=420, justify="left").pack(padx=12, pady=(0, 6))
    tk.Label(top, text="Motivo (obligatorio):").pack(padx=12, anchor="w")
    mot = tk.StringVar()
    ttk.Combobox(top, textvariable=mot, values=MOTIVOS_ELIMINACION,
                 state="readonly", width=40).pack(padx=12, pady=4, anchor="w")

    def aceptar():
        if not mot.get():
            messagebox.showwarning("Advertencia", "Seleccione el motivo",
                                   parent=top)
            return
        res["motivo"] = mot.get()
        top.destroy()

    botones = tk.Frame(top)
    botones.pack(pady=10)
    tk.Button(botones, text="Eliminar", command=aceptar).pack(side="left", padx=6)
    tk.Button(botones, text="Cancelar", command=top.destroy).pack(side="left", padx=6)
    top.wait_window()
    return res["motivo"]


def dialogo_evento(parent, st, sobre="", dni="", nombre="", seguimiento_id=None,
                   autor="", usuario=""):
    """Alta de un evento para cualquier persona. Devuelve True si se guardó."""
    top = tk.Toplevel(parent)
    top.title("Nuevo evento")
    top.grab_set()
    marco = tarjeta(top, "Evento de seguimiento")
    marco.pack(padx=12, pady=10, fill="both")

    v_sobre = tk.StringVar(value=sobre)
    v_dni = tk.StringVar(value=dni)
    v_nombre = tk.StringVar(value=nombre)
    v_buscar = tk.StringVar()
    v_fecha = tk.StringVar(value=date.today().strftime("%d/%m/%Y"))
    v_tipo = tk.StringVar(value=TIPOS_EVENTO[0])
    activo = db.seguimiento_activo(sobre) if sobre else None
    v_seg = tk.BooleanVar(value=bool(seguimiento_id) or bool(activo))

    fila = tk.Frame(marco, bg=COLOR_TARJETA)
    fila.grid(row=0, column=0, columnspan=2, sticky="w", padx=10, pady=(4, 2))
    tk.Label(fila, text="Legajo o DNI:", bg=COLOR_TARJETA).pack(side="left")
    tk.Entry(fila, textvariable=v_buscar, width=14).pack(side="left", padx=4)
    lbl_persona = tk.Label(marco, text=nombre or "", bg=COLOR_TARJETA,
                           fg=COLOR_ACENTO, font=("Segoe UI", 9, "bold"))
    lbl_persona.grid(row=1, column=0, columnspan=2, sticky="w", padx=10)

    def buscar():
        texto = v_buscar.get().strip()
        if not texto:
            return
        mes = mes_vigente(date.today().strftime("%Y-%m"))
        datos = None
        try:
            datos = buscar_por_sobre(texto, mes) or buscar_por_dni(texto, mes)
        except RuntimeError as e:
            messagebox.showerror("Snapshot", str(e), parent=top)
            return
        if not datos:
            messagebox.showinfo("Sin datos",
                                "No figura en el padrón. Se puede cargar a mano.",
                                parent=top)
            v_sobre.set(texto)
            return
        v_sobre.set(datos["sobre"])
        v_dni.set(datos["dni"])
        v_nombre.set(datos["apellido_nombre"])
        lbl_persona.config(text=f"{datos['apellido_nombre']} · legajo "
                                f"{datos['sobre']} · DNI {datos['dni']}")

    tk.Button(fila, text="Buscar", command=buscar).pack(side="left", padx=4)

    tk.Label(marco, text="Fecha", bg=COLOR_TARJETA).grid(
        row=2, column=0, sticky="w", padx=10, pady=3)
    tk.Entry(marco, textvariable=v_fecha, width=14).grid(
        row=2, column=1, sticky="w", padx=6)
    tk.Label(marco, text="Tipo", bg=COLOR_TARJETA).grid(
        row=3, column=0, sticky="w", padx=10, pady=3)
    ttk.Combobox(marco, textvariable=v_tipo, values=TIPOS_EVENTO,
                 state="readonly", width=22).grid(row=3, column=1, sticky="w",
                                                 padx=6)
    tk.Label(marco, text="Detalle", bg=COLOR_TARJETA).grid(
        row=4, column=0, sticky="nw", padx=10, pady=3)
    detalle = tk.Text(marco, width=58, height=6, wrap="word")
    detalle.grid(row=4, column=1, padx=6, pady=3)

    chk = tk.Checkbutton(
        marco, text="Activar seguimiento (la persona queda en la lista de casos "
                    "a acompañar)", variable=v_seg, bg=COLOR_TARJETA)
    chk.grid(row=5, column=0, columnspan=2, sticky="w", padx=10, pady=(6, 0))
    if activo:
        v_seg.set(True)
        chk.config(state="disabled")
        tk.Label(marco, text="Ya tiene un seguimiento activo: el evento se suma "
                             "a ese caso.", bg=COLOR_TARJETA, fg="#5f6368",
                 font=("Segoe UI", 9)).grid(row=6, column=0, columnspan=2,
                                              sticky="w", padx=10)

    def guardar():
        if not v_sobre.get().strip():
            messagebox.showwarning("Advertencia", "Falta identificar a la persona.",
                                   parent=top)
            return
        try:
            fecha = date(*reversed([int(x) for x in v_fecha.get().split("/")]))
        except Exception:
            messagebox.showwarning("Advertencia", "Fecha inválida (dd/mm/aaaa).",
                                   parent=top)
            return
        seg_id = seguimiento_id
        if v_seg.get() and not seg_id:
            seg_id = db.abrir_seguimiento(v_sobre.get().strip(), v_dni.get(),
                                          v_nombre.get(),
                                          motivo=detalle.get("1.0", "end").strip()[:200])
        db.agregar_evento(v_sobre.get().strip(), v_dni.get(), v_nombre.get(),
                          fecha.strftime("%d/%m/%Y"), v_tipo.get(),
                          detalle.get("1.0", "end").strip(), autor=autor,
                          usuario_windows=usuario, seguimiento_id=seg_id)
        top.destroy()
        res["ok"] = True
        messagebox.showinfo("Evento", "Evento registrado.")

    res = {"ok": False}
    botones = tk.Frame(top)
    botones.pack(pady=(0, 10))
    tk.Button(botones, text="Guardar", bg=COLOR_ACENTO, fg="white", bd=0,
              padx=14, pady=4, command=guardar).pack(side="left", padx=6)
    tk.Button(botones, text="Cancelar", command=top.destroy).pack(side="left", padx=6)
    top.wait_window()
    return res["ok"]


def detalle_evento(parent, evento_id):
    """Modal de solo lectura con el texto completo de un evento."""
    eventos = [e for e in db.listar_eventos(solo_con_seguimiento=False)
               if e["id"] == evento_id]
    if not eventos:
        return
    e = eventos[0]
    top = tk.Toplevel(parent)
    top.title("Evento")
    marco = tarjeta(top, f"{e['tipo']} · {e['fecha']}")
    marco.pack(padx=12, pady=10, fill="both")
    tk.Label(marco, text=f"{e.get('apellido_nombre') or ''} · legajo "
                         f"{e.get('sobre') or ''}", bg=COLOR_TARJETA,
             fg=COLOR_ACENTO, font=("Segoe UI", 10, "bold")).pack(anchor="w")
    tk.Label(marco, text=f"Registrado por {e.get('autor') or '-'}",
             bg=COLOR_TARJETA, fg="#5f6368",
             font=("Segoe UI", 9)).pack(anchor="w", pady=(0, 6))
    tk.Message(marco, text=e.get("detalle") or "", width=560,
               bg=COLOR_TARJETA).pack(anchor="w")
    tk.Button(top, text="Cerrar", command=top.destroy).pack(pady=(0, 10))
    top.wait_window()


def detalle_evaluacion(parent, evaluacion_id):
    """Modal de solo lectura con el resultado de una evaluación anterior."""
    from dominio.catalogo import estado_nodos, nombre_certificado, nodo_de_habilitacion

    ev = db.obtener_evaluacion(evaluacion_id)
    if not ev:
        return
    top = tk.Toplevel(parent)
    top.title(f"Evaluación N°{ev['id']}")
    marco = tarjeta(top, f"Evaluación N°{ev['id']} · {ev['fecha_entrevista']}")
    marco.pack(padx=12, pady=10, fill="both")

    tk.Label(marco, text=f"{ev.get('apellido_nombre') or ''} · legajo "
                         f"{ev.get('sobre') or '-'} · DNI {ev.get('dni') or '-'}",
             bg=COLOR_TARJETA, fg=COLOR_ACENTO,
             font=("Segoe UI", 10, "bold")).pack(anchor="w")
    tk.Label(marco, text=(f"{db.ETIQUETA_ESTADO.get(ev['estado'], ev['estado'])} · "
                          f"evaluador {ev.get('evaluador') or '-'} · "
                          f"{ev.get('matricula') or '-'}"),
             bg=COLOR_TARJETA, fg="#5f6368",
             font=("Segoe UI", 9)).pack(anchor="w", pady=(0, 6))

    estados = estado_nodos(ev["marcas"])
    for clave in ev["solicitadas"]:
        nodo = nodo_de_habilitacion(clave)
        letra = estados.get(nodo, {}).get("letra", "")
        fila = tk.Frame(marco, bg=COLOR_TARJETA)
        fila.pack(fill="x", pady=1)
        tk.Label(fila, text=nombre_certificado(clave), bg=COLOR_TARJETA,
                 anchor="w", justify="left", wraplength=430,
                 font=("Segoe UI", 9)).pack(side="left", fill="x", expand=True)
        tk.Label(fila, text=letra or "—", bg=COLOR_TARJETA, width=4,
                 fg="#1e8e3e" if letra == "A" else "#d32f2f",
                 font=("Segoe UI", 9, "bold")).pack(side="right")

    for titulo, clave in (("Indicaciones", "indicaciones"),
                          ("Observaciones internas", "observaciones"),
                          ("Observaciones confidenciales",
                           "observ_confidenciales")):
        texto = (ev.get(clave) or "").strip()
        if not texto:
            continue
        tk.Label(marco, text=titulo, bg=COLOR_TARJETA, fg=COLOR_ACENTO,
                 font=("Segoe UI", 9, "bold")).pack(anchor="w", pady=(6, 0))
        tk.Message(marco, text=texto, width=560, bg=COLOR_TARJETA,
                   font=("Segoe UI", 9)).pack(anchor="w")

    tk.Button(top, text="Cerrar", command=top.destroy).pack(pady=(0, 10))
    top.wait_window()


def adjuntar(parent, evaluacion_id, autor=""):
    """Copia un archivo a adjuntos/<id>/ y lo registra. Devuelve True si copió."""
    if not evaluacion_id:
        messagebox.showwarning("Adjuntos",
                               "Guarde la evaluación antes de adjuntar archivos.",
                               parent=parent)
        return False
    ruta = filedialog.askopenfilename(
        parent=parent, title="Adjuntar documento",
        filetypes=[("Documentos", "*.pdf *.docx *.doc *.xlsx *.png *.jpg *.jpeg"),
                   ("Todos", "*.*")])
    if not ruta:
        return False
    destino_dir = os.path.join(ADJUNTOS_DIR, str(evaluacion_id))
    os.makedirs(destino_dir, exist_ok=True)
    nombre = os.path.basename(ruta)
    destino = os.path.join(destino_dir, nombre)
    contador = 1
    while os.path.exists(destino):
        raiz, ext = os.path.splitext(nombre)
        destino = os.path.join(destino_dir, f"{raiz}_{contador}{ext}")
        contador += 1
    try:
        import shutil
        shutil.copy2(ruta, destino)
    except OSError as e:
        messagebox.showerror("Adjuntos", f"No se pudo copiar el archivo:\n{e}",
                             parent=parent)
        return False
    db.agregar_adjunto(evaluacion_id, os.path.basename(destino), destino,
                       os.path.getsize(destino), autor)
    return True

