"""Paramètres de l'effet (pente de dérive b, échelle s et ses deux termes), par corpus et par mesure.

    python3 Heteronymes/parametres_echelle.py

Écrit resultats/parametres_effet.csv (tableau A3 de l'article). Mêmes calculs que noyau.parametres.
"""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
import pilote as P  # noqa: E402
import noyau as N  # noqa: E402


def main():
    lignes = []
    for corpus in ["fr", "en"]:
        P.LANGUE = "en" if corpus == "en" else "fr"
        if corpus == "en":
            P.CAS = pd.read_csv(ICI / "cas_en.csv", comment="#"); d = P.preparer_en(P.charger_en())
        else:
            P.CAS = pd.read_csv(ICI / "cas.csv", comment="#"); d = P.preparer(P.charger_fr(corpus))
        b = P.blocs(d)
        reps = P.representations(b)
        for m in reps:
            p = N.intra_artiste(reps, b, m, ~b.cas)
            bl = N.pente_fe(p, N.lin)
            meme = float((p.d - bl * p.ecart).groupby(p.artist).mean().median())
            inter = N.distance_inter(reps, b, m)
            lignes.append({"corpus": corpus, "mesure": m, "n_temoins": int(b[~b.cas].artist.nunique()),
                           "n_paires_intra": len(p), "pente_b_par_an": bl, "distance_inter_mediane": inter,
                           "distance_intra_mediane": meme, "echelle_s": inter - meme,
                           "rapport_inter_intra": inter / meme})
            print(lignes[-1], flush=True)
    pd.DataFrame(lignes).to_csv(ICI / "resultats" / "parametres_effet.csv", index=False)


if __name__ == "__main__":
    main()
