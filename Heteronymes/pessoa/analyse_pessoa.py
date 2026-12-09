"""Les hétéronymes de Pessoa mesurés avec le protocole de l'étude sur le rap.

    python3 Heteronymes/pessoa/analyse_pessoa.py [--tmin 1000]

Corpus : collecte_pessoa.py (Wikisource, domaine public). Voix : Pessoa orthonyme, Alberto Caeiro,
Ricardo Reis, Álvaro de Campos. Témoins : poètes de langue portugaise (Portugal et Brésil).

Différences avec le rap : les poèmes ne sont pas datés dans la source, et les hétéronymes sont
simultanés (1914-1935). Il n'y a donc pas de correction de dérive (b = 0). Pour la même raison,
les paires « même auteur » de la calibration ne comparent pas deux périodes : ce sont des
partages au hasard des blocs d'un même poète.

1. Effet (équation 2 de l'article) entre l'orthonyme et chaque hétéronyme, et entre hétéronymes,
   sur l'échelle 0 = même poète, 1 = deux poètes différents (échelle s estimée sur les témoins).
2. Calibration : pour chaque comparaison, distribution de la même statistique sur des paires
   « même auteur » (deux moitiés tirées au hasard des blocs d'un témoin) et « auteurs différents »
   (blocs de deux témoins), de mêmes tailles ; centiles, rapport de vraisemblance (densités à noyau,
   chaque témoin pesant autant). Deux versions : tous les témoins, témoins portugais seulement.
3. Attribution : pour chaque bloc d'une voix de Pessoa, voix ou poète le plus proche (distance moyenne
   aux blocs de chaque candidat, le bloc lui-même exclu), et rang de l'orthonyme.
"""
from __future__ import annotations

import argparse
import re
import sys
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import gaussian_kde

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI.parent))
import pilote as P  # noqa: E402
import noyau as N  # noqa: E402

GRAINE = 20261207
K = 6                       # blocs au plus de chaque côté (comme pour le rap)
TIRAGES = 60                # partages ou paires par témoin (ou couple de témoins)
PRINCIPALE = "burrows_outils_sans_pronoms"
VOIX = ["Fernando Pessoa (ortónimo)", "Alberto Caeiro", "Ricardo Reis", "Álvaro de Campos"]
COURT = {"Fernando Pessoa (ortónimo)": "Pessoa", "Alberto Caeiro": "Caeiro", "Ricardo Reis": "Reis",
         "Álvaro de Campos": "Campos"}
OUT = ICI.parent / "resultats" / "pessoa"


def normaliser(t: str) -> str:
    """Rapproche l'orthographe ancienne (éditions scannées) de la moderne, pour tous les textes :
    ph -> f, th -> t, y -> i, consonnes doubles simplifiées, apostrophes d'élision détachées."""
    t = t.lower().replace("’", "'")
    t = re.sub(r"ph", "f", t); t = re.sub(r"th", "t", t)
    t = re.sub(r"(?<=[a-zà-ú])y|y(?=[a-zà-ú])", "i", t)
    t = re.sub(r"([bcdfglmnpt])\1", r"\1", t)
    t = re.sub(r"\b(d|n)'(?=\w)", r"\1e ", t)          # d'elle -> de ele (après ll -> l)
    return t


# Recueils des témoins (catégories Wikisource) : contrôle « autre projet, même poète, sans hétéronyme ».
RECUEILS = {"Cruz e Sousa": {"O Livro Derradeiro": "O Livro Derradeiro", "Últimos Sonetos": "Últimos Sonetos",
                             "Ultimos Sonetos": "Últimos Sonetos", "Broquéis": "Broquéis", "Evocações": "Evocações"},
            "Augusto dos Anjos": {"Eu (Augusto dos Anjos, 1912)": "Eu (1912)", "Obras póstumas": "poèmes posthumes"},
            "Olavo Bilac": {"Tarde": "Tarde", "Panóplias": "Panóplias"},
            "Antero de Quental": {"Sonetos (Antero de Quental, 1880)": "Sonetos", "Odes Modernas": "Odes Modernas",
                                  "Primaveras romanticas (1872)": "Primaveras Românticas"},
            "Guerra Junqueiro": {"Os Simples": "Os Simples", "Contos para a infância": "Contos para a infância"}}


def recueil(auteur, wikitexte):
    for cat in re.findall(r"\[\[Categoria:([^\]|]+)", wikitexte or ""):
        r = RECUEILS.get(auteur, {}).get(cat.strip())
        if r:
            return r
    return "autre"


def charger():
    import json
    c = pd.read_parquet(ICI / "corpus_pessoa.parquet")
    wt = json.loads((ICI / "cache_wikitexte.json").read_text())
    pessoa = c.auteur == "Fernando Pessoa"
    phase_temoin = [recueil(a, wt.get(t)) for a, t in zip(c.auteur, c.titre)]
    d = pd.DataFrame({"artist": np.where(pessoa, "Fernando Pessoa", c.auteur),
                      "phase": np.where(pessoa, c.voix, phase_temoin), "cas": pessoa.values,
                      "year": 0, "title": c.titre, "text": c.texte.map(normaliser), "n_tokens": c.n_mots,
                      "variante": c.variante})
    return d


def etales(idx, k=K):
    idx = np.array(sorted(idx))
    return idx if len(idx) <= k else idx[np.round(np.linspace(0, len(idx) - 1, k)).astype(int)]


def main():
    global K
    ap = argparse.ArgumentParser(); ap.add_argument("--tmin", type=int, default=1000)
    ap.add_argument("--k", type=int, default=6)
    args = ap.parse_args()
    K = args.k
    P.LANGUE = "pt"; P.T_MIN = args.tmin
    OUT.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(GRAINE)
    d = charger()
    b = P.blocs(d)
    variante = d.drop_duplicates("artist").set_index("artist").variante
    b["variante"] = b.artist.map(variante)
    y = np.zeros(len(b))
    reps = P.representations(b)
    vol = b.groupby(["artist", "phase"]).agg(blocs=("n_tokens", "size"), mots=("n_tokens", "sum"))
    vol.to_csv(OUT / f"01_volumes_T{P.T_MIN}_K{K}.csv")
    print(vol.to_string(), flush=True)

    temoins = {a: g.index.values for a, g in b[~b.cas].groupby("artist")}
    # échelle : distance médiane entre deux témoins - distance typique au sein d'un témoin
    s = {}
    t_idx = np.concatenate(list(temoins.values()))
    art = b.artist.values
    for m, rep in reps.items():
        D = P.distance(rep, t_idx, t_idx)
        i, j = np.triu_indices(len(t_idx), 1)
        diff = art[t_idx[i]] != art[t_idx[j]]
        intra = pd.Series(D[i[~diff], j[~diff]]).groupby(art[t_idx[i[~diff]]]).mean().median()
        s[m] = float(np.median(D[i[diff], j[diff]]) - intra)
    print("échelle s :", {k: round(v, 4) for k, v in s.items()}, flush=True)

    def eff(m, A, B):
        return N.effet_ab(reps[m], y, np.asarray(A), np.asarray(B), 0.0, N.lin, s[m])

    voix = {v: b.index[(b.artist == "Fernando Pessoa") & (b.phase == v)].values for v in VOIX}
    lignes, calib_export = [], []
    for va, vb in combinations(VOIX, 2):
        if len(voix[va]) < 2 or len(voix[vb]) < 2:
            continue
        A, B = etales(voix[va]), etales(voix[vb])
        na, nb = len(A), len(B)
        obs = {m: eff(m, A, B) for m in reps}
        for perimetre, garde in [("tous les témoins", lambda a: True),
                                 ("témoins portugais", lambda a: variante[a] == "pt-PT")]:
            tem = {a: ix for a, ix in temoins.items() if garde(a)}
            meme, poids_m = [], []
            for a, ix in tem.items():
                if len(ix) < na + nb:
                    continue
                for _ in range(TIRAGES):
                    p_ = rng.permutation(ix)
                    meme.append((p_[:na], p_[na:na + nb])); poids_m.append(1 / TIRAGES)
            diff, poids_d = [], []
            couples = [(a1, a2) for a1 in tem for a2 in tem if a1 != a2 and len(tem[a1]) >= na and len(tem[a2]) >= nb]
            for a1, a2 in couples:
                for _ in range(max(1, TIRAGES // 6)):
                    diff.append((rng.choice(tem[a1], na, replace=False), rng.choice(tem[a2], nb, replace=False)))
                    poids_d.append(1.0)
            if len(meme) < 20 or len(diff) < 20:
                continue
            for m in reps:
                em = np.array([eff(m, a_, b_) for a_, b_ in meme]); ed = np.array([eff(m, a_, b_) for a_, b_ in diff])
                wm = np.array(poids_m); wd = np.array(poids_d)
                o = obs[m]
                lr = float(gaussian_kde(em, weights=wm)(o)[0] / gaussian_kde(ed, weights=wd)(o)[0])
                lignes.append({"comparaison": f"{COURT[va]} / {COURT[vb]}", "perimetre": perimetre, "mesure": m,
                               "n_blocs_a": na, "n_blocs_b": nb, "effet": o,
                               "centile_meme_auteur": float((wm * (em <= o)).sum() / wm.sum()),
                               "centile_auteurs_differents": float((ed <= o).mean()),
                               "mediane_meme_auteur": float(np.median(em)), "mediane_auteurs_differents": float(np.median(ed)),
                               "rapport_vraisemblance": lr, "auc": float((em[:, None] < ed[None, :]).mean()),
                               "n_temoins_meme_auteur": len({a for a, ix in tem.items() if len(ix) >= na + nb}),
                               "n_paires_meme": len(em), "n_paires_diff": len(ed)})
                if m == PRINCIPALE and perimetre == "tous les témoins":
                    calib_export.append(pd.DataFrame({"comparaison": f"{COURT[va]} / {COURT[vb]}",
                                                      "type": ["même auteur"] * len(em) + ["auteurs différents"] * len(ed),
                                                      "effet": np.r_[em, ed]}))
        r = [l for l in lignes if l["comparaison"] == f"{COURT[va]} / {COURT[vb]}" and l["mesure"] == PRINCIPALE]
        for l in r:
            print(f"{l['comparaison']:18s} {l['perimetre']:18s} effet {l['effet']:.2f}  centile même auteur "
                  f"{l['centile_meme_auteur']:.2f}  auteurs diff. {l['centile_auteurs_differents']:.2f}  "
                  f"RV {l['rapport_vraisemblance']:.3g}  ({l['n_temoins_meme_auteur']} témoins)", flush=True)
    res = pd.DataFrame(lignes)
    res.to_csv(OUT / f"02_effets_calibration_T{P.T_MIN}_K{K}.csv", index=False)
    if calib_export:
        pd.concat(calib_export).to_csv(OUT / f"03_distributions_T{P.T_MIN}_K{K}.csv.gz", index=False)

    # contrôle : deux recueils d'un même témoin (projet différent, sans hétéronyme)
    rec = []
    for a, g in b[~b.cas & (b.phase != "autre")].groupby("artist"):
        livres = {ph: gg.index.values for ph, gg in g.groupby("phase") if len(gg) >= 3}
        for l1, l2 in combinations(sorted(livres), 2):
            A, B = etales(livres[l1]), etales(livres[l2])
            rec.append({"poete": a, "recueil_a": l1, "recueil_b": l2, "n_blocs_a": len(A), "n_blocs_b": len(B),
                        **{f"effet_{m}": eff(m, A, B) for m in reps}})
    rec = pd.DataFrame(rec); rec.to_csv(OUT / f"05_recueils_T{P.T_MIN}_K{K}.csv", index=False)
    if len(rec):
        print(rec[["poete", "recueil_a", "recueil_b", "n_blocs_a", "n_blocs_b", f"effet_{PRINCIPALE}"]].round(2).to_string())

    # attribution : chaque bloc d'une voix, candidat le plus proche
    # candidats : voix de Pessoa et témoins d'au moins 3 blocs (une moyenne sur 1 ou 2 blocs est trop instable)
    cand = {COURT[v]: ix for v, ix in voix.items() if len(ix)} | {a: ix for a, ix in temoins.items() if len(ix) >= 3}
    att = []
    for v, ix in voix.items():
        for i in ix:
            for m in reps:
                sc = {}
                for c, cx in cand.items():
                    cx = cx[cx != i]
                    if len(cx):
                        sc[c] = float(P.distance(reps[m], [i], cx).mean())
                srt = pd.Series(sc).sort_values()
                autres = srt.drop(COURT[v])
                att.append({"voix": COURT[v], "bloc": int(i), "mesure": m, "plus_proche": srt.index[0],
                            "propre_voix_premiere": srt.index[0] == COURT[v],
                            "plus_proche_hors_propre_voix": autres.index[0],
                            "rang_orthonyme_hors_propre_voix": (int(list(autres.index).index("Pessoa")) + 1
                                                                if v != VOIX[0] else np.nan),
                            "n_candidats": len(srt)})
    at = pd.DataFrame(att); at.to_csv(OUT / f"04_attribution_T{P.T_MIN}_K{K}.csv", index=False)
    a = at[at.mesure == PRINCIPALE]
    print(a.groupby("voix").agg(blocs=("bloc", "size"), propre_voix_premiere=("propre_voix_premiere", "mean"),
                                rang_median_orthonyme=("rang_orthonyme_hors_propre_voix", "median")).round(2))
    print(a.groupby(["voix", "plus_proche_hors_propre_voix"]).size().sort_values(ascending=False).head(15))


if __name__ == "__main__":
    main()
