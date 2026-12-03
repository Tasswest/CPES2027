"""Figures de l'article, lues dans les résultats (aucun recalcul).

    python3 Heteronymes/article/figures_article.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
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


def figure_effets():
    """Effet local (mesure principale) avec IC à 95 % et bande des placebos appariés (5-95 %)."""
    lignes = []
    for c in ["fr", "en"]:
        r = pd.read_csv(RES / c / "09_robustesse.csv")
        n = pd.read_csv(RES / c / "09_placebos_apparies.csv.gz")
        for x in r.itertuples():
            cle = f"{x.artiste}: {x.phase_a} → {x.phase_b}"
            v = n[n.comparaison == cle].burrows_outils_sans_pronoms
            sep = " / " if x.mode == "simultane" else " → "
            lib = f"{x.phase_a}{sep}{x.phase_b}" + (" (fr)" if c == "fr" else "")
            if min(x.n_blocs_a, x.n_blocs_b) < 3:
                lib += f"  [{min(x.n_blocs_a, x.n_blocs_b)} bloc{'s' if min(x.n_blocs_a, x.n_blocs_b) > 1 else ''}]"
            lignes.append((x.type, lib, x.effet, x.ic95_bas, x.ic95_haut, v.quantile(.05), v.quantile(.95),
                           x.p_holm_maxT < 0.05))
    lignes.sort(key=lambda t: (t[0], t[1]))
    styles = {1: (BLEU, "o", "nom seul"), 2: (ORANGE, "s", "persona successive"), 3: (AQUA, "D", "hétéronyme simultané")}
    fig, ax = plt.subplots(figsize=(6.6, 6.2))
    n = len(lignes); vus = set()
    for k, (t, lib, e, lo, hi, q5, q95, sig) in enumerate(lignes):
        y = n - 1 - k
        ax.plot([q5, q95], [y, y], color=GRILLE, lw=7, solid_capstyle="butt", zorder=1,
                label="placebos appariés (5–95 %)" if "nul" not in vus else None); vus.add("nul")
        col, mk, nom = styles[t]
        if np.isfinite(lo):
            ax.plot([lo, hi], [y, y], color=col, lw=1.4, zorder=2)
        ax.scatter([e], [y], s=52, marker=mk, zorder=3, color=col if sig else SURFACE, edgecolors=col, lw=1.6,
                   label=nom if t not in vus else None); vus.add(t)
    ax.set_yticks(range(n)); ax.set_yticklabels([l[1] for l in lignes][::-1], fontsize=8)
    ax.axvline(0, color=ENCRE2, lw=.8); ax.axvline(1, color=ENCRE2, lw=.8, ls=":")
    ax.text(-0.05, n - .2, "même artiste", fontsize=7, color=ENCRE2, ha="right")
    ax.text(1.05, n - .2, "autre artiste", fontsize=7, color=ENCRE2, ha="left")
    ax.scatter([], [], s=52, marker="o", color=ENCRE2, label="symbole plein : significatif après correction")
    ax.set_xlim(-1.4, 3.4); ax.set_ylim(-.7, n + .3)
    ax.set_xlabel("écart de style local, au-delà de la dérive (mesure principale)")
    ax.grid(axis="x", color=GRILLE, lw=.6); ax.spines[["top", "right"]].set_visible(False)
    ax.legend(fontsize=7, frameon=False, loc="upper center", bbox_to_anchor=(0.4, -0.09), ncol=2)
    fig.tight_layout(); fig.savefig(ICI / "figure_2_effets.png", dpi=220)


if __name__ == "__main__":
    figure_attribution(); figure_effets()
