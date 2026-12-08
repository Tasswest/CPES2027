"""Enquête exploratoire : les textes publiés sous le nom de Ziak sont-ils compatibles avec une plume commune avec web7 ?

    python3 Heteronymes/ziak_web7.py

Hypothèse publique (presse, 2023), non établie : web7 (ex-7 Jaws) écrirait les textes de Ziak.
On ne teste pas qui porte le masque, mais la compatibilité stylistique de deux ensembles de textes.

Données : corpus français strict (option 1) pour les témoins ; textes de Ziak et de web7 nettoyés
par la même chaîne (validation_alias_donnees.supplementary : titres avec invités retirés, notices
Genius retirées, noms et alias masqués), jusqu'en 2025. Les titres de web7 rangés dans un album de
Ziak (Akimbo, Chrome, Essonne History X) sont retirés de la référence web7.

Statistique : l'effet local de robustesse.py (échelle 0 = même artiste, 1 = autre artiste), entre
au plus K blocs du candidat et au plus K blocs de Ziak.

Tests :
1. rang de web7 parmi tous les candidats (même statistique), stabilité par bootstrap des blocs de Ziak ;
2. calibration : distribution de la statistique pour des paires « même auteur » (fenêtres d'un témoin)
   et « auteurs différents » (fenêtres de deux témoins, la seconde contemporaine de Ziak), à structure
   égale ; percentiles, rapport de vraisemblance (densités par noyau), AUC ;
3. contrôles positifs (changements de nom français connus) et négatifs (paires d'auteurs différents
   tenues à part) : taux de détection et de fausses alertes du rapport de vraisemblance ;
4. les quatre mesures ;
5. chaque période de Ziak séparément.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import gaussian_kde

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI)); sys.path.insert(0, str(ICI.parent))
import pilote as P  # noqa: E402
import noyau as N  # noqa: E402

K = 6
ANNEE_GALERIE = 2015
GRAINE = 20261204
N_CALIB = 4000
N_BOOT = 500
ALBUMS_ZIAK = {"akimbo", "chrome", "essonne history x"}
PERIODES_ZIAK = [("Ziak 2020-2022 (Akimbo)", 2020, 2022), ("Ziak 2023 (Chrome)", 2023, 2023),
                 ("Ziak 2024-2025 (Essonne History X)", 2024, 2025)]
CONTROLES_POSITIFS = [("Gims", "Maître Gims", "Gims"), ("Dinos", "Dinos Punchlinovic", "Dinos"),
                      ("Ateyaba", "Joke", "Ateyaba"), ("Disiz", "Disiz la Peste", "Disiz")]
OUT = ICI / "resultats" / "ziak_web7"


def charger():
    P.LANGUE = "fr"
    P.CAS = pd.read_csv(ICI / "cas.csv", comment="#")
    if P.MODE_COMPTES:                       # caractéristiques publiées : blocs déjà formés
        import json
        meta = json.loads((P.CARACT / "metadonnees.json").read_text())
        return P.lire_comptes("ziak"), meta["ziak_titres_web7_retires"]
    import validation_alias_donnees as vad
    base = P.preparer(P.charger_corpus(False))
    sup = vad.supplementary()
    sup = sup[sup.artist.isin(["Ziak", "web7"])].copy()
    album = sup.album.fillna("").str.lower().str.strip()
    retire = (sup.artist == "web7") & album.isin(ALBUMS_ZIAK)
    titres_ziak = set(sup[sup.artist == "Ziak"].title.str.lower())
    retire |= (sup.artist == "web7") & sup.title.str.lower().isin(titres_ziak)
    sup = sup[~retire].copy()
    sup["cas"] = True
    sup["phase"] = None
    for nom, a0, a1 in PERIODES_ZIAK:
        sup.loc[(sup.artist == "Ziak") & sup.year.between(a0, a1), "phase"] = nom
    sup.loc[(sup.artist == "web7") & (sup.year <= 2019), "phase"] = "web7 avant 2020"
    sup.loc[(sup.artist == "web7") & sup.year.between(2020, 2025), "phase"] = "web7 2020-2025"
    sup = sup[sup.phase.notna()]
    cols = ["artist", "title", "year", "text", "n_tokens", "phase", "cas"]
    d = pd.concat([base[cols], sup[cols]], ignore_index=True)
    if P.QUASI_DOUBLONS:
        d = P.retirer_quasi_doublons(d)
    return d, int(retire.sum())


def plus_proches(idx, y, centre, k=K):
    idx = sorted(idx, key=lambda i: (abs(y[i] - centre), i))[:k]
    return np.array(sorted(idx, key=lambda i: y[i]))


def etales(idx, y, k=K):
    idx = np.array(sorted(idx, key=lambda i: y[i]))
    return idx if len(idx) <= k else idx[np.round(np.linspace(0, len(idx) - 1, k)).astype(int)]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(GRAINE)
    d, n_retires = charger()
    b = P.blocs(d)
    y = b.annee.values.astype(float)
    reps = P.representations(b)
    para = N.parametres(reps, b)
    methodes = list(reps)
    M = "burrows_outils_sans_pronoms"

    def eff(m, A, B):
        return N.effet_ab(reps[m], y, A, B, para[m]["lin"], N.lin, para[m]["s"])

    vol = b[b.artist.isin(["Ziak", "web7"])].groupby(["artist", "phase"]).agg(
        blocs=("annee", "size"), mots=("n_tokens", "sum"), annee_min=("annee", "min"), annee_max=("annee", "max"))
    vol.to_csv(OUT / "01_volumes.csv")
    print(vol, f"\n{n_retires} titres de web7 retirés (albums ou titres de Ziak)", flush=True)

    ziak_tout = b.index[b.artist == "Ziak"].values
    B_tout = etales(ziak_tout, y)
    centre = y[B_tout].mean()
    w_av = b.index[(b.artist == "web7") & (b.phase == "web7 avant 2020")].values
    w_rec = b.index[(b.artist == "web7") & (b.phase == "web7 2020-2025")].values
    A_w7 = plus_proches(w_av, y, 2019.5)                     # référence principale : web7 avant Ziak
    A_w7_rec = plus_proches(w_rec, y, centre)

    # ---------------------------------------------------------- test 1 : rang dans la galerie
    temoins = {a: g.index.values for a, g in b[~b.cas].groupby("artist") if len(g) >= 3}
    # galerie : artistes contemporains (au moins 3 blocs datés de 2015 ou après), pour que la
    # correction de dérive ne soit jamais extrapolée sur des décennies ; critère fixé avant calcul
    galerie = {}
    for a, ix in temoins.items():
        recents = [i for i in ix if y[i] >= ANNEE_GALERIE]
        if len(recents) >= 3:
            galerie[a] = plus_proches(recents, y, centre)
    galerie["web7 (avant 2020)"] = A_w7
    lignes = []
    for m in methodes:
        sc = {a: eff(m, A, B_tout) for a, A in galerie.items()}
        s = pd.Series(sc).sort_values()
        rang = int((s < sc["web7 (avant 2020)"]).sum()) + 1
        lignes.append({"mesure": m, "effet_web7": sc["web7 (avant 2020)"], "rang_web7": rang, "n_candidats": len(s),
                       "premier": s.index[0], "effet_premier": s.iloc[0],
                       "effet_web7_recent": eff(m, A_w7_rec, B_tout), "cinq_premiers": " | ".join(s.index[:5])})
    t1 = pd.DataFrame(lignes); t1.to_csv(OUT / "02_rang_galerie.csv", index=False)
    print(t1.round(3).to_string(index=False), flush=True)
    # stabilité : bootstrap des blocs de Ziak, mesure principale
    ranks = []
    for _ in range(N_BOOT):
        Bb = rng.choice(ziak_tout, len(B_tout))
        sc = {a: eff(M, A, Bb) for a, A in galerie.items()}
        ranks.append(1 + sum(v < sc["web7 (avant 2020)"] for v in sc.values()))
    ranks = np.array(ranks)
    stab = {"rang_median": float(np.median(ranks)), "part_premier": float((ranks == 1).mean()),
            "part_top5": float((ranks <= 5).mean()), "rang_q05": float(np.quantile(ranks, .05)),
            "rang_q95": float(np.quantile(ranks, .95))}
    pd.Series(stab).to_csv(OUT / "03_stabilite_rang.csv")
    print("stabilité du rang de web7 :", stab, flush=True)

    # ---------------------------------------------------------- test 2 : calibration
    ecart_obs = np.abs(y[A_w7][:, None] - y[B_tout][None, :]).mean()
    na, nb = len(A_w7), len(B_tout)
    tol = max(1.5, 0.5 * ecart_obs)
    ordonnes = [np.array(sorted(ix, key=lambda i: y[i])) for ix in temoins.values()]
    meme = []
    for idx in ordonnes:
        for s0 in range(0, len(idx) - na - nb + 1):
            A, B = idx[s0:s0 + na], idx[s0 + na:s0 + na + nb]
            if abs(np.abs(y[A][:, None] - y[B][None, :]).mean() - ecart_obs) <= tol:
                meme.append((A, B))
    # auteurs différents : la seconde fenêtre est contemporaine de Ziak (blocs 2018-2025)
    fen_a = [(i, idx[s0:s0 + na]) for i, idx in enumerate(ordonnes) for s0 in range(0, len(idx) - na + 1)]
    fen_b = [(i, idx[s0:s0 + nb]) for i, idx in enumerate(ordonnes) for s0 in range(0, len(idx) - nb + 1)
             if y[idx[s0:s0 + nb]].min() >= 2018]
    diff = []
    essais = 0
    while len(diff) < N_CALIB and essais < 200 * N_CALIB:
        essais += 1
        ia, A = fen_a[rng.integers(len(fen_a))]; ib, B = fen_b[rng.integers(len(fen_b))]
        if ia != ib and abs(np.abs(y[A][:, None] - y[B][None, :]).mean() - ecart_obs) <= tol:
            diff.append((A, B))
    if len(meme) > N_CALIB:
        meme = [meme[i] for i in rng.choice(len(meme), N_CALIB, replace=False)]
    print(f"calibration : {len(meme)} paires même auteur, {len(diff)} paires auteurs différents", flush=True)
    calib = {}
    for m in methodes:
        calib[m] = (np.array([eff(m, A, B) for A, B in meme]), np.array([eff(m, A, B) for A, B in diff]))
    lignes = []
    for m in methodes:
        s_, d_ = calib[m]; s_ = s_[np.isfinite(s_)]; d_ = d_[np.isfinite(d_)]
        obs = eff(m, A_w7, B_tout)
        f_s, f_d = gaussian_kde(s_), gaussian_kde(d_)
        auc = float((s_[:, None] < d_[None, :]).mean())            # P(même auteur plus proche)
        seuil = np.quantile(s_, 0.90)                              # détecte 90 % des « même auteur »
        lignes.append({"mesure": m, "effet_observe": obs,
                       "percentile_meme_auteur": float((s_ <= obs).mean()),
                       "percentile_auteurs_differents": float((d_ <= obs).mean()),
                       "mediane_meme_auteur": float(np.median(s_)), "mediane_auteurs_differents": float(np.median(d_)),
                       "rapport_vraisemblance": float(f_s(obs)[0] / f_d(obs)[0]), "auc": auc,
                       "faux_positifs_a_90pct_detection": float((d_ <= seuil).mean())})
    t2 = pd.DataFrame(lignes); t2.to_csv(OUT / "04_calibration.csv", index=False)
    pd.DataFrame({m: pd.Series(calib[m][0]) for m in methodes}).to_csv(OUT / "05_calib_meme_auteur.csv.gz", index=False)
    pd.DataFrame({m: pd.Series(calib[m][1]) for m in methodes}).to_csv(OUT / "05_calib_auteurs_differents.csv.gz", index=False)
    print(t2.round(3).to_string(index=False), flush=True)

    # ---------------------------------------------------------- test 3 : contrôles positifs et négatifs
    s_, d_ = calib[M]; s_ = s_[np.isfinite(s_)]; d_ = d_[np.isfinite(d_)]
    moitie_s = rng.permutation(len(s_)); moitie_d = rng.permutation(len(d_))
    fs = gaussian_kde(s_[moitie_s[: len(s_) // 2]]); fd = gaussian_kde(d_[moitie_d[: len(d_) // 2]])
    lr_s = fs(s_[moitie_s[len(s_) // 2:]]) / fd(s_[moitie_s[len(s_) // 2:]])
    lr_d = fs(d_[moitie_d[len(d_) // 2:]]) / fd(d_[moitie_d[len(d_) // 2:]])
    ctrl = [{"controle": "même auteur (témoins tenus à part)", "n": len(lr_s), "part_LR_sup_1": float((lr_s > 1).mean()),
             "part_LR_sup_10": float((lr_s > 10).mean())},
            {"controle": "auteurs différents (témoins tenus à part)", "n": len(lr_d), "part_LR_sup_1": float((lr_d > 1).mean()),
             "part_LR_sup_10": float((lr_d > 10).mean())}]
    for art, pa, pb in CONTROLES_POSITIFS:
        ia = b.index[(b.artist == art) & (b.phase == pa)].values; ib = b.index[(b.artist == art) & (b.phase == pb)].values
        A = np.array(sorted(ia, key=lambda i: y[i])[-na:]); B = np.array(sorted(ib, key=lambda i: y[i])[:nb])
        e = eff(M, A, B)
        ctrl.append({"controle": f"changement de nom : {pa} → {pb}", "n": 1, "effet": e,
                     "LR": float(fs(e)[0] / fd(e)[0]), "ecart_annees": float(np.abs(y[A][:, None] - y[B][None, :]).mean())})
    t3 = pd.DataFrame(ctrl); t3.to_csv(OUT / "06_controles.csv", index=False)
    print(t3.round(3).to_string(index=False), flush=True)

    # ---------------------------------------------------------- test 5 : par période de Ziak
    lignes = []
    for nom, _, _ in PERIODES_ZIAK:
        ix = b.index[(b.artist == "Ziak") & (b.phase == nom)].values
        if len(ix) == 0:
            continue
        Bp = etales(ix, y)
        for m in methodes:
            obs = eff(m, A_w7, Bp)
            s_, d_ = calib[m]; s_ = s_[np.isfinite(s_)]; d_ = d_[np.isfinite(d_)]
            lignes.append({"periode": nom, "blocs": len(Bp), "mesure": m, "effet": obs,
                           "percentile_meme_auteur": float((s_ <= obs).mean()),
                           "percentile_auteurs_differents": float((d_ <= obs).mean())})
    t5 = pd.DataFrame(lignes); t5.to_csv(OUT / "07_par_periode.csv", index=False)
    print(t5[t5.mesure == M].round(3).to_string(index=False), flush=True)


if __name__ == "__main__":
    main()
