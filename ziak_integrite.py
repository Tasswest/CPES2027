"""Règles explicites et provenance des corpus de l'étude Ziak.

Aucune fréquence de collaboration ne transforme un invité en membre.
Les groupes sans entrée dans le registre ne bénéficient d'aucune exception.
"""
from __future__ import annotations

import hashlib
import json
import re
import unicodedata
from pathlib import Path

VERSION = "2026-11-18.1"
REFERENCE = "sans_feats_normalise"
VARIANTES_ACTUELLES = ("sans_feats", REFERENCE)


def norme(nom):
    return re.sub(r"[^a-z0-9]", "", unicodedata.normalize("NFKD", nom)
                  .encode("ascii", "ignore").decode().lower())


# Registre éditorial explicite des groupes utilisés comme contrôles dans le projet.
# Les variantes orthographiques sont des alias, pas des membres supplémentaires.
# Les entrées sont inspectables et modifiables ; aucune induction sur les fréquences.
GROUPES = {
    "113": ["Rim'K", "Rim K", "AP", "Mokobé"],
    "13 Block": ["Zed", "Stavo", "OldPee", "DeTess", "Zefor"],
    "IAM": ["Akhenaton", "Shurik'n", "Freeman"],
    "Suprême NTM": ["JoeyStarr", "Joey Starr", "Kool Shen"],
    "Lunatic": ["Booba", "Ali"],
    "Casseurs Flowters": ["Orelsan", "Gringe"],
    "Ideal J": ["Kery James", "Daddy Kery", "Rocco", "Teddy Corona"],
    "Assassin (FRA)": ["Rockin' Squat", "Solo"],
    "S-Crew": ["Nekfeu", "Framal", "Mekra", "2zer", "2zer Washington"],
    "1995": ["Nekfeu", "Alpha Wann", "Arenо Jaz", "Areno Jaz", "Fonky Flav", "Sneazzy", "DJ Lo'"],
    "Sniper": ["Tunisiano", "Aketo", "Blacko"],
    "Sexion d’Assaut": ["Gims", "Maître Gims", "Lefa", "Black M", "Doomams", "JR O Crom", "Maska", "Barack Adama", "L.I.O. Pétrodollars"],
    "PNL": ["Ademo", "N.O.S", "NOS"],
}


def alias_artiste(artiste):
    membres = next((v for k, v in GROUPES.items() if norme(k) == norme(artiste)), [])
    return {artiste, *membres}


def annotation_non_interprete(contenu):
    """Métadonnées et voix non attribuées, à séparer d'un featuring nommé."""
    droite = re.split(r"[:：]", contenu, maxsplit=1)[-1].strip()
    n = norme(droite)
    if n.startswith(("voixnonidentifiee", "voixinconnue")):
        return "interprete_inconnu"
    if not n or n.isdigit():
        return "indication"
    if n in {"tag", "tags", "producertag", "tagproducteur"} or n.startswith("tagde"):
        return "tag"
    if any(n.startswith(x) for x in ("voix", "sample", "extrait", "femme", "homme", "enfant", "public", "foule", "choeur", "chur")):
        return "voix_non_attribuee"
    return None


_DIGESTS = {}


def digest(path):
    p = Path(path)
    if not p.exists():
        return "absent"
    st = p.stat()
    key = (str(p.resolve()), st.st_size, st.st_mtime_ns)
    if key not in _DIGESTS:
        h = hashlib.sha256()
        with p.open("rb") as f:
            for block in iter(lambda: f.read(1024 * 1024), b""):
                h.update(block)
        _DIGESTS[key] = h.hexdigest()
    return _DIGESTS[key]


def signature(variante, scope="analyse"):
    """Identifie le code, les règles, les entrées et la variante, jamais les sorties."""
    notebook = Path("ziak_stylometrie.ipynb")
    cells = json.loads(notebook.read_text())["cells"]
    # Une retouche de rédaction ne change pas les calculs scientifiques.
    # Les documents ont leur propre provenance incluant les moteurs de rendu.
    indices_cache = {3, 8, 10, 12, 16, 59, 64, 113}
    code = "\n".join("".join(c["source"]) for i, c in enumerate(cells)
                     if c["cell_type"] == "code" and
                     (scope == "document" or (scope == "cache" and i in indices_cache)
                      or (scope == "analyse" and i <= 116)))
    paths = [Path("ziak_integrite.py"), Path("donnees/RapFr.csv"),
             Path("donnees/corpus.csv"), Path("donnees/genius/corpus_balises.jsonl")]
    corpus = {"sans_feats": "corpus_sans_feats.csv", "sans_feats_normalise": "corpus_sans_feats.csv",
              "sans_invites": "corpus_sans_invites.csv", "mixte": "corpus_mixte.csv",
              "mixte_normalise": "corpus_mixte.csv"}.get(variante)
    if corpus:
        paths.append(Path("donnees") / corpus)
    if scope in {"analyse", "document"}:
        paths += [Path("donnees/genius") / f"{n}_raw.json" for n in ("mikeysem", "web7", "ziak", "prochains_heritiers")]
        paths += sorted(Path("donnees/transcriptions_mikeysem").glob("*.txt"))
        paths += [Path("donnees/resultats/15_3_credits_auteurs_ziak.csv")]
    if scope == "document":
        for v in VARIANTES_ACTUELLES:
            paths += sorted((Path("donnees/resultats") / v).glob("*.csv"))
        paths += sorted((Path("donnees/figures") / REFERENCE).glob("*.png"))
    donnees = {str(p): digest(p) for p in paths}
    payload = {"version": VERSION, "variante": variante, "scope": scope,
               "code_sha256": hashlib.sha256(code.encode()).hexdigest(), "entrees": donnees}
    payload["signature"] = hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()
    return payload


def a_jour(path, provenance):
    p = Path(str(path) + ".provenance.json")
    try:
        saved = json.loads(p.read_text())
        return (Path(path).exists() and saved["signature"] == provenance["signature"]
                and bool(saved.get("sorties"))
                and all(Path(f).exists() and digest(f) == h for f, h in saved["sorties"].items()))
    except (OSError, ValueError, KeyError):
        return False


def enregistrer(path, provenance):
    path = Path(path)
    sorties = [path]
    if re.match(r"^\d\d_", path.name) and path.suffix == ".csv":
        sorties = sorted(path.parent.glob(path.name[:3] + "*.csv"))
    elif path.name == "meta.parquet":
        sorties = [path.parent / f for f in ("meta.parquet", "counts_mfw.npz", "counts_char.npz",
                                             "counts_word_ext.npz", "vocab.npz")]
    elif path.suffix == ".png":
        sorties = sorted(path.parent.glob("*.png"))
    elif path.name in {"counts_w2.npz", "counts_w3.npz"}:
        sorties += [path.with_name("vocab_" + path.stem.split("_")[-1] + ".npy")]
    elif path.name == "counts_char_sans_parentheses.npz":
        sorties += [path.with_name("n_tokens_sans_parentheses.npy")]
    manifeste = dict(provenance, sorties={str(p): digest(p) for p in sorties})
    Path(str(path) + ".provenance.json").write_text(json.dumps(manifeste, ensure_ascii=False, indent=2) + "\n")
