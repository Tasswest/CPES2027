"""Liste les quasi-doublons retirés (rééditions, versions LP ou clean, remasters d'une même chanson).

    python3 Heteronymes/quasi_doublons.py

Même règle que pilote.retirer_quasi_doublons : au sein d'un artiste, deux textes dont les suites de cinq mots
se recouvrent à 50 % ou plus (Jaccard) sont une même chanson ; on garde la plus ancienne. Écrit
resultats/quasi_doublons_{fr,en}.csv (artiste, titre et année retirés) et resultats/quasi_doublons.json
(nombres de chansons avant et après).
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import pandas as pd

os.environ["HETERONYMES_QUASI_DOUBLONS"] = "0"          # charger le corpus complet, puis filtrer ici
ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI)); sys.path.insert(0, str(ICI.parent))
import pilote as P  # noqa: E402


def main():
    resume = {}
    for corpus in ["fr", "en"]:
        if corpus == "en":
            P.CAS = pd.read_csv(ICI / "cas_en.csv", comment="#"); P.LANGUE = "en"
            d = P.preparer_en(P.charger_en())
        else:
            P.CAS = pd.read_csv(ICI / "cas.csv", comment="#"); P.LANGUE = "fr"
            d = P.preparer(P.charger_fr("fr"))
        garde = P.retirer_quasi_doublons(d)
        retire = d.loc[d.index.difference(garde.index), ["artist", "title", "year", "phase"]]
        retire.sort_values(["artist", "year"]).to_csv(ICI / "resultats" / f"quasi_doublons_{corpus}.csv", index=False)
        resume[corpus] = {"chansons": len(d), "retirees": len(retire),
                          "retirees_chez_les_cas": int(retire.artist.isin(P.CAS.artiste).sum())}
        print(corpus, resume[corpus], flush=True)
    (ICI / "resultats" / "quasi_doublons.json").write_text(json.dumps(resume, indent=1))


if __name__ == "__main__":
    main()
