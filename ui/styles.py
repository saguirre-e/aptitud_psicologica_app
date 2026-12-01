"""Tema visual compartido (solo stdlib: ttk clam + colores planos)."""
import tkinter as tk
from tkinter import ttk

from config.settings import (COLOR_ACENTO, COLOR_BORDE, COLOR_FONDO,
                             COLOR_TARJETA, COLOR_TEXTO_SEC, FONT_BOLD,
                             FONT_NORMAL)


def aplicar_tema(root):
    root.configure(bg=COLOR_FONDO)
    style = ttk.Style(root)
    try:
        style.theme_use("clam")
    except tk.TclError:
        pass
    style.configure("TNotebook.Tab", padding=(14, 6), font=FONT_BOLD)
    style.configure("TButton", padding=6, font=FONT_NORMAL)
    style.configure("Accent.TButton", background=COLOR_ACENTO, foreground="white")
    style.map("Accent.TButton", background=[("active", "#2e6b8f")])
    style.configure("TLabelframe", background=COLOR_TARJETA,
                    bordercolor=COLOR_BORDE)
    style.configure("TLabelframe.Label", background=COLOR_TARJETA,
                    foreground=COLOR_ACENTO, font=FONT_BOLD)
    style.configure("Treeview", rowheight=24, font=FONT_NORMAL)
    style.configure("Treeview.Heading", font=FONT_BOLD)


def tarjeta(parent, titulo):
    return tk.LabelFrame(parent, text=titulo, font=FONT_BOLD, bg=COLOR_TARJETA,
                         fg=COLOR_ACENTO, bd=1, relief="solid", padx=10, pady=8,
                         highlightbackground=COLOR_BORDE)


def ayuda(parent, texto, wraplength=0):
    return tk.Label(parent, text=texto, font=("Segoe UI", 9), bg=COLOR_FONDO,
                    fg=COLOR_TEXTO_SEC, wraplength=wraplength, justify="left")


def set_status(st, texto):
    if "status_var" in st:
        st["status_var"].set(texto)


def ajustar_scrollregion(canvas):
    bbox = canvas.bbox("all")
    if not bbox:
        return
    ancho = max(bbox[2], canvas.winfo_width())
    alto = max(bbox[3], canvas.winfo_height())
    canvas.configure(scrollregion=(0, 0, ancho, alto))


def activar_rueda(root, st, claves=("canvas_eval", "canvas_hist")):
    def _rueda(e):
        for clave in claves:
            c = st.get(clave)
            if c is not None and c.winfo_ismapped():
                c.yview_scroll(-1 * (e.delta // 120), "units")

    root.bind_all("<MouseWheel>", _rueda)
    root.bind_class("TCombobox", "<MouseWheel>", lambda e: "break")
    return _rueda
