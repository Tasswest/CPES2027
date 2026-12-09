"""Écrit la version LaTeX de l'article à partir de texte_article.py (même source que le Word).

    python3 Heteronymes/article/generer_latex.py            # écrit latex/article_heteronymes.tex
    python3 Heteronymes/article/generer_latex.py --compiler # compile aussi, si un moteur LaTeX est installé

Le dossier latex/ est autonome (texte + figures) : il se compile tel quel avec
pdflatex, xelatex, latexmk, tectonic, ou sur Overleaf.
"""
from __future__ import annotations

import re
import shutil
import subprocess
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
SORTIE = ICI / "latex"
sys.path.insert(0, str(ICI))
import texte_article as T  # noqa: E402

NOM = "article_heteronymes"

# Caractères Unicode que pdflatex ne connaît pas tous : remplacés par leur équivalent LaTeX.
UNICODE = {"→": r"$\rightarrow$", "≈": r"$\approx$", "≥": r"$\geq$", "≤": r"$\leq$", "²": r"\textsuperscript{2}",
           "−": r"$-$", "×": r"$\times$", "•": r"\textbullet{}", "ᵉ": r"\textsuperscript{e}", "…": r"\dots{}",
           "’": "'", "–": "--", "—": "---"}


def tex(texte: str) -> str:
    """Échappe le texte ; les adresses web passent par \\url (coupures autorisées)."""
    out = []
    for k, bout in enumerate(texte.split("§")):          # §...§ : formule mathématique, passée telle quelle
        if k % 2:
            out.append("$" + bout + "$"); continue
        morceaux = re.split(r"(https?://\S+)", bout)
        out.append("".join(r"\url{" + m + "}" if m.startswith("http") else _tex(m) for m in morceaux))
    return "".join(out)


def _tex(texte: str) -> str:
    t = texte.replace("--", "\x00")             # options de ligne de commande : pas de tiret demi-cadratin
    for a, b in [("\\", r"\textbackslash{}"), ("&", r"\&"), ("%", r"\%"), ("$", r"\$"), ("#", r"\#"),
                 ("_", r"\_"), ("{", r"\{"), ("}", r"\}"), ("~", r"\textasciitilde{}"), ("^", r"\^{}")]:
        t = t.replace(a, b)
    t = t.replace(r"\textbackslash\{\}", r"\textbackslash{}").replace(r"\textasciitilde\{\}", r"\textasciitilde{}")
    t = t.replace(r"\^\{\}", r"\^{}")
    for a, b in UNICODE.items():
        t = t.replace(a, b)
    t = re.sub(r"«\s*", r"\\og{}", t)            # guillemets : babel ajoute les espaces
    t = re.sub(r"\s*»", r"\\fg{}", t)
    t = re.sub(r"\*\*(.+?)\*\*", r"\\textbf{\1}", t)
    t = re.sub(r"\*(.+?)\*", r"\\emph{\1}", t)              # *titre* : italique (titres d'œuvres)
    t = re.sub(r"(\d) (\d{3})\b", r"\1\\,\2", t)          # 5 300 -> 5\,300
    t = t.replace("theelderemo/genius-lyrics-cleaned", r"\nolinkurl{theelderemo/genius-lyrics-cleaned}")
    t = t.replace("\x00", "-{}-")
    return t


def legende(texte: str) -> str:
    return re.sub(r"^(Tableau|Figure) [A-Z]?\d+\.\s*", "", texte)


def document() -> str:
    L = [r"""\documentclass[11pt,a4paper]{article}
\usepackage{iftex}
\ifPDFTeX
  \usepackage[T1]{fontenc}
  \usepackage[utf8]{inputenc}
  \usepackage{lmodern}
\else
  \usepackage{fontspec}
\fi
\usepackage[french]{babel}
\addto\captionsfrench{\renewcommand{\tablename}{Tableau}}
\renewcommand{\floatpagefraction}{0.8}
\renewcommand{\topfraction}{0.85}
\renewcommand{\textfraction}{0.1}
\usepackage[a4paper,margin=2.0cm]{geometry}
\usepackage{microtype}
\usepackage{amsmath}
\usepackage{graphicx}
\usepackage{booktabs}
\usepackage{tabularx}
\usepackage{xcolor}
\usepackage[font=small,labelfont=bf,labelsep=period]{caption}
\usepackage{fancyhdr}
\usepackage[hidelinks]{hyperref}
\usepackage{xurl}
\urlstyle{same}
\usepackage{titlesec}
\titleformat{\section}{\Large\bfseries}{\thesection}{0.6em}{}
\titlespacing*{\section}{0pt}{2.4ex plus .6ex}{1ex}
\titleformat{\subsection}{\normalsize\bfseries}{\thesubsection}{0.6em}{}
\titlespacing*{\subsection}{0pt}{1.6ex plus .4ex}{0.5ex}
\pagestyle{fancy}\fancyhf{}
\fancyfoot[R]{\footnotesize\thepage}
\renewcommand{\headrulewidth}{0pt}
\newcolumntype{Y}{>{\raggedright\arraybackslash}X}
\setlength{\parskip}{0.35em}

\title{\bfseries """ + tex(T.TITRE) + r"""\\[0.3em]\large\mdseries """ + tex(T.SOUS_TITRE) + r"""}
\author{\vspace{-2.2em}}
\date{\small\itshape """ + tex(T.DATE) + r"""}

\begin{document}
\maketitle
\thispagestyle{fancy}

\begin{abstract}
""" + tex(T.RESUME) + r"""

\smallskip\noindent\textit{""" + tex(T.MOTS_CLES) + r"""}
\end{abstract}

\begin{center}\fcolorbox{black!40}{black!3}{\parbox{0.92\linewidth}{\footnotesize """ + tex(T.NOTE_IA) + r"""}}\end{center}
"""]
    precedent = None
    en_annexe = False
    for b in T.BLOCS:
        if b[0] == "p" and precedent == "eq":
            L.append("\\noindent ")
        precedent = b[0]
        if b[0] == "h":
            L.append("\n\\section{" + tex(b[1]) + "}\n")
        elif b[0] == "h2":
            L.append("\n\\subsection{" + tex(b[1]) + "}\n")
        elif b[0] == "p":
            L.append(tex(b[1]) + "\n\n")
        elif b[0] == "table":
            _, entetes, lignes, note, *option = b
            n = len(entetes)
            spec = option[0] if option else ("l" + "Y" * (n - 1) if entetes[0] == "" else ">{\\raggedright\\arraybackslash}p{3.3cm}Y>{\\raggedright\\arraybackslash}p{3.1cm}")
            taille = ("\\scriptsize\\setlength{\\tabcolsep}{3pt}" if n > 7 or en_annexe else
                      "\\footnotesize\\setlength{\\tabcolsep}{3.5pt}" if n > 4 else "\\small")
            L.append("\\begin{table}[htbp]\n\\centering" + taille + "\n\\caption{" + tex(legende(note)) + "}\n"
                     "\\begin{tabularx}{\\linewidth}{" + spec + "}\n\\toprule\n"
                     + " & ".join("\\textbf{" + tex(e) + "}" if e else "" for e in entetes) + " \\\\\n\\midrule\n"
                     + "".join(" & ".join(tex(v) for v in l) + " \\\\\n" for l in lignes)
                     + "\\bottomrule\n\\end{tabularx}\n\\end{table}\n")
        elif b[0] == "fig":
            largeur = {"effets": "0.7", "protocole": "0.9"}.get(next((k for k in ("effets", "protocole") if k in b[1]), ""), "0.8")
            L.append("\\begin{figure}[!htbp]\n\\centering\n\\includegraphics[width=" + largeur + "\\linewidth]{"
                     + b[1] + "}\n\\caption{" + tex(legende(b[2])) + "}\n\\end{figure}\n")
        elif b[0] == "eq":                                 # ("eq", formule LaTeX, version texte pour Word)
            L.append("\\begin{equation}\n" + b[1] + "\n\\end{equation}\n")
        elif b[0] == "encadre":
            items = "".join("\\item " + tex(x) + "\n" for x in b[2])
            L.append("\n\\begin{center}\\fcolorbox{black!55}{black!4}{\\parbox{0.94\\linewidth}{\\small\n"
                     "\\textbf{" + tex(b[1]) + "}\n\\begin{itemize}\\setlength{\\itemsep}{1pt}\n" + items
                     + "\\end{itemize}}}\\end{center}\n")
        elif b[0] == "annexe":
            en_annexe = True
            L.append("\n\\clearpage\n\\appendix\n\\section*{" + tex(b[1]) + "}\n"
                     "\\renewcommand{\\thetable}{A\\arabic{table}}\\setcounter{table}{0}\n")
        elif b[0] == "refs":
            L.append("\n\\begin{thebibliography}{9}\n\\small\n")
            for i, r in enumerate(b[1]):
                L.append("\\bibitem{r" + str(i) + "} " + tex(r) + "\n")
            L.append("\\end{thebibliography}\n")
    L.append("\n\\end{document}\n")
    return "".join(L)


def main():
    SORTIE.mkdir(exist_ok=True)
    for b in T.BLOCS:
        if b[0] == "fig":
            shutil.copy(ICI / b[1], SORTIE / b[1])
    (SORTIE / f"{NOM}.tex").write_text(document())
    print("écrit :", SORTIE / f"{NOM}.tex")
    if "--compiler" in sys.argv:
        for moteur in (["latexmk", "-pdf", "-interaction=nonstopmode"], ["tectonic"],
                       ["pdflatex", "-interaction=nonstopmode"]):
            if shutil.which(moteur[0]):
                for _ in range(1 if moteur[0] in ("latexmk", "tectonic") else 2):
                    subprocess.run(moteur + [f"{NOM}.tex"], cwd=SORTIE, check=True)
                print("compilé :", SORTIE / f"{NOM}.pdf")
                return
        print("Aucun moteur LaTeX trouvé (latexmk, tectonic ou pdflatex).")


if __name__ == "__main__":
    main()
