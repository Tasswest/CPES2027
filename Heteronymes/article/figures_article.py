"""Figures de l'article, lues dans les résultats (aucun recalcul).

    python3 Heteronymes/article/figures_article.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ICI = Path(__file__).resolve().parent
RES = ICI.parent / "resultats"
SURFACE, ENCRE, ENCRE2, GRILLE = "#fcfcfb", "#0b0b0b", "#52514e", "#e8e7e3"
BLEU, ORANGE, AQUA = "#2a78d6", "#eb6834", "#1baf7a"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.edgecolor": ENCRE2,
                     "axes.labelcolor": ENCRE2, "xtick.color": ENCRE2, "ytick.color": ENCRE2,
                     "figure.facecolor": SURFACE, "axes.facecolor": SURFACE})


def figure_attribution():
    fig, ax = plt.subplots(figsize=(6.4, 3.4))
    for corpus, couleur, nom in [("fr", BLEU, "français"), ("en", ORANGE, "anglais")]:
        s = pd.read_csv(RES / corpus / "08_attribution_par_chanson.csv")
        n = int(s.n_candidats.iloc[0])
        for mode, style, lib in [("meme_periode", "-", "même période"), ("chronologique", "--", "période suivante")]:
            x = s[s["mode"] == mode]
            ax.plot(x.k_chansons, 100 * x.top1, style, color=couleur, lw=2, marker="o", ms=5)
            dy = {("fr", "meme_periode"): 5, ("en", "chronologique"): -5}.get((corpus, mode), 0)
            ax.annotate(f"{nom}, {lib} ({n} candidats)", (x.k_chansons.iloc[-1], 100 * x.top1.iloc[-1]),
                        xytext=(6, dy), textcoords="offset points", va="center", fontsize=7.5, color=ENCRE)
    ax.set_xscale("log", base=2); ax.set_xticks([1, 2, 4, 8]); ax.set_xticklabels(["1", "2", "4", "8"])
    ax.set_xlim(0.85, 30); ax.set_ylim(0, 100)
    ax.set_xlabel("nombre de chansons comparées (≈ 500 mots chacune)")
    ax.set_ylabel("bon artiste classé premier (%)")
    ax.grid(axis="y", color=GRILLE, lw=.8); ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout(); fig.savefig(ICI / "figure_1_attribution.png", dpi=220)


LIGNES = [  # (corpus, artiste, phase_a, phase_b, étiquette, type, remarque)
    ("fr", "Gims", "Maître Gims", "Gims", "Maître Gims → Gims", 1, ""),
    ("fr", "Dinos", "Dinos Punchlinovic", "Dinos", "Dinos Punchlinovic → Dinos", 1, ""),
    ("en", "Snoop Dogg", "Snoop Doggy Dogg", "Snoop Dogg", "Snoop Doggy Dogg → Snoop Dogg", 1, ""),
    ("en", "Kendrick Lamar", "K.Dot", "Kendrick Lamar", "K.Dot → Kendrick Lamar", 1, ""),
    ("en", "Common", "Common Sense", "Common", "Common Sense → Common", 1, ""),
    ("fr", "Ateyaba", "Joke", "Ateyaba", "Joke → Ateyaba", 2, ""),
    ("en", "Machine Gun Kelly", "Machine Gun Kelly", "mgk", "Machine Gun Kelly → mgk", 2, "autres plumes"),
    ("en", "Snoop Dogg", "Snoop Dogg", "Snoop Lion", "Snoop Dogg → Snoop Lion", 2, "autres plumes"),
    ("en", "Kid Cudi", "Kid Cudi", "WZRD", "Kid Cudi → WZRD", 2, "1 bloc"),
    ("fr", "Disiz", "Disiz la Peste", "Peter Punk", "Disiz la Peste → Peter Punk", 2, "1 bloc"),
    ("fr", "Disiz", "Peter Punk", "Disiz", "Peter Punk → Disiz", 2, "1 bloc"),
    ("en", "MF DOOM", "MF DOOM", "Viktor Vaughn", "MF DOOM / Viktor Vaughn", 3, ""),
    ("en", "RZA", "RZA", "Bobby Digital", "RZA / Bobby Digital", 3, ""),
    ("en", "Kool Keith", "Kool Keith", "Dr. Dooom", "Kool Keith / Dr. Dooom", 3, ""),
    ("en", "Mac Miller", "Mac Miller", "Delusional Thomas", "Mac Miller / Delusional Thomas", 3, ""),
    ("en", "Kool Keith", "Kool Keith", "Dr. Octagon", "Kool Keith / Dr. Octagon", 3, ""),
    ("en", "Del", "Del the Funky Homosapien", "Deltron 3030", "Del / Deltron 3030", 3, ""),
]


def figure_effets():
    eff = {c: pd.read_csv(RES / c / "03_effet_pseudonyme.csv") for c in ["fr", "en"]}
    pla = {c: pd.read_csv(RES / c / "04_placebos_temoins.csv") for c in ["fr", "en"]}
    styles = {1: (BLEU, "o", "nom seul"), 2: (ORANGE, "s", "persona successive"), 3: (AQUA, "D", "hétéronyme simultané")}
    fig, ax = plt.subplots(figsize=(6.6, 6.0))
    n = len(LIGNES)
    vus = set()
    for i, (c, art, a, b, lib, t, rem) in enumerate(LIGNES):
        y = n - 1 - i
        e = eff[c]; sel = (e.artiste == art) & (e.phase_a == a) & (e.phase_b == b)
        v = e[sel & (e.methode == "burrows_outils_sans_pronoms")].echelle_0_1.iloc[0]
        car = e[sel & (e.methode == "cosine_delta_car3")].echelle_0_1.iloc[0]
        p = pla[c][pla[c].methode == "burrows_outils_sans_pronoms"].echelle_0_1
        ax.plot([p.quantile(.05), p.quantile(.95)], [y, y], color=GRILLE, lw=7, solid_capstyle="butt", zorder=1)
        ax.scatter([car], [y], s=34, facecolors="none", edgecolors=ENCRE2, lw=1, zorder=2,
                   label="caractères (Cosine Delta)" if "car" not in vus else None); vus.add("car")
        col, mk, nom = styles[t]
        ax.scatter([v], [y], s=48, color=col, marker=mk, edgecolors=SURFACE, lw=1.5, zorder=3,
                   label=f"mots outils sans pronoms · {nom}" if t not in vus else None); vus.add(t)
        if rem:
            ax.annotate(rem, (max(v, car), y), xytext=(8, 0), textcoords="offset points", va="center",
                        fontsize=7, color=ENCRE2, style="italic")
    ax.set_yticks(range(n)); ax.set_yticklabels([l[4] + (" (fr)" if l[0] == "fr" else "") for l in LIGNES][::-1], fontsize=8)
    ax.axvline(0, color=ENCRE2, lw=.8); ax.axvline(1, color=ENCRE2, lw=.8, ls=":")
    ax.text(0, n - .2, "même artiste", fontsize=7, color=ENCRE2, ha="center")
    ax.text(1, n - .2, "autre artiste", fontsize=7, color=ENCRE2, ha="center")
    ax.set_xlim(-1.0, 2.3); ax.set_ylim(-.7, n + .3)
    ax.set_xlabel("écart de style au-delà de la dérive temporelle")
    ax.grid(axis="x", color=GRILLE, lw=.6); ax.spines[["top", "right"]].set_visible(False)
    ax.legend(fontsize=7, frameon=False, loc="upper center", bbox_to_anchor=(0.4, -0.09), ncol=2)
    fig.tight_layout(); fig.savefig(ICI / "figure_2_effets.png", dpi=220)


if __name__ == "__main__":
    figure_attribution(); figure_effets()
