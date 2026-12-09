"""Quels mots font l'écart entre Deltron 3030 et Del the Funky Homosapien ?

    python3 Heteronymes/deltron_mots.py

Lit les comptes par bloc publiés (caracteristiques/blocs_en_T1500.parquet, quasi-doublons retirés) :
pas besoin des paroles.

L'effet de l'équation (2) avec un Delta de Burrows est une somme sur les mots : la distance entre deux blocs
est la moyenne, sur les mots, de |z_i - z_j|. On peut donc écrire l'effet comme la somme de contributions
par mot :

    c_w = [ moyenne_{i∈A, j∈B} |z_iw - z_jw|  -  moyenne des paires internes |z_iw - z_jw| ] / (n_mots · s)

(la correction de dérive, b·g, est commune à tous les mots ; elle est ignorée ici, d'où une somme
légèrement différente de l'effet publié). A : les blocs de Del les plus proches de 2000 et de 2013
(six de chaque) ; B : les neuf blocs de Deltron 3030. On le fait pour la mesure principale (mots outils
sans pronoms) et pour les 300 mots les plus fréquents (qui contiennent le vocabulaire thématique).

Sorties : resultats/en/13_deltron_mots_{outils,frequents}.csv (contribution, part de l'effet, sens :
fréquence relative plus haute chez Deltron ou chez Del) et 13_deltron_categories.csv.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
import pilote as P  # noqa: E402

K = 6
# catégories grammaticales des mots outils anglais (liste fermée de pilote.py, pronoms exclus)
CATEGORIES = {
    "articles et déterminants": "a an the this that these those all any some each every both either neither",
    "prépositions": "of to in on at by for with without from into onto upon about over under after before "
                    "between through against during up down out off",
    "conjonctions et subordonnants": "and or but nor so yet if then than because as while though although until "
                                     "unless",
    "interrogatifs et relatifs": "who whom whose which what where when why how",
    "négation et restriction": "not no never nothing none just only also still even very too",
    "auxiliaires et modaux": "am is are was were be been being have has had do does did will would shall should "
                             "can could may might must",
    "formes orales et contractées": "gonna wanna gotta ain't don't can't won't",
    "adverbes de lieu": "there here",
}
CAT = {w: c for c, ws in CATEGORIES.items() for w in ws.split()}


def contributions(F, A, B, s):
    Z = (F - F.mean(0)) / (F.std(0) + 1e-12)
    n = Z.shape[1]
    entre = np.abs(Z[A][:, None, :] - Z[B][None, :, :]).mean((0, 1))
    intra = []
    for G in (A, B):
        i, j = np.triu_indices(len(G), 1)
        intra.append(np.abs(Z[G[i]] - Z[G[j]]))
    intra = np.concatenate(intra).mean(0)
    c = (entre - intra) / (n * s)
    sens = Z[B].mean(0) - Z[A].mean(0)
    return c, sens


def main():
    suffixe = ""
    b = pd.read_parquet(ICI / "caracteristiques" / "blocs_en_T1500.parquet")
    para = pd.read_csv(ICI / "resultats" / "parametres_effet.csv").query("corpus == 'en'").set_index("mesure")
    y = b.annee.values
    del_ = b.index[(b.artist == "Del") & (b.phase == "Del the Funky Homosapien")].values
    B = b.index[(b.artist == "Del") & (b.phase == "Deltron 3030")].values
    proches = lambda c: sorted(del_, key=lambda i: abs(y[i] - c))[:K]
    A = np.array(sorted(set(proches(2000)) | set(proches(2013))))
    out = ICI / "resultats" / "en"
    lignes = []
    # mesure principale : mots outils sans pronoms
    mo = [c for c in b.columns if c.startswith("mo:")]
    voc = np.array([c[3:] for c in mo])
    garde = np.array([w not in P.PRONOMS["en"] for w in voc])
    X = b[mo].to_numpy(float)[:, garde]; voc = voc[garde]
    nz = X.sum(0) > 0; X, voc = X[:, nz], voc[nz]
    F = X / b.n_mots.to_numpy(float)[:, None]
    c, sens = contributions(F, A, B, para.loc["burrows_outils_sans_pronoms", "echelle_s"])
    t = pd.DataFrame({"mot": voc, "categorie": [CAT.get(w, "autre") for w in voc], "contribution": c,
                      "part_effet": c / c.sum(), "plus_frequent_chez": np.where(sens > 0, "Deltron", "Del"),
                      "ecart_z": sens}).sort_values("contribution", ascending=False)
    t.to_csv(out / f"13_deltron_mots_outils{suffixe}.csv", index=False)
    cat = t.groupby("categorie").agg(mots=("mot", "size"), part_effet=("part_effet", "sum")).sort_values("part_effet", ascending=False)
    cat.to_csv(out / f"13_deltron_categories{suffixe}.csv")
    print("effet reconstitué (mots outils sans pronoms) :", round(c.sum(), 3))
    print(t.head(20).round(3).to_string(index=False))
    print(cat.round(3))
    print("part des 10 premiers mots :", round(t.part_effet.head(10).sum(), 3))
    # 300 mots les plus fréquents
    mf = [c for c in b.columns if c.startswith("mf:")]
    X = b[mf].to_numpy(float)
    F = X / X.sum(1, keepdims=True)
    c, sens = contributions(F, A, B, para.loc["burrows_delta_mots", "echelle_s"])
    t2 = pd.DataFrame({"mot": [x[3:] for x in mf], "contribution": c, "part_effet": c / c.sum(),
                       "plus_frequent_chez": np.where(sens > 0, "Deltron", "Del"), "ecart_z": sens})
    t2["mot_outil"] = t2.mot.isin(P.MOTS_OUTILS["en"])
    t2 = t2.sort_values("contribution", ascending=False)
    t2.to_csv(out / f"13_deltron_mots_frequents{suffixe}.csv", index=False)
    print("\neffet reconstitué (300 mots fréquents) :", round(c.sum(), 3))
    print(t2.head(25).round(3).to_string(index=False))
    print("part portée par les mots outils :", round(t2[t2.mot_outil].part_effet.sum(), 3))


if __name__ == "__main__":
    main()
