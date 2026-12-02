"""Rend l'article en Word et en PDF à partir de texte_article.py et des figures.

    python3 Heteronymes/article/figures_article.py
    python3 Heteronymes/article/generer_article.py
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import matplotlib

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
import texte_article as T  # noqa: E402

NOM = "Article_Heteronymes"
POLICES = Path(matplotlib.__file__).parent / "mpl-data/fonts/ttf"
ACCENT = "#2a78d6"


def morceaux(texte: str):
    """Découpe le **gras** en segments (texte, gras)."""
    for i, m in enumerate(re.split(r"\*\*", texte)):
        if m:
            yield m, i % 2 == 1


# ------------------------------------------------------------------ Word
def word():
    from docx import Document
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.shared import Cm, Pt, RGBColor

    doc = Document()
    for s in doc.sections:
        s.left_margin = s.right_margin = Cm(2.2); s.top_margin = s.bottom_margin = Cm(2.0)
        s.header.paragraphs[0].text = T.ENTETE
        s.header.paragraphs[0].runs[0].font.size = Pt(8)
    st = doc.styles["Normal"]; st.font.name = "Georgia"; st.font.size = Pt(10.5)
    st.paragraph_format.space_after = Pt(6); st.paragraph_format.line_spacing = 1.15

    def para(texte, taille=None, italique=False, align=None, couleur=None):
        p = doc.add_paragraph()
        for m, g in morceaux(texte):
            r = p.add_run(m); r.bold = g; r.italic = italique
            if taille: r.font.size = Pt(taille)
            if couleur: r.font.color.rgb = RGBColor.from_string(couleur.strip("#"))
        if align: p.alignment = align
        else: p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        return p

    t = doc.add_paragraph(); r = t.add_run(T.TITRE); r.bold = True; r.font.size = Pt(22)
    para(T.SOUS_TITRE, 13, align=WD_ALIGN_PARAGRAPH.LEFT)
    para(T.DATE, 9, italique=True, align=WD_ALIGN_PARAGRAPH.LEFT, couleur="#52514e")
    h = doc.add_paragraph(); r = h.add_run("Résumé"); r.bold = True; r.font.size = Pt(11)
    para(T.RESUME, 9.5)
    para(T.MOTS_CLES, 9, italique=True)
    for b in T.BLOCS:
        if b[0] == "h":
            h = doc.add_paragraph(); h.paragraph_format.space_before = Pt(12)
            r = h.add_run(b[1]); r.bold = True; r.font.size = Pt(13)
            r.font.color.rgb = RGBColor.from_string(ACCENT.strip("#"))
        elif b[0] == "p":
            para(b[1])
        elif b[0] == "table":
            _, entetes, lignes, note = b
            tab = doc.add_table(rows=1, cols=len(entetes)); tab.style = "Light List Accent 1"
            for c, e in zip(tab.rows[0].cells, entetes):
                c.text = e
            for l in lignes:
                cells = tab.add_row().cells
                for c, v in zip(cells, l):
                    c.text = v
            for row in tab.rows:
                for c in row.cells:
                    for p in c.paragraphs:
                        for r in p.runs: r.font.size = Pt(8.5)
            para(note, 8.5, italique=True, couleur="#52514e")
        elif b[0] == "fig":
            doc.add_picture(str(ICI / b[1]), width=Cm(15.5))
            doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
            para(b[2], 8.5, italique=True, couleur="#52514e")
        elif b[0] == "refs":
            h = doc.add_paragraph(); h.paragraph_format.space_before = Pt(12)
            r = h.add_run("Références"); r.bold = True; r.font.size = Pt(13)
            for ref in b[1]:
                para(ref, 8.5, align=WD_ALIGN_PARAGRAPH.LEFT)
    doc.save(ICI / f"{NOM}.docx")


# ------------------------------------------------------------------ PDF
def pdf():
    from reportlab.lib import colors
    from reportlab.lib.enums import TA_JUSTIFY, TA_LEFT
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib.units import cm
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.platypus import (Image, KeepTogether, Paragraph, SimpleDocTemplate, Spacer, Table,
                                    TableStyle)

    for nom, f in [("Serif", "DejaVuSerif.ttf"), ("Serif-B", "DejaVuSerif-Bold.ttf"),
                   ("Serif-I", "DejaVuSerif-Italic.ttf"), ("Sans", "DejaVuSans.ttf"),
                   ("Sans-B", "DejaVuSans-Bold.ttf"), ("Sans-I", "DejaVuSans-Oblique.ttf")]:
        pdfmetrics.registerFont(TTFont(nom, str(POLICES / f)))
    pdfmetrics.registerFontFamily("Serif", normal="Serif", bold="Serif-B", italic="Serif-I", boldItalic="Serif-B")
    pdfmetrics.registerFontFamily("Sans", normal="Sans", bold="Sans-B", italic="Sans-I", boldItalic="Sans-B")

    gris = colors.HexColor("#52514e")
    corps = ParagraphStyle("corps", fontName="Serif", fontSize=9.6, leading=13.4, alignment=TA_JUSTIFY, spaceAfter=5)
    petit = ParagraphStyle("petit", parent=corps, fontSize=8.2, leading=11, textColor=gris, fontName="Serif-I", alignment=TA_LEFT)
    titre = ParagraphStyle("titre", fontName="Sans-B", fontSize=21, leading=25, spaceAfter=4)
    sous = ParagraphStyle("sous", fontName="Sans", fontSize=12, leading=15, textColor=gris, spaceAfter=3)
    h1 = ParagraphStyle("h1", fontName="Sans-B", fontSize=12, leading=15, textColor=colors.HexColor(ACCENT),
                        spaceBefore=10, spaceAfter=4, keepWithNext=1)
    resume = ParagraphStyle("resume", parent=corps, fontSize=8.8, leading=12.2, leftIndent=0.6 * cm,
                            rightIndent=0.6 * cm)
    cellule = ParagraphStyle("cellule", fontName="Sans", fontSize=7.6, leading=9.6)
    cellule_b = ParagraphStyle("cellule_b", parent=cellule, fontName="Sans-B")
    ref = ParagraphStyle("ref", parent=corps, fontSize=7.8, leading=10.2, alignment=TA_LEFT, leftIndent=0.4 * cm,
                         firstLineIndent=-0.4 * cm)

    def html(t):
        t = t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        return re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)

    largeur = A4[0] - 4.4 * cm
    flux = [Paragraph(T.TITRE, titre), Paragraph(T.SOUS_TITRE, sous), Paragraph(T.DATE, petit), Spacer(1, 8),
            Paragraph("<b>Résumé.</b> " + html(T.RESUME), resume), Paragraph(T.MOTS_CLES, petit)]
    for b in T.BLOCS:
        if b[0] == "h":
            flux.append(Paragraph(html(b[1]), h1))
        elif b[0] == "p":
            flux.append(Paragraph(html(b[1]), corps))
        elif b[0] == "table":
            _, entetes, lignes, note = b
            data = [[Paragraph(html(e), cellule_b) for e in entetes]] + \
                   [[Paragraph(html(v), cellule) for v in l] for l in lignes]
            n = len(entetes)
            larg = [largeur * w for w in ([0.42, 0.29, 0.29] if n == 3 and entetes[0] == "" else [0.24, 0.52, 0.24])]
            tab = Table(data, colWidths=larg, repeatRows=1)
            tab.setStyle(TableStyle([("LINEBELOW", (0, 0), (-1, 0), 0.8, colors.HexColor(ACCENT)),
                                     ("LINEBELOW", (0, -1), (-1, -1), 0.5, gris),
                                     ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f4f4f2")]),
                                     ("VALIGN", (0, 0), (-1, -1), "TOP"),
                                     ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3)]))
            flux.append(KeepTogether([Spacer(1, 4), tab, Spacer(1, 3), Paragraph(html(note), petit)]))
        elif b[0] == "fig":
            from PIL import Image as PI
            w, h = PI.open(ICI / b[1]).size
            lw = largeur * (0.8 if h / w > 0.7 else 0.92)
            flux.append(KeepTogether([Spacer(1, 4), Image(str(ICI / b[1]), width=lw, height=lw * h / w),
                                      Paragraph(html(b[2]), petit)]))
        elif b[0] == "refs":
            flux.append(Paragraph("Références", h1))
            flux += [Paragraph(html(r), ref) for r in b[1]]

    def page(c, d):
        c.saveState(); c.setFont("Sans", 7); c.setFillColor(gris)
        c.drawString(2.2 * cm, A4[1] - 1.2 * cm, T.ENTETE)
        c.drawRightString(A4[0] - 2.2 * cm, 1.1 * cm, str(d.page)); c.restoreState()

    SimpleDocTemplate(str(ICI / f"{NOM}.pdf"), pagesize=A4, leftMargin=2.2 * cm, rightMargin=2.2 * cm,
                      topMargin=1.9 * cm, bottomMargin=1.8 * cm, title=T.TITRE,
                      author="").build(flux, onFirstPage=page, onLaterPages=page)


if __name__ == "__main__":
    word(); pdf()
    print("écrit :", ICI / f"{NOM}.docx", "et", ICI / f"{NOM}.pdf")
