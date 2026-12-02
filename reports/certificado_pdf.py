"""Certificado de aptitud psicológica (reportlab/platypus)."""
import os
from datetime import datetime
from tkinter import messagebox

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (HRFlowable, KeepTogether, Paragraph,
                                SimpleDocTemplate, Spacer, Table, TableStyle)

from config.settings import CERT_DIR
from database.db import obtener_evaluacion
from dominio.catalogo import (INFORMADAS, VIGENCIA_MESES, estado_nodos,
                              nombre_certificado, nodo_de_habilitacion,
                              orden_de, vencimiento)
from utils.log import log

COLOR_LETRA = {"A": "#1e8e3e", "NA": "#d32f2f"}
LETRA_LARGA = {"A": "Apto", "NA": "No apto"}


def _fuentes():
    try:
        pdfmetrics.registerFont(TTFont("Seg", r"C:\Windows\Fonts\segoeui.ttf"))
        pdfmetrics.registerFont(TTFont("SegB", r"C:\Windows\Fonts\segoeuib.ttf"))
        return "Seg", "SegB"
    except Exception:
        return "Helvetica", "Helvetica-Bold"


def _fecha(txt):
    try:
        return datetime.strptime((txt or "").strip(), "%d/%m/%Y")
    except ValueError:
        return None


def _fecha_nac(valor):
    """Muestra 20/08/1988 aunque el dato venga como 1988-08-20."""
    valor = (valor or "").strip()
    if len(valor) == 10 and valor[4] == "-" and valor[7] == "-":
        return f"{valor[8:10]}/{valor[5:7]}/{valor[0:4]}"
    return valor


def filas_certificado(ev):
    """(nombre, letra, vigencia_meses, vence) por habilitación solicitada."""
    estados = estado_nodos(ev["marcas"])
    fecha = _fecha(ev["fecha_entrevista"])
    filas = []
    for clave in ev["solicitadas"]:
        nodo = nodo_de_habilitacion(clave)
        if not nodo:
            continue
        letra = estados.get(nodo, {}).get("letra", "")
        meses = VIGENCIA_MESES.get(clave, 0) if letra == "A" else 0
        vence = vencimiento(fecha, meses) if (fecha and meses) else None
        filas.append({
            "clave": clave,
            "nombre": nombre_certificado(clave),
            "letra": letra,
            "vigencia": f"{meses} meses" if meses else "-",
            "vence": vence.strftime("%d/%m/%Y") if vence else "-",
        })
    filas.sort(key=lambda f: orden_de(f["clave"]))
    return filas


def generar_pdf(evaluacion_id):
    ev = obtener_evaluacion(evaluacion_id)
    if not ev:
        messagebox.showwarning("Advertencia", "Evaluación no encontrada")
        return None
    filas = filas_certificado(ev)
    if not filas:
        messagebox.showwarning(
            "Advertencia",
            "No hay habilitaciones solicitadas: no se puede generar el certificado.")
        return None
    ruta = None
    try:
        os.makedirs(CERT_DIR, exist_ok=True)
        base = ev["sobre"] or ev["dni"]
        ruta = os.path.join(CERT_DIR, f"certificado_{base}_{evaluacion_id}.pdf")

        estilos = getSampleStyleSheet()
        fn, fnb = _fuentes()
        titulo = ParagraphStyle("Titulo", parent=estilos["Title"], fontName=fnb,
                                fontSize=16, spaceAfter=3 * mm)
        rectifica = ParagraphStyle("Rectifica", parent=estilos["Normal"],
                                   fontName=fn, fontSize=9,
                                   textColor=colors.HexColor("#7a4a00"),
                                   spaceAfter=1 * mm)
        h2 = ParagraphStyle("H2", parent=estilos["Heading2"], fontName=fnb,
                            fontSize=12, spaceBefore=3 * mm, spaceAfter=2 * mm)
        normal = ParagraphStyle("N", parent=estilos["Normal"], fontName=fn,
                                fontSize=9.5, leading=12)
        th = ParagraphStyle("TH", parent=estilos["Normal"], fontName=fnb,
                            fontSize=9.5, leading=12)

        doc = SimpleDocTemplate(ruta, pagesize=A4, leftMargin=12 * mm,
                                rightMargin=12 * mm, topMargin=10 * mm,
                                bottomMargin=10 * mm)
        partes = [Paragraph("CERTIFICADO DE APTITUD PSICOLÓGICA", titulo)]
        if ev.get("rectifica_a"):
            partes.append(Paragraph(
                f"Rectifica a la evaluación N° {ev['rectifica_a']}", rectifica))

        def fila(k, v):
            return [Paragraph(f"<b>{k}</b>", normal),
                    Paragraph(str(v or "—"), normal)]

        def caja(rows, ancho=138):
            return Table(rows, colWidths=[48 * mm, ancho * mm],
                         style=TableStyle([
                             ("VALIGN", (0, 0), (-1, -1), "TOP"),
                             ("BOTTOMPADDING", (0, 0), (-1, -1), 1),
                             ("TOPPADDING", (0, 0), (-1, -1), 1)]))

        partes.append(KeepTogether([
            Paragraph("Datos personales", h2),
            caja([fila("Apellido y Nombre", ev["apellido_nombre"]),
                  fila("Legajo", ev["sobre"]), fila("DNI", ev["dni"]),
                  fila("Fecha de Nacimiento", _fecha_nac(ev["fecha_nacimiento"])),
                  fila("Edad", ev["edad"])])]))
        if ev.get("gerencia") or ev.get("organizacion"):
            partes.append(KeepTogether([
                Paragraph("Datos laborales", h2),
                caja([fila("Gerencia", ev["gerencia"]),
                      fila("Zona", ev["zona"]),
                      fila("Organización", ev["organizacion"]),
                      fila("Puesto de trabajo", ev["puesto"])])]))

        datos = [[Paragraph("Habilitación solicitada", th),
                  Paragraph("Resultado", th), Paragraph("Vigencia", th),
                  Paragraph("Vence", th)]]
        estilos_celda = {}
        for f in filas:
            datos.append([Paragraph(f["nombre"], normal),
                          Paragraph(f"{f['letra']} · "
                                    f"{LETRA_LARGA.get(f['letra'], f['letra'])}",
                                    normal),
                          Paragraph(f["vigencia"], normal),
                          Paragraph(f["vence"], normal)])
            if f["letra"] in COLOR_LETRA:
                estilos_celda[len(datos) - 1] = COLOR_LETRA[f["letra"]]
        tabla = Table(datos, colWidths=[88 * mm, 48 * mm, 24 * mm, 24 * mm],
                      style=TableStyle([
                          ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                          ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                          ("BACKGROUND", (0, 0), (-1, 0),
                           colors.HexColor("#f1f3f4"))]))
        for idx, color in estilos_celda.items():
            tabla.setStyle(TableStyle([
                ("TEXTCOLOR", (1, idx), (1, idx), colors.HexColor(color)),
                ("FONTNAME", (1, idx), (1, idx), fnb)]))
        partes.append(KeepTogether([Paragraph("Aptitud por habilitación", h2),
                                    tabla]))

        indicaciones = [l.strip() for l in (ev.get("indicaciones") or "").splitlines()
                        if l.strip()]
        if indicaciones:
            bloque = [Paragraph("Indicaciones", h2)]
            for linea in indicaciones:
                bloque.append(Paragraph(linea, normal, bulletText="•"))
            partes.append(KeepTogether(bloque))

        mat = ev["matricula"] or ""
        texto_mp = mat if mat.upper().startswith("MP") else f"MP {mat}"
        partes.append(KeepTogether([
            Spacer(1, 16 * mm),
            HRFlowable(width="45%", thickness=1, hAlign="LEFT", spaceAfter=3 * mm),
            Paragraph(f"{ev['evaluador']}<br/>{texto_mp}<br/>"
                      f"Fecha de la evaluación: {ev['fecha_entrevista']}",
                      normal)]))

        doc.build(partes)
        log(f"Certificado generado, evaluación {evaluacion_id}: {ruta}")
        return ruta
    except PermissionError as e:
        if ruta and os.path.isfile(ruta):
            log(f"Certificado {evaluacion_id} abierto en un visor: {e}")
            messagebox.showinfo("Certificado",
                                "El PDF ya estaba abierto; se muestra el guardado.")
            return ruta
        log(f"Error al generar certificado {evaluacion_id}: {e}", "ERROR")
        messagebox.showerror("Error", f"No se pudo generar el certificado.\n\n{e}")
        return None
    except Exception as e:
        log(f"Error al generar certificado {evaluacion_id}: {e}", "ERROR")
        messagebox.showerror("Error", f"No se pudo generar el certificado.\n\n{e}")
        return None
