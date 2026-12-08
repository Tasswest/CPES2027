"""Gary et Ajar mesurés avec le protocole de l'étude sur le rap.

    python3 Heteronymes/ajar/analyse_ajar.py [--tmin 2000] [--k 10]

Textes : preparer_ajar.py (dossier textes/, non versionné). Romain Gary signe Clair de femme (1977)
et Les Cerfs-volants (1980) ; sous le nom d'Émile Ajar, La Vie devant soi (1975) et L'Angoisse du roi
Salomon (1979). Témoins de la même décennie : Modiano, Tournier (deux romans), Sagan.

Chaque roman est découpé en passages consécutifs de 500 mots, regroupés en blocs d'au moins T mots
dans l'ordre du livre (pilote.blocs). Les quatre romans de Gary/Ajar ont la même période (1975-1980) :
pas de correction de dérive (b = 0).

1. Échelle s (0 = même auteur, 1 = deux auteurs différents), estimée sur les témoins seuls.
2. Effet (équation 2 de l'article) pour chaque paire de romans, classée : même nom (Gary/Gary,
   Ajar/Ajar), Gary/Ajar, même auteur témoin (Tournier/Tournier), auteurs différents.
3. Référence « même livre » : deux moitiés d'un roman tirées au hasard.
4. Attribution, un livre écarté à la fois : chaque bloc d'un roman est rapproché de l'auteur dont les
   autres livres sont en moyenne les plus proches (candidats : Gary, Ajar, Modiano, Tournier, Sagan).
"""
from __future__ import annotations

import argparse
import json
import sys
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI.parent))
import pilote as P  # noqa: E402
import noyau as N  # noqa: E402

GRAINE = 20261208
PASSAGE = 500
PRINCIPALE = "burrows_outils_sans_pronoms"
OUT = ICI.parent / "resultats" / "ajar"
COURT = {"Clair de femme": "Clair", "Les Cerfs-volants": "Cerfs", "La Vie devant soi": "Vie",
         "L'Angoisse du roi Salomon": "Salomon", "Rue des Boutiques Obscures": "Boutiques",
         "Le Roi des Aulnes": "Aulnes", "Gaspard, Melchior et Balthazar": "Gaspard", "Des bleus à l'âme": "Bleus"}


def normaliser(t: str) -> str:
    t = t.lower().replace("’", "'").replace("'", " ")      # élisions détachées : l' -> l, qu' -> qu
    return " ".join(t.split())


def charger():
    livres = json.loads((ICI / "preparation.json").read_text())
    lignes = []
    for l in livres:
        mots = normaliser((ICI / "textes" / f"{l['fichier']}.txt").read_text()).split()
        for k in range(0, len(mots) - PASSAGE // 2, PASSAGE):
            m = mots[k:k + PASSAGE]
            lignes.append({"artist": l["voix"], "auteur": l["auteur"], "phase": l["titre"],
                           "cas": l["auteur"] == "Romain Gary", "year": l["annee"],
                           "title": f"{l['titre']}|{k // PASSAGE:05d}", "text": " ".join(m), "n_tokens": len(m)})
    return pd.DataFrame(lignes), livres


def etales(idx, k):
    idx = np.array(sorted(idx))
    return idx if len(idx) <= k else idx[np.round(np.linspace(0, len(idx) - 1, k)).astype(int)]


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--tmin", type=int, default=2000)
    ap.add_argument("--k", type=int, default=10)
    args = ap.parse_args()
    K = args.k
    P.LANGUE = "fr"; P.T_MIN = args.tmin
    OUT.mkdir(parents=True, exist_ok=True)
    suffixe = f"T{P.T_MIN}_K{K}"
    rng = np.random.default_rng(GRAINE)
    d, livres = charger()
    b = P.blocs(d)
    auteur = d.drop_duplicates("artist").set_index("artist").auteur
    b["auteur"] = b.artist.map(auteur)
    titre_voix = {l["titre"]: l["voix"] for l in livres}
    y = np.zeros(len(b))
    reps = P.representations(b)
    vol = b.groupby(["artist", "phase"]).agg(blocs=("n_tokens", "size"), mots=("n_tokens", "sum"))
    vol.to_csv(OUT / f"01_volumes_{suffixe}.csv")
    print(vol.to_string(), flush=True)

    # 1. échelle sur les témoins : médiane inter-auteurs - moyenne (médiane sur auteurs) intra-auteur
    t_idx = b.index[~b.cas].values
    art = b.auteur.values
    s = {}
    for m, rep in reps.items():
        D = P.distance(rep, t_idx, t_idx)
        i, j = np.triu_indices(len(t_idx), 1)
        diff = art[t_idx[i]] != art[t_idx[j]]
        intra = pd.Series(D[i[~diff], j[~diff]]).groupby(art[t_idx[i[~diff]]]).mean().median()
        s[m] = float(np.median(D[i[diff], j[diff]]) - intra)
    print("échelle s :", {k: round(v, 4) for k, v in s.items()}, flush=True)

    def eff(m, A, B):
        return N.effet_ab(reps[m], y, np.asarray(A), np.asarray(B), 0.0, N.lin, s[m])

    livre = {t: g.index.values for t, g in b.groupby("phase")}

    def categorie(t1, t2):
        v1, v2 = titre_voix[t1], titre_voix[t2]
        if {v1, v2} == {"Gary", "Ajar"}:
            return "Gary / Ajar"
        if v1 == v2 and v1 in ("Gary", "Ajar"):
            return f"{v1} / {v2} (même nom)"
        if auteur[v1] == auteur[v2]:
            return "même auteur (témoin)"
        if "Romain Gary" in (auteur[v1], auteur[v2]):
            return "Gary ou Ajar / témoin"
        return "témoins différents"

    # 2. effet pour chaque paire de romans
    paires = []
    for t1, t2 in combinations(sorted(livre, key=lambda t: list(COURT).index(t)), 2):
        A, B = etales(livre[t1], K), etales(livre[t2], K)
        paires.append({"livre_a": COURT[t1], "livre_b": COURT[t2], "categorie": categorie(t1, t2),
                       "n_blocs_a": len(A), "n_blocs_b": len(B), **{m: eff(m, A, B) for m in reps}})
    paires = pd.DataFrame(paires)
    paires.to_csv(OUT / f"02_effets_paires_{suffixe}.csv", index=False)

    # 3. référence « même livre » : moitiés tirées au hasard (blocs non contigus)
    meme = []
    for t, ix in livre.items():
        k = min(K, len(ix) // 2)
        for _ in range(40):
            p_ = rng.permutation(ix)
            meme.append({"livre": COURT[t], **{m: eff(m, p_[:k], p_[k:2 * k]) for m in reps}})
    meme = pd.DataFrame(meme)
    meme.to_csv(OUT / f"03_meme_livre_{suffixe}.csv", index=False)

    print(f"\nEffet par paire de romans ({PRINCIPALE}) :")
    print(paires.sort_values(PRINCIPALE)[["livre_a", "livre_b", "categorie", PRINCIPALE, "cosine_delta_car3",
                                          "burrows_delta_mots"]].round(2).to_string(index=False))
    resume = paires.groupby("categorie")[list(reps)].agg(["median", "min", "max", "size"])
    print("\nmême livre (médiane, 95e centile) :",
          {m: (round(meme[m].median(), 2), round(meme[m].quantile(.95), 2)) for m in reps})
    resume.to_csv(OUT / f"04_resume_categories_{suffixe}.csv")

    # 4. attribution, un livre écarté
    # variante « sans sa voix » : tous les livres de la même voix sont écartés (pour un roman d'Ajar, la
    # question de 1975 : parmi Gary et les témoins, qui est le plus proche ?)
    att = []
    for (t, ix), variante in [(x, v) for x in livre.items() for v in ("livre écarté", "voix écartée")]:
        cand = {}
        for t2, ix2 in livre.items():
            if t2 != t and not (variante == "voix écartée" and titre_voix[t2] == titre_voix[t]):
                cand.setdefault(titre_voix[t2], []).extend(ix2)
        for i in ix:
            for m in reps:
                sc = pd.Series({c: float(P.distance(reps[m], [i], cx).mean()) for c, cx in cand.items()}).sort_values()
                att.append({"variante": variante, "livre": COURT[t], "voix": titre_voix[t], "bloc": int(i), "mesure": m,
                            "plus_proche": sc.index[0],
                            "rang_gary": int(list(sc.index).index("Gary")) + 1 if "Gary" in sc.index else np.nan,
                            "rang_ajar": int(list(sc.index).index("Ajar")) + 1 if "Ajar" in sc.index else np.nan,
                            "n_candidats": len(sc)})
    at = pd.DataFrame(att); at.to_csv(OUT / f"05_attribution_{suffixe}.csv", index=False)
    for v in ("livre écarté", "voix écartée"):
        for m in [PRINCIPALE, "cosine_delta_car3"]:
            a = at[(at.mesure == m) & (at.variante == v)]
            print(f"\nAttribution, {v} ({m}) : part des blocs de chaque livre attribués à chaque candidat")
            print(pd.crosstab(a.livre, a.plus_proche, normalize="index").round(2).to_string())


if __name__ == "__main__":
    main()
