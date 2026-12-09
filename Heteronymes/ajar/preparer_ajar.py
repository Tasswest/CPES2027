"""Prépare les romans de l'étude Gary / Ajar à partir d'exemplaires numériques (PDF) obtenus par l'utilisateur.

    python3 Heteronymes/ajar/preparer_ajar.py --pdf DOSSIER_DES_PDF

Les romans sont protégés : ni les PDF ni le texte extrait ne sont versionnés. Le texte nettoyé est
écrit dans Heteronymes/ajar/textes/ (ignoré par Git) ; seul le journal (preparation.json : titre,
nombre de mots, empreinte SHA-256 du texte retenu) est publié, avec les résultats.

Pour chaque livre : extraction (pypdf), puis on ne garde que le texte du roman, entre une ligne de
début et une ligne de fin repérées à la main (pas de quatrième de couverture, de biographie, de
bibliographie, de notes ni, pour L'Angoisse du roi Salomon, de l'entretien ajouté à l'édition).
Deux fichiers ont des mots coupés par l'extraction (« fem m e ») : on les recolle quand le mot
recollé figure dans le vocabulaire des livres bien extraits et que ses morceaux n'y figurent pas.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from collections import Counter
from pathlib import Path

ICI = Path(__file__).resolve().parent
TEXTES = ICI / "textes"

# fichier (motif), auteur réel, voix, titre, année, début, fin (expressions régulières sur une ligne)
LIVRES = [
    ("Clair_de_femme", "Romain Gary", "Gary", "Clair de femme", 1977, r"^I$", r"^D ?U M ?Ê ?M ?E|^Cette édition électronique"),
    ("Les_Cerfs-volants", "Romain Gary", "Gary", "Les Cerfs-volants", 1980, r"^I$", r"^DU MÊME AUTEUR"),
    ("La_vie_devant_soi", "Romain Gary", "Ajar", "La Vie devant soi", 1975, r"^La première chose que je peux", None),
    ("LAngoisse_du_roi_Salomon", "Romain Gary", "Ajar", "L'Angoisse du roi Salomon", 1979, r"^I$", r"^LA M ?AISON D ?'AJAR"),
    ("Rue_des_Boutiques_Obscures", "Patrick Modiano", "Patrick Modiano", "Rue des Boutiques Obscures", 1978, r"^I$", r"^Patrick Modiano est né"),
    ("Le_Roi_des_Aulnes", "Michel Tournier", "Michel Tournier", "Le Roi des Aulnes", 1970, r"^I\.$", r"^FIN$"),
    ("Gaspard_Melchior_et_Balthazar", "Michel Tournier", "Michel Tournier", "Gaspard, Melchior et Balthazar", 1980, r"^Gaspard, roi de Méroé", r"^\[1\] "),
    ("Des_bleus_a_lame", "Françoise Sagan", "Françoise Sagan", "Des bleus à l'âme", 1972, r"^J.aurais aimé écrire", r"^Remerciements"),
]
COUPES = {"Clair_de_femme", "LAngoisse_du_roi_Salomon"}


def extraire(pdf: Path) -> list[str]:
    import pypdf
    r = pypdf.PdfReader(str(pdf))
    return "\n".join((p.extract_text() or "") for p in r.pages).splitlines()


def borner(lignes: list[str], debut: str, fin: str | None) -> list[str]:
    l = [x.strip() for x in lignes]
    i = next(k for k, x in enumerate(l) if re.search(debut, x))
    j = next((k for k in range(i + 1, len(l)) if fin and re.search(fin, l[k])), len(l))
    return l[i:j]


def nettoyer(lignes: list[str]) -> str:
    out = []
    for x in lignes:
        if re.search(r"OceanofPD ?F\.com", x) or not x:
            continue
        x = re.sub(r"\[\d+\]", "", x)                              # appels de note
        out.append(x)
    t = "\n".join(out)
    t = re.sub(r"-\n(?=[a-zà-ÿ])", "", t)                          # césures de fin de ligne
    return t


MOTS = re.compile(r"[A-Za-zÀ-ÿœŒ]+")


def recoller(t: str, vocab: Counter) -> tuple[str, int]:
    """Recolle 2 à 4 fragments consécutifs quand le mot obtenu est connu et qu'un fragment ne l'est pas."""
    connu = lambda w: vocab[w.lower()] >= 2
    n, lignes = 0, []
    for ligne in t.split("\n"):
        # majuscule isolée devant la suite du mot (« M oi », « G ary ») ; « M. » et « A » restent seuls
        ligne, n0 = re.subn(r"(?<![\w.])([B-HJ-XZ]) (?=[a-zà-ÿ])", r"\1", ligne)
        n += n0
        w, k, out = ligne.split(), 0, []
        while k < len(w):
            for L in (4, 3, 2):
                m = w[k:k + L]
                if len(m) == L and all(MOTS.fullmatch(x) for x in m):
                    joint = "".join(m)
                    if connu(joint) and not all(connu(x) and len(x) > 1 for x in m):
                        out.append(joint); k += L; n += 1
                        break
            else:
                out.append(w[k]); k += 1
        lignes.append(" ".join(out))
    return "\n".join(lignes), n


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--pdf", required=True, type=Path)
    args = ap.parse_args()
    TEXTES.mkdir(exist_ok=True)
    pdfs = list(args.pdf.glob("*.pdf"))
    bruts = {}
    for motif, *_ , debut, fin in LIVRES:
        f = next(p for p in pdfs if motif in p.name)
        bruts[motif] = nettoyer(borner(extraire(f), debut, fin))
    vocab = Counter(w.lower() for m, t in bruts.items() if m not in COUPES for w in MOTS.findall(t))
    journal = []
    for motif, auteur, voix, titre, annee, *_ in LIVRES:
        t, n = recoller(bruts[motif], vocab) if motif in COUPES else (bruts[motif], 0)
        (TEXTES / f"{motif}.txt").write_text(t)
        journal.append({"fichier": motif, "auteur": auteur, "voix": voix, "titre": titre, "annee": annee,
                        "mots": len(t.split()), "recollements": n,
                        "sha256_texte": hashlib.sha256(t.encode()).hexdigest()})
        print(f"{titre:32s} {voix:16s} {len(t.split()):7d} mots  {n:5d} recollements", flush=True)
    (ICI / "preparation.json").write_text(json.dumps(journal, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
