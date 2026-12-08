"""Collecte du corpus Pessoa et de poètes témoins sur Wikisource en portugais (textes du domaine public).

    python3 Heteronymes/pessoa/collecte_pessoa.py

Sources : catégories d'auteur de https://pt.wikisource.org (API MediaWiki, 50 pages par requête,
une requête toutes les 1,5 s). Pessoa est mort en 1935, les témoins avant lui ou peu après :
tous ces textes sont dans le domaine public.

Pessoa :
- hétéronymes : catégories Alberto Caeiro, Ricardo Reis, Álvaro de Campos ;
- orthonyme : catégorie Fernando Pessoa, moins les pages des hétéronymes et de Bernardo Soares.
Ne sont gardés que des poèmes en portugais : pas de prose (lignes longues, peu de vers), pas de
traductions (champ « tradutor »), pas de pages-sommaires, pas de poèmes en anglais.

Sortie : Heteronymes/pessoa/corpus_pessoa.parquet (auteur, voix, titre, texte, n_mots) et
collecte.json (pages gardées et écartées, avec la raison).
"""
from __future__ import annotations

import json
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

import pandas as pd

ICI = Path(__file__).resolve().parent
API = "https://pt.wikisource.org/w/api.php"
UA = {"User-Agent": "estudo-estilometria/0.1 (pesquisa academica)"}
PAUSE = 1.5

HETERONYMES = ["Alberto Caeiro", "Ricardo Reis", "Álvaro de Campos"]
EXCLUS_ORTHONYME = HETERONYMES + ["Bernardo Soares"]
# témoins : poètes de langue portugaise disponibles sur Wikisource avec assez de poèmes
TEMOINS_PT = ["Antero de Quental", "Guerra Junqueiro", "Florbela Espanca", "Camilo Pessanha",
              "Mário de Sá-Carneiro", "Cesário Verde", "Almeida Garrett"]
TEMOINS_BR = ["Olavo Bilac", "Cruz e Sousa", "Augusto dos Anjos", "Alphonsus de Guimaraens", "Raimundo Correia"]


def appel(params: dict) -> dict:
    params = {**params, "format": "json", "maxlag": "5"}
    for essai in range(6):
        time.sleep(PAUSE)
        try:
            req = urllib.request.Request(API + "?" + urllib.parse.urlencode(params), headers=UA)
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code not in (429, 503):
                raise
            time.sleep(20 * (essai + 1))
        except (urllib.error.URLError, TimeoutError, OSError):
            time.sleep(10 * (essai + 1))
    raise RuntimeError("Wikisource ne répond pas")


def membres(cat: str) -> list[str]:
    out, cont = [], {}
    while True:
        r = appel({"action": "query", "list": "categorymembers", "cmtitle": "Categoria:" + cat,
                   "cmlimit": "500", "cmnamespace": "0", **cont})
        out += [m["title"] for m in r["query"]["categorymembers"]]
        if "continue" not in r:
            return out
        cont = r["continue"]


CACHE = ICI / "cache_wikitexte.json"


def contenus(titres: list[str]) -> dict[str, str]:
    """Wikitexte des pages, par lots de 20 ; reprise possible grâce au cache local."""
    out = json.loads(CACHE.read_text()) if CACHE.exists() else {}
    reste = [t for t in titres if t not in out]
    for k in range(0, len(reste), 20):
        lot = reste[k:k + 20]
        r = appel({"action": "query", "titles": "|".join(lot), "prop": "revisions",
                   "rvprop": "content", "rvslots": "main"})
        for p in r["query"]["pages"].values():
            out[p["title"]] = p["revisions"][0]["slots"]["main"]["*"] if "revisions" in p else None
        for t in lot:
            out.setdefault(t, None)
        CACHE.write_text(json.dumps(out, ensure_ascii=False))
        print(f"  {min(k + 20, len(reste))}/{len(reste)}", flush=True)
    return {t: out[t] for t in titres if out.get(t)}


def sans_modeles(t: str) -> str:
    """Retire les modèles {{...}}, imbriqués compris."""
    out, prof, i = [], 0, 0
    while i < len(t):
        if t.startswith("{{", i):
            prof += 1; i += 2
        elif t.startswith("}}", i) and prof:
            prof -= 1; i += 2
        else:
            if not prof:
                out.append(t[i])
            i += 1
    return "".join(out)


CACHE_HTML = ICI / "cache_rendu.json"


def rendus(titres: list[str]) -> dict[str, str]:
    """Texte rendu des pages qui incluent des pages scannées (<pages index=...>), une par requête."""
    from bs4 import BeautifulSoup
    out = json.loads(CACHE_HTML.read_text()) if CACHE_HTML.exists() else {}
    reste = [t for t in titres if t not in out]
    for k, t in enumerate(reste):
        r = appel({"action": "parse", "page": t, "prop": "text"})
        html = r.get("parse", {}).get("text", {}).get("*", "")
        soup = BeautifulSoup(html, "html.parser")
        for el in soup.select(".ws-noexport, .noprint, .pagenum, .ws-pagenum, .mw-editsection, sup, "
                              ".reference, .references, style, script, table"):
            el.decompose()
        for br in soup.find_all("br"):
            br.replace_with("\n")
        out[t] = soup.get_text("\n")
        if k % 20 == 19 or k == len(reste) - 1:
            CACHE_HTML.write_text(json.dumps(out, ensure_ascii=False))
            print(f"  rendu {k + 1}/{len(reste)}", flush=True)
    return {t: out[t] for t in titres}


ANGLAIS = set("the and of to in that is with his her my your you thou thy not but".split())
PORTUGAIS = set("de que e o a não em um uma os as do da me se meu minha para com".split())


def nettoyer(wikitexte: str) -> tuple[str | None, str]:
    """Texte du poème, ou None et la raison de l'écart."""
    if wikitexte.startswith("@@RENDU@@"):              # texte déjà rendu (pages scannées)
        wikitexte = wikitexte[len("@@RENDU@@"):]
    if wikitexte.lstrip().upper().startswith("#REDIRECIONAMENTO"):
        return None, "redirection"
    if re.search(r"\|\s*tradutor\s*=\s*\S", wikitexte):
        return None, "traduction"
    lignes_brutes = [l for l in wikitexte.splitlines() if l.strip()]
    liens = sum(bool(re.match(r"^\s*[*#]\s*\[\[", l)) for l in lignes_brutes)
    if lignes_brutes and liens / len(lignes_brutes) > 0.4:
        return None, "sommaire"
    t = sans_modeles(wikitexte)
    t = re.sub(r"<ref[^>]*/>|<ref.*?</ref>", "", t, flags=re.S)
    t = re.sub(r"<[^>]+>", "\n", t)
    t = re.sub(r"\[\[(?:Categoria|Category|Ficheiro|Imagem|File):[^\]]*\]\]", "", t)
    t = re.sub(r"\[\[[^\]|]*\|([^\]]*)\]\]", r"\1", t)
    t = re.sub(r"\[\[([^\]]*)\]\]", r"\1", t)
    t = re.sub(r"\[https?://\S+\s*([^\]]*)\]", r"\1", t)
    t = re.sub(r"'{2,}", "", t)
    lignes = []
    for l in t.splitlines():
        l = re.sub(r"^[:;*#\s]+", "", l).strip()
        if not l or re.match(r"^=+.*=+$", l) or re.fullmatch(r"[\W\d_]+", l):
            continue
        lignes.append(l)
    if len(lignes) < 4:
        return None, "trop court"
    mots = " ".join(lignes).lower().split()
    if sum(w in ANGLAIS for w in mots) > sum(w in PORTUGAIS for w in mots):
        return None, "anglais"
    if sum(len(l.split()) for l in lignes) / len(lignes) > 16:
        return None, "prose"
    return "\n".join(lignes), "gardé"


def main():
    pages = {}                                     # titre -> (auteur, voix)
    for h in HETERONYMES:
        for t in membres(h):
            pages[t] = ("Fernando Pessoa", h)
    exclus = {t for c in EXCLUS_ORTHONYME for t in (pages if c in HETERONYMES else membres(c))}
    for t in membres("Fernando Pessoa"):
        if t not in exclus and t not in pages:
            pages[t] = ("Fernando Pessoa", "Fernando Pessoa (ortónimo)")
    for a in TEMOINS_PT + TEMOINS_BR:
        for t in membres(a):
            pages.setdefault(t, (a, a))
    print(len(pages), "pages à lire", flush=True)
    textes = contenus(sorted(pages))
    scannees = [t for t, w in textes.items() if "<pages" in w]
    print(len(scannees), "pages incluent des pages scannées : texte rendu", flush=True)
    for t, txt in rendus(scannees).items():
        textes[t] = "@@RENDU@@" + txt
    lignes, journal = [], []
    for titre, (auteur, voix) in sorted(pages.items()):
        w = textes.get(titre)
        texte, raison = nettoyer(w) if w is not None else (None, "absente")
        journal.append({"titre": titre, "auteur": auteur, "voix": voix, "decision": raison})
        if texte:
            lignes.append({"auteur": auteur, "voix": voix, "titre": titre, "texte": texte,
                           "n_mots": len(texte.split()),
                           "variante": "pt-BR" if auteur in TEMOINS_BR else "pt-PT"})
    d = pd.DataFrame(lignes).drop_duplicates("texte")
    d.to_parquet(ICI / "corpus_pessoa.parquet", index=False)
    (ICI / "collecte.json").write_text(json.dumps(journal, ensure_ascii=False, indent=1))
    print(d.groupby("voix").agg(poemes=("titre", "size"), mots=("n_mots", "sum")).sort_values("mots"))
    print(pd.DataFrame(journal).groupby(["voix", "decision"]).size().unstack(fill_value=0))


if __name__ == "__main__":
    main()
