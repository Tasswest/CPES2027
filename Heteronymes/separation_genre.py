"""Séparer l'effet d'une persona de celui d'un changement de registre (rap -> chant).

    python3 Heteronymes/separation_genre.py --corpus fr
    python3 Heteronymes/separation_genre.py --corpus en

Idée : un artiste ordinaire qui chante davantage sur certains titres change déjà de
style, sans changer de nom. On mesure combien, puis on retranche cet effet attendu
de celui des personas.

1. Registre d'une chanson, mesuré sur les paroles brutes (balises retirées) :
   - part des lignes répétées dans la chanson (refrains, hooks chantés) ;
   - nombre moyen de mots par ligne (un couplet rappé est plus dense).
   Score = z(répétition) - z(mots par ligne) : plus il est élevé, plus le titre est « chanté ».
   Les étiquettes Genius (rap/pop/rock) ne servent pas : la page Snoop Lion est étiquetée « rap ».
2. Témoins : chaque carrière est coupée en deux selon le registre (titres au-dessus
   et au-dessous de la médiane de l'artiste). On mesure l'effet entre ces deux moitiés
   avec exactement la méthode du pilote (blocs, dérive temporelle, échelle 0-1),
   ainsi que l'écart de registre entre elles.
3. Régression sur les témoins : effet attendu = a + b x écart de registre.
4. Pour chaque comparaison de phases d'un cas : effet observé, écart de registre,
   effet attendu du seul registre, effet net (résidu), et rang de ce résidu parmi
   les résidus des témoins.
"""
from __future__ import annotations

import argparse
import re
import sys
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
import pilote as P  # noqa: E402


def registre(paroles: str) -> tuple[float, float]:
    lignes = [l.strip().lower() for l in str(paroles).splitlines()
              if l.strip() and not re.match(r"^\[.*\]$", l.strip())]
    if len(lignes) < 4:
        return np.nan, np.nan
    c = Counter(lignes)
    rep = sum(v for v in c.values() if v > 1) / len(lignes)
    return rep, float(np.mean([len(l.split()) for l in lignes]))


def charger(corpus: str) -> pd.DataFrame:
    P.LANGUE = "en" if corpus == "en" else "fr"
    if corpus == "en":
        P.CAS = pd.read_csv(ICI / "cas_en.csv", comment="#")
        d = P.preparer_en(P.charger_en())
        brut = d.lyrics
    else:
        P.CAS = pd.read_csv(ICI / "cas.csv", comment="#")
        d = P.preparer(P.charger_fr(corpus))
        source = "corpus_sans_invites.csv" if corpus == "fr2" else "corpus_sans_feats.csv"
        src = pd.read_csv(P.ROOT / "donnees" / source, usecols=["url", "lyrics"]).drop_duplicates("url")
        brut = d.url.map(src.set_index("url").lyrics)
    r = [registre(t) for t in brut]
    d["rep"] = [x[0] for x in r]
    d["mots_ligne"] = [x[1] for x in r]
    d = d.dropna(subset=["rep", "mots_ligne"]).copy()
    z = lambda x: (x - x.mean()) / x.std()
    d["registre"] = z(d.rep) - z(d.mots_ligne)
    # témoins : moitié « chantée » / moitié « rappée » de leur propre carrière
    t = ~d.cas
    med = d[t].groupby("artist").registre.transform("median")
    d.loc[t, "phase"] = np.where(d.loc[t, "registre"] > med, "chante", "rappe")
    return d


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--corpus", choices=["fr", "fr2", "en"], default="fr")
    corpus = ap.parse_args().corpus
    res = ICI / "resultats" / corpus; fig = ICI / "figures" / corpus
    d = charger(corpus)
    b = P.blocs(d)
    reg_phase = d.groupby(["artist", "phase"]).registre.mean()
    rep_phase = d.groupby(["artist", "phase"]).rep.mean()
    print(f"{corpus} : {b.artist.nunique()} artistes, {len(b)} blocs", flush=True)

    temoins_all, cas_all = [], []
    for methode, D in P.distances(b).items():
        p_t = P.paires_intra(b, D, ~b.cas)
        pente = P.pente_derive(p_t)
        echelle = P.reference_inter(b, D) - P.base_meme_artiste(p_t, pente)
        rows = []
        for artiste, p in p_t.groupby("artist"):
            e = P.effet(p, "rappe", "chante", pente, echelle)
            if e and ("chante" in reg_phase[artiste]) and ("rappe" in reg_phase[artiste]):
                rows.append({"methode": methode, "artist": artiste,
                             "ecart_registre": reg_phase[artiste]["chante"] - reg_phase[artiste]["rappe"], **e})
        tm = pd.DataFrame(rows)
        a_, b_ = np.polyfit(tm.ecart_registre, tm.echelle_0_1, 1)[::-1]
        tm["attendu"] = a_ + b_ * tm.ecart_registre
        tm["residu_net"] = tm.echelle_0_1 - tm.attendu
        r2 = 1 - (tm.residu_net ** 2).sum() / ((tm.echelle_0_1 - tm.echelle_0_1.mean()) ** 2).sum()
        temoins_all.append(tm)
        print(f"{methode} : effet = {a_:.3f} + {b_:.3f} x écart de registre (R² = {r2:.2f}, n = {len(tm)})", flush=True)

        p_c = P.paires_intra(b, D, b.cas)
        for c in P.CAS[["artiste"]].drop_duplicates().itertuples():
            phases = list(P.CAS[P.CAS.artiste == c.artiste].sort_values("annee_debut", kind="stable").phase.drop_duplicates())
            pa = p_c[p_c.artist == c.artiste]
            for k in range(len(phases)):
                for l in range(k + 1, len(phases)):
                    e = P.effet(pa, phases[k], phases[l], pente, echelle)
                    if not e:
                        continue
                    g = abs(reg_phase[c.artiste][phases[l]] - reg_phase[c.artiste][phases[k]])
                    att = a_ + b_ * g
                    net = e["echelle_0_1"] - att
                    cas_all.append({"methode": methode, "artiste": c.artiste, "phase_a": phases[k], "phase_b": phases[l],
                                    "repetition_a": rep_phase[c.artiste][phases[k]],
                                    "repetition_b": rep_phase[c.artiste][phases[l]],
                                    "ecart_registre": g, "effet_observe": e["echelle_0_1"],
                                    "attendu_registre": att, "effet_net": net,
                                    "p_net": (1 + (tm.residu_net >= net).sum()) / (1 + len(tm)),
                                    "pente_registre": b_, "r2_registre": r2})
    tm = pd.concat(temoins_all); cs = pd.DataFrame(cas_all)
    tm.to_csv(res / "06_registre_temoins.csv", index=False)
    cs.to_csv(res / "07_effet_net_registre.csv", index=False)
    pd.set_option("display.width", 250)
    print(cs[["methode", "artiste", "phase_a", "phase_b", "repetition_a", "repetition_b", "ecart_registre",
              "effet_observe", "attendu_registre", "effet_net", "p_net"]].round(3).to_string(index=False))
    figure(tm, cs, fig)


def figure(tm, cs, fig):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    methodes = list(cs.methode.unique())
    f, axes = plt.subplots(1, len(methodes), figsize=(6.2 * len(methodes), 5.2))
    for ax, m in zip(np.atleast_1d(axes), methodes):
        t = tm[tm.methode == m]; c = cs[cs.methode == m]
        ax.scatter(t.ecart_registre, t.echelle_0_1, s=12, color="#c9ccd3", label="témoins : moitié chantée vs rappée")
        xs = np.linspace(0, max(t.ecart_registre.max(), c.ecart_registre.max()) * 1.05, 50)
        a_, b_ = np.polyfit(t.ecart_registre, t.echelle_0_1, 1)[::-1]
        sd = t.residu_net.std()
        ax.plot(xs, a_ + b_ * xs, color="#555", lw=1.2, label="effet attendu du registre seul")
        ax.fill_between(xs, a_ + b_ * xs - 2 * sd, a_ + b_ * xs + 2 * sd, color="#555", alpha=.08, lw=0)
        ax.scatter(c.ecart_registre, c.effet_observe, s=40, color="#d9822b", zorder=3, label="cas (persona ou nouveau nom)")
        for r in c.itertuples():
            ax.annotate(f"{r.phase_a} → {r.phase_b}", (r.ecart_registre, r.effet_observe), xytext=(4, 2),
                        textcoords="offset points", fontsize=6.5)
        ax.set_xlabel("écart de registre entre les deux phases (plus = plus « chanté »)")
        ax.set_ylabel("effet (0 = même artiste, 1 = autre artiste)")
        ax.set_title(m.replace("_", " ")); ax.axhline(0, color="black", lw=.6)
    np.atleast_1d(axes)[0].legend(fontsize=7, frameon=False, loc="upper left")
    f.suptitle("Persona ou registre ? L'effet attendu du seul passage au chant, estimé sur les témoins")
    f.tight_layout(); f.savefig(fig / "02_persona_ou_registre.png", dpi=160)


if __name__ == "__main__":
    main()
