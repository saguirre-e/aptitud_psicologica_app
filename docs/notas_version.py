"""Genera las Notas de la versión 1.0 del prototipo CePSO (Word + PDF)."""
import os

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm, Pt, RGBColor
from reportlab.lib import colors
from reportlab.lib.enums import TA_JUSTIFY
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (KeepTogether, ListFlowable, ListItem, Paragraph,
                                SimpleDocTemplate, Spacer, Table, TableStyle)

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_DOCX = os.path.join(HERE, "Notas_de_la_Version_1.0.docx")
OUT_PDF = os.path.join(HERE, "Notas_de_la_Version_1.0.pdf")

AZUL = RGBColor(0x1F, 0x3A, 0x5F)
GRIS = RGBColor(0x55, 0x55, 0x5F)
FECHA = "Diciembre de 2026"

RESUMEN = (
    "La versión 1.0 es el primer prototipo funcional de la evaluación de aptitud "
    "psicológica del CePSO. Permite identificar a la persona, registrar qué "
    "habilitaciones solicitó Desarrollo Humano, marcar el resultado sobre un árbol "
    "de doce nodos con propagación de la aptitud, emitir el certificado por lo "
    "solicitado y consultar el historial. El prototipo trabaja sobre su propia base "
    "y su propia carpeta de datos: no lee ni escribe la información de Medicina."
)

BULLETS = [
    "Identificación por legajo o DNI sobre el padrón mensual, con carga manual para "
    "ingresantes.",
    "Árbol de doce nodos: el verde propaga hacia abajo, el rojo hacia arriba y lo no "
    "evaluado queda indeterminado. Las combinaciones contradictorias se bloquean.",
    "Estados de la evaluación: pendiente, ausente, cerrada, descartada y eliminada. "
    "Una evaluación ausente no admite resultado de aptitud.",
    "Indicaciones que van al certificado y tres niveles de observaciones: internas, "
    "confidenciales y la indicación de seguimiento.",
    "Seguimiento por persona, con eventos que se pueden cargar sin evaluación previa.",
    "Certificado de aptitud en PDF, solo con las habilitaciones solicitadas.",
    "Historial con filtros combinables, rectificación y reutilización de resultados.",
]

FUERA = [
    "El cruce con Medicina y el semáforo entre áreas.",
    "La lectura del roster de Desarrollo Humano y la planificación de renovaciones.",
    "La gestión de usuarios y permisos: todos los psicólogos del CePSO ven todos los "
    "casos, y la autoría se registra con el usuario de Windows.",
    "La firma digital: el certificado lleva nombre y matrícula.",
]

SUPUESTOS = [
    ("Vigencia de PT15", "36 meses. Medicina aplica 24 para la misma habilitación: "
                         "queda a confirmar con Desarrollo Humano."),
    ("Vigencias de tensión e izaje", "24 meses para Trabajos con Tensión en todos los "
                                     "niveles y 12 meses para Izaje y Minicargador."),
    ("Agrupamientos", "PT15 reúne Sala y EOR; Izaje reúne grúa, hidrogrúa, "
                      "hidroelevador, puente grúa, autoelevador y minicargador."),
    ("No apto en el certificado", "Se informa igual que el apto, en la misma tabla."),
    ("Datos laborales", "Se incluyen en el certificado, como en el de Medicina."),
    ("Adjuntos", "Se guardan en la carpeta adjuntos y no entran en el respaldo "
                 "automático de la base."),
    ("Dron y conducción", "Fuera del catálogo: la empresa adopta la habilitación del "
                          "organismo que la emite."),
]

ARCHIVOS = [
    ("AptitudPsicologica.exe", "Aplicación, un solo archivo. Se ejecuta desde la "
                               "carpeta de datos."),
    ("empleados_snapshot.db", "Padrón de empleados. Se reemplaza cuando se publica el "
                              "del mes."),
    ("Guia_Psicologo_Evaluador.pdf", "Guía de uso, con el recorrido de las cuatro "
                                     "pantallas."),
    ("Notas_de_la_Version_1.0.pdf", "Este documento."),
]

DESPLIEGUE = (
    "Copiar el ejecutable, el padrón y la guía en la carpeta de red del CePSO. La "
    "primera vez que se abre, la aplicación pide nombre y matrícula del profesional y "
    "crea las carpetas certificados, adjuntos y backups junto al ejecutable. No "
    "requiere instalación ni permisos de administrador."
)


# --------------------------------------------------------------------- DOCX
def generar_docx():
    doc = Document()
    sec = doc.sections[0]
    sec.top_margin = sec.bottom_margin = Cm(2.2)
    sec.left_margin = sec.right_margin = Cm(2.2)
    normal = doc.styles["Normal"]
    normal.font.name = "Segoe UI"
    normal.font.size = Pt(10.5)

    def parrafo(texto, size=10.5, color=None, italic=False, antes=0, despues=5):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.space_before = Pt(antes)
        p.paragraph_format.space_after = Pt(despues)
        r = p.add_run(texto)
        r.font.size = Pt(size)
        r.italic = italic
        if color:
            r.font.color.rgb = color
        return p

    def titulo(texto, size=13):
        parrafo(texto, size=size, color=AZUL, antes=12, despues=4).runs[0].bold = True

    p = doc.add_paragraph()
    r = p.add_run("Sistema de Aptitud Psicológica · CePSO")
    r.font.size = Pt(9)
    r.bold = True
    r.font.color.rgb = GRIS

    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(0)
    r = p.add_run("Notas de la versión 1.0")
    r.bold = True
    r.font.size = Pt(19)
    r.font.color.rgb = AZUL

    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(2)
    r = p.add_run("Primer prototipo de la evaluación psicológica")
    r.font.size = Pt(11.5)
    r.font.color.rgb = GRIS

    parrafo(FECHA, size=9, color=GRIS, italic=True)

    titulo("Resumen ejecutivo")
    parrafo(RESUMEN)
    for b in BULLETS:
        p = doc.add_paragraph(b, style="List Bullet")
        p.paragraph_format.space_after = Pt(3)
        p.runs[0].font.size = Pt(10.5)

    titulo("Alcance")
    parrafo("Queda fuera de esta versión, por definición:")
    for b in FUERA:
        p = doc.add_paragraph(b, style="List Bullet")
        p.paragraph_format.space_after = Pt(3)
        p.runs[0].font.size = Pt(10.5)

    titulo("Decisiones y supuestos a validar")
    t = doc.add_table(rows=1, cols=2)
    t.style = "Table Grid"
    for i, enc in enumerate(("Tema", "Supuesto aplicado")):
        c = t.rows[0].cells[i]
        c.text = ""
        r = c.paragraphs[0].add_run(enc)
        r.bold = True
        r.font.size = Pt(9)
    for tema, supuesto in SUPUESTOS:
        cells = t.add_row().cells
        for i, valor in enumerate((tema, supuesto)):
            cells[i].text = ""
            r = cells[i].paragraphs[0].add_run(valor)
            r.font.size = Pt(9)
    for row in t.rows:
        row.cells[0].width = Cm(4.2)
        row.cells[1].width = Cm(12.4)
    parrafo("El detalle de cada decisión está en la guía, sección 12.", size=8.5,
            color=GRIS, italic=True, antes=4)

    doc.add_page_break()
    titulo("Archivos de la versión")
    for nombre, desc in ARCHIVOS:
        p = doc.add_paragraph(style="List Bullet")
        p.paragraph_format.space_after = Pt(3)
        r = p.add_run(nombre + ": ")
        r.bold = True
        r.font.size = Pt(10)
        r2 = p.add_run(desc)
        r2.font.size = Pt(10)

    titulo("Despliegue")
    parrafo(DESPLIEGUE)

    titulo("Cómo empezar")
    parrafo("La guía del psicólogo evaluador recorre las cuatro pantallas en el "
            "orden de trabajo. Para una primera prueba alcanza con identificar a una "
            "persona del padrón, marcar dos o tres habilitaciones, cerrar la "
            "evaluación y generar el certificado.")

    doc.save(OUT_DOCX)
    return OUT_DOCX


# --------------------------------------------------------------------- PDF
def generar_pdf():
    try:
        pdfmetrics.registerFont(TTFont("Seg", r"C:\Windows\Fonts\segoeui.ttf"))
        pdfmetrics.registerFont(TTFont("SegB", r"C:\Windows\Fonts\segoeuib.ttf"))
        pdfmetrics.registerFont(TTFont("SegI", r"C:\Windows\Fonts\segoeuii.ttf"))
        fn, fnb, fni = "Seg", "SegB", "SegI"
    except Exception:
        fn, fnb, fni = "Helvetica", "Helvetica-Bold", "Helvetica-Oblique"

    est = getSampleStyleSheet()
    h1 = ParagraphStyle("H1", parent=est["Title"], fontName=fnb, fontSize=19,
                        alignment=0, spaceAfter=2 * mm,
                        textColor=colors.HexColor("#1f3a5f"))
    sub = ParagraphStyle("Sub", parent=est["Normal"], fontName=fn, fontSize=11.5,
                         textColor=colors.HexColor("#55555f"), spaceAfter=1 * mm)
    chico = ParagraphStyle("Chico", parent=est["Normal"], fontName=fnb, fontSize=8.5,
                           textColor=colors.HexColor("#55555f"), spaceAfter=4 * mm)
    h2 = ParagraphStyle("H2", parent=est["Heading2"], fontName=fnb, fontSize=12.5,
                        spaceBefore=5 * mm, spaceAfter=2 * mm,
                        textColor=colors.HexColor("#1f3a5f"))
    p = ParagraphStyle("P", parent=est["Normal"], fontName=fn, fontSize=9.5,
                       leading=13.2, alignment=TA_JUSTIFY, spaceAfter=2.4 * mm)
    nota = ParagraphStyle("Nota", parent=p, fontName=fni, fontSize=8.5,
                          textColor=colors.HexColor("#55555f"))
    celda = ParagraphStyle("C", parent=p, fontSize=8.5, leading=11, spaceAfter=0)
    celdah = ParagraphStyle("CH", parent=celda, fontName=fnb)

    ancho = A4[0] - 24 * mm
    partes = [
        Paragraph("Sistema de Aptitud Psicológica · CePSO", chico),
        Paragraph("Notas de la versión 1.0", h1),
        Paragraph("Primer prototipo de la evaluación psicológica", sub),
        Paragraph(FECHA, ParagraphStyle("F", parent=nota, fontSize=9)),
        Paragraph("Resumen ejecutivo", h2),
        Paragraph(RESUMEN, p),
    ]
    partes.append(ListFlowable(
        [ListItem(Paragraph(b, p), leftIndent=12) for b in BULLETS],
        bulletType="bullet", start="•", leftIndent=12))

    partes.append(Paragraph("Alcance", h2))
    partes.append(Paragraph("Queda fuera de esta versión, por definición:", p))
    partes.append(ListFlowable(
        [ListItem(Paragraph(b, p), leftIndent=12) for b in FUERA],
        bulletType="bullet", start="•", leftIndent=12))

    partes.append(Paragraph("Decisiones y supuestos a validar", h2))
    data = [[Paragraph("Tema", celdah), Paragraph("Supuesto aplicado", celdah)]]
    for tema, supuesto in SUPUESTOS:
        data.append([Paragraph(tema, celda), Paragraph(supuesto, celda)])
    tb = Table(data, colWidths=[ancho * 0.27, ancho * 0.73], repeatRows=1)
    tb.setStyle(TableStyle([
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#bdc1c6")),
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#e8f0fe")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
    ]))
    partes.append(tb)
    partes.append(Spacer(1, 2 * mm))
    partes.append(Paragraph("El detalle de cada decisión está en la guía, sección 12.",
                            nota))

    partes.append(KeepTogether([
        Paragraph("Archivos de la versión", h2),
        Paragraph("Se copian juntos en la carpeta de red del CePSO:", p),
        ListFlowable(
            [ListItem(Paragraph(f"<b>{n}</b>: {d}", p), leftIndent=12)
             for n, d in ARCHIVOS], bulletType="bullet", start="•",
            leftIndent=12)]))

    partes.append(Paragraph("Despliegue", h2))
    partes.append(Paragraph(DESPLIEGUE, p))

    partes.append(Paragraph("Cómo empezar", h2))
    partes.append(Paragraph(
        "La guía del psicólogo evaluador recorre las cuatro pantallas en el orden "
        "de trabajo. Para una primera prueba alcanza con identificar a una persona "
        "del padrón, marcar dos o tres habilitaciones, cerrar la evaluación y "
        "generar el certificado.", p))

    doc = SimpleDocTemplate(OUT_PDF, pagesize=A4, leftMargin=12 * mm,
                            rightMargin=12 * mm, topMargin=14 * mm,
                            bottomMargin=14 * mm,
                            title="Notas de la versión 1.0",
                            author="CePSO · Aptitud Psicológica")

    def pie_pagina(canvas, docu):
        canvas.saveState()
        canvas.setFont(fn, 8)
        canvas.setFillColor(colors.HexColor("#5f6368"))
        canvas.drawString(12 * mm, 8 * mm, "Notas de la versión 1.0 · CePSO")
        canvas.drawRightString(A4[0] - 12 * mm, 8 * mm, f"Página {docu.page}")
        canvas.restoreState()

    doc.build(partes, onFirstPage=pie_pagina, onLaterPages=pie_pagina)
    return OUT_PDF


if __name__ == "__main__":
    print("Word :", generar_docx())
    print("PDF  :", generar_pdf())
