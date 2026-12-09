"""Rend l'article en Word (python-docx) et en PDF (LaTeX, via generer_latex.py).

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


def maths_texte(texte: str) -> str:
    """§...§ (formule LaTeX) en texte simple pour Word."""
    def conv(m):
        t = m.group(1)
        for a, b_ in [(r"\tilde d", "d̃"), (r"\beta", "β"), (r"\le", "≤"), (r"\ge", "≥"), ("_{ij}", "ij"),
                      ("_A", "A"), ("_B", "B"), ("_i", "i"), ("_j", "j"), ("_m", "m"), (r"\max", "max"), (r"\mu", "μ"), (r"\sigma", "σ"), ("^{(k)}", "(k)"),
                      (r"\,", ""), ("{", ""), ("}", ""), ("\\", "")]:
            t = t.replace(a, b_)
        return t
    return re.sub(r"§(.+?)§", conv, texte)


def morceaux(texte: str):
    """Découpe le **gras** et l'*italique* en segments (texte, gras, italique)."""
    texte = maths_texte(texte)
    gras = ital = False
    for m in re.split(r"(\*\*|\*)", texte):
        if m == "**":
            gras = not gras
        elif m == "*":
            ital = not ital
        elif m:
            yield m, gras, ital


# ------------------------------------------------------------------ Word
def word():
    from docx import Document
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.shared import Cm, Pt, RGBColor

    doc = Document()
    for s in doc.sections:
        s.left_margin = s.right_margin = Cm(2.2); s.top_margin = s.bottom_margin = Cm(2.0)
    st = doc.styles["Normal"]; st.font.name = "Georgia"; st.font.size = Pt(10.5)
    st.paragraph_format.space_after = Pt(6); st.paragraph_format.line_spacing = 1.15

    def para(texte, taille=None, italique=False, align=None, couleur=None):
        p = doc.add_paragraph()
        for m, g, i in morceaux(texte):
            r = p.add_run(m); r.bold = g; r.italic = italique or i
            if taille: r.font.size = Pt(taille)
            if couleur: r.font.color.rgb = RGBColor.from_string(couleur.strip("#"))
        if align: p.alignment = align
        else: p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        return p

    t = doc.add_paragraph(); r = t.add_run(T.TITRE); r.bold = True; r.font.size = Pt(22)
    para(T.SOUS_TITRE, 13, align=WD_ALIGN_PARAGRAPH.LEFT)
    para(T.DATE, 9, italique=True, align=WD_ALIGN_PARAGRAPH.LEFT)
    h = doc.add_paragraph(); r = h.add_run("Résumé"); r.bold = True; r.font.size = Pt(11)
    para(T.RESUME, 9.5)
    para(T.MOTS_CLES, 9, italique=True)
    para(T.NOTE_IA, 8.5)
    num = [0, 0]
    for b in T.BLOCS:
        if b[0] == "h":
            num = [num[0] + 1, 0]
            h = doc.add_paragraph(); h.paragraph_format.space_before = Pt(12)
            r = h.add_run(f"{num[0]} {b[1]}"); r.bold = True; r.font.size = Pt(13)
        elif b[0] == "h2":
            num[1] += 1
            h = doc.add_paragraph(); h.paragraph_format.space_before = Pt(8)
            r = h.add_run(f"{num[0]}.{num[1]} {b[1]}"); r.bold = True; r.font.size = Pt(11)
        elif b[0] == "p":
            para(b[1])
        elif b[0] == "table":
            _, entetes, lignes, note = b[:4]
            tab = doc.add_table(rows=1, cols=len(entetes)); tab.style = "Light List"
            def remplir(c, v):
                p = c.paragraphs[0]
                for m, g, i in morceaux(v):
                    r = p.add_run(m); r.bold = g; r.italic = i
            for c, e in zip(tab.rows[0].cells, entetes):
                remplir(c, e)
            for l in lignes:
                cells = tab.add_row().cells
                for c, v in zip(cells, l):
                    remplir(c, v)
            for row in tab.rows:
                for c in row.cells:
                    for p in c.paragraphs:
                        for r in p.runs: r.font.size = Pt(8.5)
            para(note, 8.5, italique=True)
        elif b[0] == "fig":
            doc.add_picture(str(ICI / b[1]), width=Cm(15.5))
            doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
            para(b[2], 8.5, italique=True)
        elif b[0] == "eq":
            para(b[2], 10, italique=True, align=WD_ALIGN_PARAGRAPH.CENTER)
        elif b[0] == "encadre":
            h = doc.add_paragraph(); r = h.add_run(b[1]); r.bold = True; r.font.size = Pt(10.5)
            for x in b[2]:
                para("• " + x, 9.5, align=WD_ALIGN_PARAGRAPH.LEFT)
        elif b[0] == "annexe":
            doc.add_page_break()
            h = doc.add_paragraph(); r = h.add_run(b[1]); r.bold = True; r.font.size = Pt(13)
        elif b[0] == "refs":
            h = doc.add_paragraph(); h.paragraph_format.space_before = Pt(12)
            r = h.add_run("Références"); r.bold = True; r.font.size = Pt(13)
            for ref in b[1]:
                para(ref, 8.5, align=WD_ALIGN_PARAGRAPH.LEFT)
    doc.save(ICI / f"{NOM}.docx")


# ------------------------------------------------------------------ PDF (LaTeX)
def pdf():
    """Le PDF est compilé depuis la version LaTeX (latex/), puis copié ici."""
    import shutil
    import generer_latex
    sys.argv = [sys.argv[0], "--compiler"]
    generer_latex.main()
    shutil.copy(generer_latex.SORTIE / f"{generer_latex.NOM}.pdf", ICI / f"{NOM}.pdf")


if __name__ == "__main__":
    word(); pdf()
    print("écrit :", ICI / f"{NOM}.docx", "et", ICI / f"{NOM}.pdf")
