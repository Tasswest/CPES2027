"""Peut-on attribuer correctement une chanson à son artiste ?

    python3 Heteronymes/attribution_chanson.py --corpus fr
    python3 Heteronymes/attribution_chanson.py --corpus en

Pour chaque artiste témoin (sans changement de nom, au moins 16 chansons) :
- profil de référence = sa première moitié de carrière (chansons les plus anciennes) ;
- requête = k chansons tirées au hasard dans sa seconde moitié, réunies en un texte ;
- on classe tous les profils de référence par Cosine Delta (trigrammes de caractères)
  et on note le rang du bon artiste.
Variante « même période » : référence et requête tirées au hasard dans toute la
carrière, pour isoler l'effet du temps. k = 1, 2, 4, 8 chansons ; 5 tirages.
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
TIRAGES = 5
MIN_CHANSONS = 16


def evaluer(d: pd.DataFrame, mode: str, graine: int) -> pd.DataFrame:
    rng = np.random.default_rng(graine)
    refs, requetes = {}, {}
    for a, g in d.groupby("artist"):
        g = g.sort_values(["year", "title"]) if mode == "chronologique" else g.sample(frac=1, random_state=graine)
        h = len(g) // 2
        refs[a] = " ".join(g.text.iloc[:h])
        requetes[a] = g.iloc[h:]
    artistes = sorted(refs)
    cv = CountVectorizer(analyzer="char", ngram_range=(3, 3), max_features=P.N_CHAR, dtype=np.float64)
    R = cv.fit_transform([refs[a] for a in artistes]).toarray()
    R = R / R.sum(1, keepdims=True)
    mu, sd = R.mean(0), R.std(0) + 1e-12
    Rz = (R - mu) / sd
    Rz /= np.linalg.norm(Rz, axis=1, keepdims=True)
    lignes = []
    for i, a in enumerate(artistes):
        q = requetes[a]
        for k in K:
            if len(q) < k:
                continue
            ech = q.sample(k, random_state=int(rng.integers(1e9)))
            x = cv.transform([" ".join(ech.text)]).toarray()[0]
            x = (x / x.sum() - mu) / sd
            x /= np.linalg.norm(x)
            sim = Rz @ x
            rang = 1 + int((sim > sim[i]).sum())
            lignes.append({"mode": mode, "k_chansons": k, "artist": a, "tokens": int(ech.n_tokens.sum()), "rang": rang})
    return pd.DataFrame(lignes)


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
    r = pd.concat([evaluer(d, m, s) for m in ["chronologique", "meme_periode"] for s in range(TIRAGES)])
    s = (r.groupby(["mode", "k_chansons"])
         .agg(n=("rang", "size"), tokens_medians=("tokens", "median"), top1=("rang", lambda x: (x == 1).mean()),
              top5=("rang", lambda x: (x <= 5).mean()), rang_median=("rang", "median"))
         .reset_index())
    s["n_candidats"] = d.artist.nunique()
    out = ICI / "resultats" / corpus / "08_attribution_par_chanson.csv"
    s.to_csv(out, index=False)
    print(corpus, d.artist.nunique(), "artistes candidats")
    print(s.round(3).to_string(index=False))


if __name__ == "__main__":
    main()
