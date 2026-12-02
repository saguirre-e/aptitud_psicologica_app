"""Genera la Guía del psicólogo evaluador en Word (.docx) y PDF.

Uso:  py docs/generar_guia.py
Las capturas deben estar en docs/img/ (ver docs/screenshots.py para regenerarlas).
"""
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from contenido_guia import GUIA, IMG  # noqa: E402

DOCS_DIR = os.path.dirname(os.path.abspath(__file__))
IMGS_DEST = os.path.join(DOCS_DIR, 'img')
IMGDIR = IMGS_DEST
os.makedirs(IMGS_DEST, exist_ok=True)

# copiar imágenes desde donde estén (por si se generaron fuera de docs/img)
for archivo in IMG:
    dest = os.path.join(IMGS_DEST, archivo)
    if not os.path.exists(dest):
        for candidato in (os.path.join(DOCS_DIR, archivo), archivo):
            if os.path.exists(candidato):
                shutil.copy2(candidato, dest)
                break
        else:
            print("  ! falta imagen:", archivo)

ancho_docx_cm = 16.0


def t(s):
    """Escapa entidades básicas."""
    return (s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))


# --------------------------------------------------------------------- DOCX
def generar_docx(ruta):
    import docx
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.shared import Cm, Pt, RGBColor

    doc = docx.Document()
    # márgenes
    for s in doc.sections:
        s.left_margin = s.right_margin = Cm(2.2)
        s.top_margin = s.bottom_margin = Cm(2.0)
    # estilos
    normal = doc.styles['Normal']
    normal.font.name = 'Segoe UI'
    normal.font.size = Pt(10)
    for lvl, sz in ((1, 18), (2, 14), (3, 12)):
        st = doc.styles[f'Heading {lvl}']
        st.font.name = 'Segoe UI'
        st.font.size = Pt(sz)
        st.font.color.rgb = RGBColor(0x1A, 0x52, 0x76)
        st.font.bold = True

    for bloque in GUIA:
        op = bloque[0]
        if op == "h1":
            doc.add_heading(bloque[1], level=0)
        elif op == "h2":
            doc.add_heading(bloque[1], level=1)
        elif op == "h3":
            doc.add_heading(bloque[1], level=2)
        elif op == "p":
            doc.add_paragraph(bloque[1])
        elif op == "b":
            doc.add_paragraph(bloque[1]).runs[0].bold = True
        elif op == "ul":
            for item in bloque[1]:
                doc.add_paragraph(item, style='List Bullet')
        elif op == "ol":
            for item in bloque[1]:
                doc.add_paragraph(item, style='List Number')
        elif op == "nota":
            p = doc.add_paragraph()
            r = p.add_run(bloque[1])
            r.bold = True
            r.font.size = Pt(9.5)
            r.font.color.rgb = RGBColor(0x7A, 0x4A, 0x00)
            p.paragraph_format.left_indent = Cm(0.4)
            p.paragraph_format.space_before = Pt(6)
            p.paragraph_format.space_after = Pt(6)
        elif op == "tabla":
            filas = bloque[1]
            tb = doc.add_table(rows=len(filas), cols=len(filas[0]))
            tb.style = 'Light Grid Accent 1'
            for i, fila in enumerate(filas):
                for j, celda in enumerate(fila):
                    c = tb.cell(i, j)
                    c.text = ""
                    para = c.paragraphs[0]
                    run = para.add_run(str(celda))
                    run.font.name = 'Segoe UI'
                    run.font.size = Pt(9)
                    if i == 0:
                        run.bold = True
            doc.add_paragraph()
        elif op == "img":
            archivo, pie = bloque[1], bloque[2]
            src = os.path.join(IMGS_DEST, archivo)
            if os.path.exists(src):
                p = doc.add_paragraph()
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p.add_run().add_picture(src, width=Cm(ancho_docx_cm))
                cap = doc.add_paragraph()
                cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
                r = cap.add_run(pie)
                r.italic = True
                r.font.size = Pt(8.5)
                r.font.color.rgb = RGBColor(0x5F, 0x63, 0x68)
        elif op == "corte":
            doc.add_page_break()

    doc.save(ruta)
    return ruta


# --------------------------------------------------------------------- PDF
def generar_pdf(ruta):
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
    from reportlab.lib.units import mm
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.platypus import (HRFlowable, Image, KeepTogether,
                                    ListFlowable, ListItem, PageBreak,
                                    Paragraph, SimpleDocTemplate, Spacer,
                                    Table, TableStyle)
    from PIL import Image as PILImage

    try:
        pdfmetrics.registerFont(TTFont("Seg", r"C:\Windows\Fonts\segoeui.ttf"))
        pdfmetrics.registerFont(TTFont("SegB", r"C:\Windows\Fonts\segoeuib.ttf"))
        pdfmetrics.registerFont(TTFont("SegI", r"C:\Windows\Fonts\segoeuii.ttf"))
        fn, fnb, fni = "Seg", "SegB", "SegI"
    except Exception:
        fn, fnb, fni = "Helvetica", "Helvetica-Bold", "Helvetica-Oblique"

    estilos = getSampleStyleSheet()
    h1 = ParagraphStyle("H1", parent=estilos["Title"], fontName=fnb, fontSize=20,
                        spaceAfter=6 * mm, textColor=colors.HexColor("#1a5276"))
    h2 = ParagraphStyle("H2", parent=estilos["Heading2"], fontName=fnb, fontSize=13,
                        spaceBefore=6 * mm, spaceAfter=3 * mm,
                        textColor=colors.HexColor("#1a5276"))
    h3 = ParagraphStyle("H3", parent=estilos["Heading3"], fontName=fnb, fontSize=11,
                        spaceBefore=4 * mm, spaceAfter=2 * mm,
                        textColor=colors.HexColor("#1a5276"))
    p = ParagraphStyle("P", parent=estilos["Normal"], fontName=fn, fontSize=9.5,
                       leading=13, spaceAfter=2.2 * mm)
    nota = ParagraphStyle("Nota", parent=p, fontName=fnb,
                          textColor=colors.HexColor("#7a4a00"))
    pie = ParagraphStyle("Pie", parent=p, fontName=fni, fontSize=8.5, leading=11,
                         alignment=1, textColor=colors.HexColor("#5f6368"),
                         spaceAfter=4 * mm)
    celda = ParagraphStyle("Celda", parent=p, fontSize=8.5, leading=11, spaceAfter=0)
    celdah = ParagraphStyle("CeldaH", parent=celda, fontName=fnb)

    ancho_util = A4[0] - 24 * mm

    partes = []
    for bloque in GUIA:
        op = bloque[0]
        if op == "h1":
            partes.append(Paragraph(bloque[1], h1))
        elif op == "h2":
            partes.append(Paragraph(bloque[1], h2))
        elif op == "h3":
            partes.append(Paragraph(bloque[1], h3))
        elif op == "p":
            partes.append(Paragraph(t(bloque[1]), p))
        elif op == "b":
            partes.append(Paragraph(f"<b>{t(bloque[1])}</b>", p))
        elif op == "ul":
            partes.append(ListFlowable(
                [ListItem(Paragraph(t(i), p), leftIndent=12) for i in bloque[1]],
                bulletType="bullet", start="•", leftIndent=12))
        elif op == "ol":
            partes.append(ListFlowable(
                [ListItem(Paragraph(t(i), p), leftIndent=14) for i in bloque[1]],
                bulletType="1", leftIndent=14))
        elif op == "nota":
            partes.append(KeepTogether(
                [HRFlowable(width="100%", thickness=0.8, spaceBefore=3 * mm,
                            spaceAfter=1.5 * mm, color=colors.HexColor("#f9ab00")),
                 Paragraph(t(bloque[1]), nota),
                 HRFlowable(width="100%", thickness=0.8, spaceBefore=1.5 * mm,
                            spaceAfter=3 * mm, color=colors.HexColor("#f9ab00"))]))
        elif op == "tabla":
            filas = bloque[1]
            data = [[Paragraph(t(str(c)), celdah if i == 0 else celda)
                     for c in fila] for i, fila in enumerate(filas)]
            ncols = len(filas[0])
            anchos = [ancho_util / ncols] * ncols if ncols != 4 else \
                [ancho_util * w for w in (0.3, 0.45, 0.12, 0.13)]
            if ncols == 2:
                anchos = [ancho_util * 0.28, ancho_util * 0.72]
            if ncols == 3:
                anchos = [ancho_util * 0.22, ancho_util * 0.42, ancho_util * 0.36]
            tb = Table(data, colWidths=anchos, repeatRows=1)
            tb.setStyle(TableStyle([
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#bdc1c6")),
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#e8f0fe")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 4),
                ("RIGHTPADDING", (0, 0), (-1, -1), 4),
                ("TOPPADDING", (0, 0), (-1, -1), 3),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
            ]))
            partes.append(tb)
            partes.append(Spacer(1, 3 * mm))
        elif op == "img":
            archivo, pie_txt = bloque[1], bloque[2]
            src = os.path.join(IMGS_DEST, archivo)
            if os.path.exists(src):
                with PILImage.open(src) as im:
                    w, h = im.size
                max_w = ancho_util
                max_h = 105 * mm
                if h > w * 1.15:  # imagen vertical (por ejemplo, el certificado)
                    max_h = 120 * mm
                escala = min(max_w / w, max_h / h)
                img = Image(src, width=w * escala, height=h * escala)
                partes.append(KeepTogether([img, Spacer(1, 3 * mm),
                                            Paragraph(t(pie_txt), pie)]))
        elif op == "corte":
            partes.append(PageBreak())

    doc = SimpleDocTemplate(ruta, pagesize=A4, leftMargin=12 * mm, rightMargin=12 * mm,
                            topMargin=14 * mm, bottomMargin=14 * mm,
                            title="Guía del psicólogo evaluador",
                            author="CePSO · Aptitud Psicológica")

    def _pie_pagina(canvas, docu):
        canvas.saveState()
        canvas.setFont(fn, 8)
        canvas.setFillColor(colors.HexColor("#5f6368"))
        canvas.drawString(12 * mm, 8 * mm, "Guía del psicólogo evaluador · CePSO")
        canvas.drawRightString(A4[0] - 12 * mm, 8 * mm, f"Página {docu.page}")
        canvas.restoreState()

    doc.build(partes, onFirstPage=_pie_pagina, onLaterPages=_pie_pagina)
    return ruta


if __name__ == "__main__":
    os.makedirs(DOCS_DIR, exist_ok=True)
    docx_ruta = generar_docx(os.path.join(DOCS_DIR, "Guia_Psicologo_Evaluador.docx"))
    print("Word :", docx_ruta, os.path.getsize(docx_ruta), "bytes")
    pdf_ruta = generar_pdf(os.path.join(DOCS_DIR, "Guia_Psicologo_Evaluador.pdf"))
    print("PDF  :", pdf_ruta, os.path.getsize(pdf_ruta), "bytes")
