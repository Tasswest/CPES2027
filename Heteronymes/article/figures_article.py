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
from matplotlib import font_manager
for _f in (ICI / "polices").glob("*.otf"):            # même police que le texte LaTeX (Latin Modern)
    font_manager.fontManager.addfont(str(_f))
ENCRE2 = ENCRE                                          # tous les textes en noir
plt.rcParams.update({"font.family": "Latin Modern Roman", "font.size": 9.5, "axes.edgecolor": ENCRE,
                     "axes.labelcolor": ENCRE, "xtick.color": ENCRE, "ytick.color": ENCRE,
                     "axes.titlecolor": ENCRE, "text.color": ENCRE, "axes.unicode_minus": False, "mathtext.fontset": "cm",
                     "figure.facecolor": SURFACE, "axes.facecolor": SURFACE})


def figure_attribution():
    fig, ax = plt.subplots(figsize=(6.4, 3.4))
    for corpus, couleur, nom in [("fr", BLEU, "français"), ("en", ORANGE, "anglais")]:
        s = pd.read_csv(RES / corpus / "08_attribution_par_chanson.csv")
        n = int(s.n_candidats.iloc[0])
        for mode, style, lib in [("meme_periode", "-", "même période"), ("chronologique", "--", "période suivante")]:
            x = s[s["mode"] == mode]
            ax.fill_between(x.k_chansons, 100 * x.top1_ic95_bas, 100 * x.top1_ic95_haut, color=couleur, alpha=.13, lw=0)
            ax.plot(x.k_chansons, 100 * x.top1, style, color=couleur, lw=2, marker="o", ms=5)
            dy = {("fr", "meme_periode"): 5, ("en", "chronologique"): -5}.get((corpus, mode), 0)
            ax.annotate(f"{nom}, {lib} ({n} candidats)", (x.k_chansons.iloc[-1], 100 * x.top1.iloc[-1]),
                        xytext=(6, dy), textcoords="offset points", va="center", fontsize=7.5, color=ENCRE)
    ax.set_xscale("log", base=2); ax.set_xticks([1, 2, 4, 8]); ax.set_xticklabels(["1", "2", "4", "8"])
    ax.set_xlim(0.85, 30); ax.set_ylim(0, 100)
    ax.set_xlabel("nombre de chansons comparées ($\\approx$ 500 mots chacune)")
    ax.set_ylabel("bon artiste classé premier (%)")
    ax.grid(axis="y", color=GRILLE, lw=.8); ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout(); fig.savefig(ICI / "figure_2_attribution.png", dpi=220)
    (ICI / "figure_1_attribution.png").unlink(missing_ok=True)


def figure_effets():
    """Effet local (mesure principale), en trois panneaux selon le type de changement."""
    lignes = []
    for c in ["fr", "en"]:
        r = pd.read_csv(RES / c / "09_robustesse.csv")
        n = pd.read_csv(RES / c / "09_placebos_apparies.csv.gz")
        for x in r.itertuples():
            v = n[n.comparaison == f"{x.artiste}: {x.phase_a} → {x.phase_b}"].burrows_outils_sans_pronoms
            sep = " / " if x.mode == "simultane" else " → "
            court = min(x.n_blocs_a, x.n_blocs_b) < 3
            lib = f"{x.phase_a}{sep}{x.phase_b}" + (" (fr)" if c == "fr" else "")
            lignes.append(dict(type=x.type, lib=lib, e=x.effet, lo=x.ic95_bas, hi=x.ic95_haut,
                               q5=v.quantile(.05), q95=v.quantile(.95), sig=x.p_holm_maxT < 0.05, court=court))
    df = pd.DataFrame(lignes)
    panneaux = [("Changements de nom", df[(df.type == 1) & ~df.court], BLEU, "o"),
                ("Personas successives", df[(df.type == 2) & ~df.court], ORANGE, "s"),
                ("Hétéronymes simultanés", df[(df.type == 3) & ~df.court], AQUA, "D"),
                ("Phases trop courtes (< 3 blocs) : non informatives", df[df.court], ENCRE2, "o")]
    hauteurs = [max(len(p[1]), 1) + 0.8 for p in panneaux]
    fig, axes = plt.subplots(4, 1, figsize=(6.8, 7.8), sharex=True, gridspec_kw={"height_ratios": hauteurs})
    for ax, (titre, g, col, mk) in zip(axes, panneaux):
        g = g.sort_values("e")
        for k, x in enumerate(g.itertuples()):
            ax.plot([x.q5, x.q95], [k, k], color="#d9d8d3", lw=8, solid_capstyle="butt", zorder=1)
            ax.plot([x.q95, x.q95], [k - .32, k + .32], color=ENCRE, lw=1.3, zorder=2)     # seuil de décision
            if np.isfinite(x.lo):
                ax.plot([x.lo, x.hi], [k, k], color=col, lw=1.4, zorder=2)
            ax.scatter([x.e], [k], s=52, marker=mk, zorder=3, color=col if x.sig else SURFACE, edgecolors=col, lw=1.6)
            if x.sig:
                ax.annotate("significatif\n(après correction)", (x.hi, k), xytext=(5, 0), textcoords="offset points",
                            va="center", fontsize=7, color=ENCRE, style="italic")
        ax.set_yticks(range(len(g))); ax.set_yticklabels(list(g.lib), fontsize=8.6)
        ax.set_ylim(-0.7, len(g) - 0.3)
        ax.set_title(titre, fontsize=9.2, loc="left", color=ENCRE)
        ax.axvline(0, color=ENCRE2, lw=.8); ax.axvline(1, color=ENCRE2, lw=.8, ls=":")
        ax.grid(axis="x", color=GRILLE, lw=.6); ax.spines[["top", "right"]].set_visible(False)
    axes[-1].set_xlim(-1.4, 4.3)
    axes[-1].set_xlabel("écart local au-delà de la dérive (0 = même artiste, 1 = autre)")
    fig.tight_layout(h_pad=0.6); fig.savefig(ICI / "figure_3_effets.png", dpi=220)
    (ICI / "figure_2_effets.png").unlink(missing_ok=True)


def figure_ziak():
    """Calibration : distributions « même auteur » et « auteurs différents », et l'écart web7–Ziak."""
    dossier = RES / "ziak_web7"
    m = "burrows_outils_sans_pronoms"
    s = pd.read_csv(dossier / "05_calib_meme_auteur.csv.gz")[m].dropna()
    d = pd.read_csv(dossier / "05_calib_auteurs_differents.csv.gz")[m].dropna()
    cal = pd.read_csv(dossier / "04_calibration.csv").set_index("mesure")
    obs = cal.loc[m, "effet_observe"]
    fig, ax = plt.subplots(figsize=(6.4, 3.0))
    bins = np.linspace(-1.2, 2.6, 60)
    ax.hist(s, bins=bins, density=True, color=AQUA, alpha=.55, label=f"même auteur ({len(s)} paires de témoins)")
    ax.hist(d, bins=bins, density=True, color=ORANGE, alpha=.45, label=f"auteurs différents ({len(d)} paires)")
    ax.axvline(obs, color=ENCRE, lw=1.8)
    haut = ax.get_ylim()[1]
    ax.annotate(f"web7 (avant 2020) – Ziak : {obs:.2f}".replace(".", ","), (obs, haut * .95),
                xytext=(6, 0), textcoords="offset points", fontsize=8, color=ENCRE, ha="left")
    # repères H3 : changements de nom français connus, calculés dans le même espace (même corpus, même échelle)
    h3 = pd.read_csv(dossier / "11_reperes_H3.csv")
    h3 = h3[~h3.changement.str.startswith("web7")]
    for k, x in enumerate(h3.sort_values("effet").itertuples()):
        ax.plot([x.effet], [haut * (.08 + .07 * k)], marker="v", ms=6, color=ENCRE, mfc=SURFACE, zorder=4)
        ax.annotate(x.changement.split(" → ")[1], (x.effet, haut * (.08 + .07 * k)), xytext=(5, 0),
                    textcoords="offset points", va="center", fontsize=6.8, color=ENCRE)
    ax.plot([], [], "v", ms=6, color=ENCRE, mfc=SURFACE, ls="", label="changements de nom français (même espace)")
    ax.set_xlabel("écart de style (mots outils sans pronoms ; 0 = même artiste, 1 = autre artiste)")
    ax.set_ylabel("densité")
    ax.spines[["top", "right"]].set_visible(False); ax.legend(fontsize=7.5, frameon=False, loc="upper right", bbox_to_anchor=(1, 0.86))
    fig.tight_layout(); fig.savefig(ICI / "figure_4_ziak_web7.png", dpi=220)


def figure_protocole():
    """Schéma du protocole : blocs, comparaison locale, placebos appariés."""
    from matplotlib.patches import FancyBboxPatch
    fig, ax = plt.subplots(figsize=(6.6, 2.6)); ax.axis("off"); ax.set_xlim(0, 100); ax.set_ylim(0, 40)

    def boite(x, y, w, h, txt, col, fs=7.2):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.4,rounding_size=1.2", fc=col, ec=ENCRE2, lw=.6))
        ax.text(x + w / 2, y + h / 2, txt, ha="center", va="center", fontsize=fs, color=ENCRE)

    ax.text(1, 37, "Cas étudié (ex. Maître Gims → Gims)", fontsize=8, color=ENCRE, weight="bold")
    for k in range(6):
        boite(1 + k * 5.2, 26, 4.4, 6, "", "#d6e4f5")
        boite(37 + k * 5.2, 26, 4.4, 6, "", "#fbe0d3")
    ax.text(16.5, 23.5, "6 blocs avant ($\\geq$ 1 500 mots)", ha="center", fontsize=7, color=ENCRE2)
    ax.text(52.5, 23.5, "6 blocs après", ha="center", fontsize=7, color=ENCRE2)
    ax.plot([35, 35], [24.5, 34], color=ENCRE, lw=1.2, ls="--"); ax.text(35, 35, "changement de nom", ha="center", fontsize=7)
    boite(70, 25, 29, 9, "effet = distances avant/après\n− distances internes − dérive\n(échelle 0–1)", "#f4f4f2", 7)
    ax.text(1, 16, "Placebos appariés (jusqu'à 4 000 fenêtres chez les témoins)", fontsize=8, color=ENCRE, weight="bold")
    for r, yy in enumerate([7, 1.5]):
        for k in range(6):
            boite(1 + k * 5.2, yy, 4.4, 4, "", "#e8e7e3")
            boite(37 + k * 5.2, yy, 4.4, 4, "", "#e8e7e3")
        ax.plot([35, 35], [yy - .5, yy + 4.5], color=ENCRE2, lw=.8, ls=":")
    boite(70, 2, 29, 10, "même structure, aucun changement\nde nom → distribution de référence\n→ valeur p, max-T, Holm", "#f4f4f2", 7)
    fig.tight_layout(); fig.savefig(ICI / "figure_1_protocole.png", dpi=220)


if __name__ == "__main__":
    figure_protocole(); figure_attribution(); figure_effets(); figure_ziak()
