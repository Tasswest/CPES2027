"""Exporte les caractéristiques dérivées par bloc, qui permettent de refaire les analyses sans les paroles.

    python3 Heteronymes/exporter_caracteristiques.py

À lancer là où les corpus complets sont disponibles (voir README.md). Écrit dans
Heteronymes/caracteristiques/ un fichier par corpus et par taille de bloc :

    blocs_{fr,fr2,en}_T{750,1500,3000}.parquet, blocs_ziak_T1500.parquet

Chaque ligne est un bloc de chansons entières, dans l'ordre exact de pilote.blocs() :
- métadonnées : artist, phase, cas, annee (moyenne pondérée par les mots), n_chansons,
  n_tokens, ordre, n_mots (mots séparés par des espaces, dénominateur des mots outils),
  et registre (fichiers T1500 de fr et en : part de lignes répétées et mots par ligne) ;
- c3:xxx : compte des 2 000 suites de trois caractères retenues (Cosine Delta) ;
- mf:xxx : compte des 300 mots les plus fréquents (Delta de Burrows) ;
- mo:xxx : compte de chaque mot de la liste fermée de mots outils.

Ce sont des fréquences agrégées sur environ 1 500 mots : on ne peut pas reconstituer
les paroles à partir d'elles. Les textes eux-mêmes ne sont pas redistribués.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI)); sys.path.insert(0, str(ICI.parent))
import pilote as P  # noqa: E402

META = ["artist", "phase", "cas", "annee", "n_chansons", "n_tokens", "ordre"]


def table(b: pd.DataFrame) -> pd.DataFrame:
    c = P.comptes(b)
    parties = [b[[x for x in META + ["registre"] if x in b.columns]].reset_index(drop=True),
               pd.DataFrame({"n_mots": c["n_mots"].astype(np.int32)})]
    for p in ("c3", "mf", "mo"):
        noms, X = c[p]
        parties.append(pd.DataFrame(X.astype(np.int32), columns=[f"{p}:{n}" for n in noms]))
    return pd.concat(parties, axis=1)


def ecrire(nom: str, b: pd.DataFrame, journal: dict):
    t = table(b)
    f = P.fichier_comptes(nom)
    t.to_parquet(f, index=False, compression="zstd")
    journal[f.name] = {"blocs": len(t), "artistes": int(t.artist.nunique()),
                       "sha256": hashlib.sha256(f.read_bytes()).hexdigest(), "octets": f.stat().st_size}
    print(f.name, journal[f.name], flush=True)


def main():
    assert not P.MODE_COMPTES, "à lancer à partir des paroles, pas des caractéristiques"
    import revue3
    import ziak_web7
    P.CARACT.mkdir(exist_ok=True)
    journal = {}
    for corpus in ["fr", "fr2", "en"]:
        for t in [750, 1500, 3000]:
            if corpus == "en" and t != 1500:
                continue            # trop lourds pour le dépôt : reconstruits depuis le jeu public (niveau 3)
            P.T_MIN = t
            if t == 1500 and corpus in ("fr", "en"):
                b = revue3.blocs_avec_registre(revue3.charger(corpus))     # avec le registre de chaque bloc
            else:
                P.LANGUE = "en" if corpus == "en" else "fr"
                if corpus == "en":
                    P.CAS = pd.read_csv(ICI / "cas_en.csv", comment="#"); d = P.preparer_en(P.charger_en())
                else:
                    P.CAS = pd.read_csv(ICI / "cas.csv", comment="#"); d = P.preparer(P.charger_fr(corpus))
                b = P.blocs(d)
            ecrire(corpus, b, journal)
    P.T_MIN = 1500
    d, n_retires = ziak_web7.charger()
    ecrire("ziak", P.blocs(d), journal)
    meta = {"ziak_titres_web7_retires": n_retires, "quasi_doublons_retires": P.QUASI_DOUBLONS, "fichiers": journal,
            "parametres": {"N_CHAR": P.N_CHAR, "N_MOTS": P.N_MOTS, "ECART_EPOQUE": P.ECART_EPOQUE}}
    (P.CARACT / "metadonnees.json").write_text(json.dumps(meta, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
