"""Extraction du sous-corpus rap anglophone depuis un jeu de données publié.

Source : theelderemo/genius-lyrics-cleaned (Hugging Face, licence MIT, 10 fichiers
parquet, 2,56 Go), dérivé du jeu Kaggle « Genius Song Lyrics with Language
Information » (carlosgdcj). Choisi le 2 décembre 2026.

Limite connue de cette version : la colonne des invités a été supprimée et les
balises de section ont perdu le nom des interprètes ([Chorus: X & Y] -> [Chorus]).
Les featurings ne peuvent donc pas être exclus comme dans le corpus français.

Chaque fichier est téléchargé dans un dossier temporaire, filtré, puis supprimé.
On conserve : toutes les chansons étiquetées « rap » et toutes celles des artistes
des cas (quelle que soit l'étiquette, car Snoop Lion, WZRD ou mgk ne sont pas du rap).

    python3 Heteronymes/collecte_anglophone.py
"""
from __future__ import annotations

import hashlib
import json
import re
import shutil
import tempfile
import unicodedata
import urllib.request
from pathlib import Path

import pandas as pd
import pyarrow.parquet as pq

ICI = Path(__file__).resolve().parent
SORTIE = ICI / "cache" / "anglophone"
DEPOT = "theelderemo/genius-lyrics-cleaned"
N_FICHIERS = 10
# empreintes SHA-256 des fichiers utilisés pour l'étude (novembre-décembre 2026)
REFERENCE = ({f["fichier"]: f["sha256"] for f in json.loads((ICI / "provenance_anglophone.json").read_text())["fichiers"]}
             if (ICI / "provenance_anglophone.json").exists() else {})


def norme(nom: str) -> str:
    return re.sub(r"[^a-z0-9]", "", unicodedata.normalize("NFKD", str(nom))
                  .encode("ascii", "ignore").decode().lower())


def noms_des_cas() -> set[str]:
    cas = pd.read_csv(ICI / "cas_anglophones.csv", comment="#")
    noms = set()
    for col in ["artiste", "persona_ou_nouveau_nom"]:
        for v in cas[col].dropna():
            noms.update(x.strip() for x in str(v).split("/"))
    noms |= {"DOOM", "MF DOOM", "Snoop Doggy Dogg", "Diddy", "P. Diddy", "Ye", "mgk"}
    return {norme(n) for n in noms if n}


def main():
    SORTIE.mkdir(parents=True, exist_ok=True)
    cibles = noms_des_cas()
    journal = []
    with tempfile.TemporaryDirectory() as tmp:
        for k in range(N_FICHIERS):
            nom = f"train-{k:05d}-of-{N_FICHIERS:05d}.parquet"
            dest_final = SORTIE / f"rap_{k:02d}.parquet"
            if dest_final.exists():
                print(f"{nom} : déjà extrait", flush=True)
                continue
            url = f"https://huggingface.co/datasets/{DEPOT}/resolve/main/data/{nom}"
            brut = Path(tmp) / nom
            with urllib.request.urlopen(url, timeout=120) as r, open(brut, "wb") as f:
                shutil.copyfileobj(r, f, length=1 << 20)
            sha = hashlib.sha256(brut.read_bytes()).hexdigest()
            attendu = REFERENCE.get(nom)
            if attendu and sha != attendu:
                print(f"! {nom} : empreinte différente de celle de l'étude ({ICI / 'provenance_anglophone.json'}) ; "
                      "le jeu de données a été modifié depuis, les résultats peuvent différer.", flush=True)
            t = pq.read_table(brut).to_pandas()
            garde = (t.tag == "rap") | t.artist.map(norme).isin(cibles)
            t[garde].to_parquet(dest_final, index=False)
            journal.append({"fichier": nom, "sha256": sha, "lignes": len(t), "gardees": int(garde.sum())})
            print(f"{nom} : {len(t)} lignes, {int(garde.sum())} gardées", flush=True)
            brut.unlink()
    j = SORTIE / "provenance.json"
    ancien = json.loads(j.read_text()) if j.exists() else []
    j.write_text(json.dumps({"depot": DEPOT, "fichiers": ancien.get("fichiers", []) + journal}
                            if isinstance(ancien, dict) else {"depot": DEPOT, "fichiers": journal}, indent=1))


if __name__ == "__main__":
    main()
