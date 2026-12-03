"""Peut-on attribuer correctement une chanson à son artiste ?

    python3 Heteronymes/attribution_chanson.py --corpus fr
    python3 Heteronymes/attribution_chanson.py --corpus en

Pour chaque artiste témoin (sans changement de nom, au moins 16 chansons) :
- profil de référence = sa première moitié de carrière (chansons les plus anciennes) ;
- requête = k chansons tirées au hasard dans sa seconde moitié, réunies en un texte ;
- on classe tous les profils de référence par Cosine Delta (trigrammes de caractères)
  et on note le rang du bon artiste.
Variante « même période » : la carrière est mélangée puis coupée en deux moitiés
disjointes (aucune chanson à la fois en référence et en requête). k = 1, 2, 4, 8
chansons réunies en un seul texte (somme de leurs comptes de trigrammes) ; 100 tirages ; vocabulaire et standardisation
appris sur les seules références ; IC à 95 % par bootstrap des artistes.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import CountVectorizer

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
import pilote as P  # noqa: E402

K = [1, 2, 4, 8]
TIRAGES = 100
MIN_CHANSONS = 16


def comptes_chansons(d: pd.DataFrame):
    """Trigrammes de caractères comptés une fois par chanson (matrice creuse chansons × trigrammes).
    Une référence ou une requête de k chansons est la somme de leurs comptes."""
    from scipy import sparse
    cv = CountVectorizer(analyzer="char", ngram_range=(3, 3), dtype=np.float64)
    C = sparse.csr_matrix(cv.fit_transform(d.text.values))
    return C


def evaluer(d: pd.DataFrame, C, mode: str) -> pd.DataFrame:
    """Référence = une moitié des chansons de chaque artiste, requêtes tirées dans l'autre moitié,
    sans recouvrement. Vocabulaire (2 000 trigrammes les plus fréquents) et standardisation appris
    sur les seules références de la partition."""
    from scipy import sparse
    rng = np.random.default_rng(20261204 if mode == "chronologique" else 20261205)
    artistes = sorted(d.artist.unique())
    pos = {a: np.where(d.artist.values == a)[0] for a in artistes}
    annees = d.year.values; titres = d.title.values
    lignes = []
    partition = None
    for t in range(TIRAGES):
        if partition is None or mode == "meme_periode":
            ref_idx, req_idx = {}, {}
            for a in artistes:
                ix = pos[a]
                if mode == "chronologique":
                    ix = ix[np.lexsort((titres[ix], annees[ix]))]
                else:
                    ix = ix[rng.permutation(len(ix))]
                h = len(ix) // 2
                ref_idx[a], req_idx[a] = ix[:h], ix[h:]
            lig = np.concatenate([ref_idx[a] for a in artistes])
            col = np.concatenate([[k] * len(ref_idx[a]) for k, a in enumerate(artistes)])
            S = sparse.csr_matrix((np.ones(len(lig)), (col, lig)), shape=(len(artistes), C.shape[0]))
            R_full = S @ C                                           # références par artiste
            garde = np.argsort(-np.asarray(R_full.sum(0)).ravel())[:P.N_CHAR]
            R = R_full[:, garde].toarray()
            R = R / R.sum(1, keepdims=True)
            mu, sd = R.mean(0), R.std(0) + 1e-12
            Rz = (R - mu) / sd
            Rz /= np.linalg.norm(Rz, axis=1, keepdims=True)
            Cg = C[:, garde].tocsr()
            partition = True
        for i, a in enumerate(artistes):
            q = req_idx[a]
            for k in K:
                if len(q) < k:
                    continue
                ech = rng.choice(q, k, replace=False)
                x = np.asarray(Cg[ech].sum(0)).ravel()               # k chansons réunies en un texte
                x = (x / x.sum() - mu) / sd
                x /= np.linalg.norm(x)
                sim = Rz @ x
                lignes.append({"mode": mode, "tirage": t, "k_chansons": k, "artist": a,
                               "tokens": int(d.n_tokens.values[ech].sum()), "rang": 1 + int((sim > sim[i]).sum())})
    return pd.DataFrame(lignes)


def ic_artistes(r: pd.DataFrame, n_boot: int = 2000) -> pd.DataFrame:
    """Taux par artiste (moyenne des tirages), puis IC à 95 % par bootstrap des artistes."""
    rng = np.random.default_rng(1)
    out = []
    for (mode, k), g in r.groupby(["mode", "k_chansons"]):
        par = g.groupby("artist").agg(top1=("rang", lambda x: (x == 1).mean()), top5=("rang", lambda x: (x <= 5).mean()))
        bs = np.array([par.sample(len(par), replace=True, random_state=int(rng.integers(1e9))).mean().values
                       for _ in range(n_boot)])
        out.append({"mode": mode, "k_chansons": k, "n_artistes": len(par), "n_requetes": len(g),
                    "tokens_medians": g.tokens.median(), "top1": par.top1.mean(),
                    "top1_ic95_bas": np.quantile(bs[:, 0], .025), "top1_ic95_haut": np.quantile(bs[:, 0], .975),
                    "top5": par.top5.mean(), "rang_median": g.rang.median()})
    return pd.DataFrame(out)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--corpus", choices=["fr", "fr2", "en"], default="fr")
    corpus = ap.parse_args().corpus
    P.LANGUE = "en" if corpus == "en" else "fr"
    if corpus == "en":
        P.CAS = pd.read_csv(ICI / "cas_en.csv", comment="#")
        d = P.preparer_en(P.charger_en())
    else:
        P.CAS = pd.read_csv(ICI / "cas.csv", comment="#")
        d = P.preparer(P.charger_fr(corpus))
    d = d[~d.cas]
    d = d[d.groupby("artist").artist.transform("size") >= MIN_CHANSONS]
    d = d.reset_index(drop=True)
    C = comptes_chansons(d)
    r = pd.concat([evaluer(d, C, m) for m in ["chronologique", "meme_periode"]])
    r.to_csv(ICI / "resultats" / corpus / "08_attribution_requetes.csv.gz", index=False)
    s = ic_artistes(r)
    s["n_candidats"] = d.artist.nunique()
    out = ICI / "resultats" / corpus / "08_attribution_par_chanson.csv"
    s.to_csv(out, index=False)
    print(corpus, d.artist.nunique(), "artistes candidats")
    print(s.round(3).to_string(index=False))


if __name__ == "__main__":
    main()
