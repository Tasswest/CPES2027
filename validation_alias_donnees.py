"""Données de la validation temporelle : paroles locales, albums publics Apple.

Les appariements de titres sont exacts après normalisation typographique.
Aucun rapprochement flou, aucune parole téléchargée ou envoyée au catalogue.
"""
from __future__ import annotations

import ast
import argparse
import hashlib
import json
from pathlib import Path
import re
import time
import unicodedata
import urllib.parse
import urllib.request

import pandas as pd

from comparaison_verification import cleaning_functions, digest, sha, write_json
from ziak_integrite import GROUPES, alias_artiste, annotation_non_interprete, norme

ROOT = Path(__file__).resolve().parent
CACHE = ROOT / "donnees/cache/validation_alias"
OUT = ROOT / "donnees/resultats/validation_alias"
SEED = 20261119
ALIASES = {
    "Ateyaba": ["Ateyaba", "Joke"],
    "Gims": ["Gims", "Maître Gims"],
    "Disiz": ["Disiz", "Disiz la Peste", "Disiz Peter Punk"],
    "web7": ["web7", "7 Jaws", "7Jaws", "JawsLee", "SeptMachoires"],
}
# L'année de transition est écartée, sans prétendre connaître le nom employé
# pour chacun des titres de cette année.
RUPTURES = {"Ateyaba": 2018, "Gims": 2019}


def title_key(value):
    value = re.sub(r"\([^)]*\b(?:feat|ft)\.?[^)]*\)", "", str(value), flags=re.I)
    return norme(value)


def album_key(value):
    # Regrouper les éditions d'un même album, et éviter un faux holdout deluxe.
    value = re.sub(r"[\[(].*?[\])]", "", str(value))
    value = re.sub(r"\b(?:deluxe|edition|édition|réédition|reedition|remaster(?:ed)?|expanded|bonus|version)\b.*", "", value, flags=re.I)
    return norme(value)


def strip_editorial_header(raw):
    """Garder les paroles après la notice Genius, sans couper une intro chantée."""
    text = re.sub(r"^.*?Lyrics", "", raw, count=1, flags=re.S)
    marker = re.search(r"\[\s*(?:Paroles?|Texte|Lyrics)\b[^\]]*\]", text, re.I)
    section = re.search(r"(?im)^\s*\[(?:intro|couplet|refrain|pont|outro|verse|chorus)\b",text)
    if marker and section and section.start() < marker.start():
        marker = None
    if marker:
        text = text[marker.end():].lstrip()
    more = re.search(r"\bRead More\b", text)
    text = text[more.end():].lstrip() if more else text
    return clean_annotation_metadata(text)


def clean_annotation_metadata(text):
    """Distinguer crédits, samples explicités et libellés de véritables invités."""
    output = []
    for line in text.splitlines():
        m = re.fullmatch(r"\s*\[([^\]\n]+)\]\s*",line)
        if m:
            label = m.group(1)
            key = norme(label)
            if key.startswith(("produitpar","prodpar","prodby","productionpar","composepar","realisepar","mixepar","enregistrepar","parolede","parolesde")):
                continue
            if re.search(r"\b(?:scratch(?:s|es)?|samples?|discours|interview|extrait)\b",label,re.I) or key.startswith("introduclip"):
                line = "[Voix : sample]"
            elif key in {"premierepartie","deuxiemepartie","troisiemepartie","premice","premices","rrefrain","pisteinstrumentale"}:
                line = "[Couplet]"
            elif key in {"nametag","fuckitsseezy"}:
                line = "[Intro : tag]"
            elif re.search(r"\ben solo\s*$",label,re.I):
                line = "[Couplet : " + re.sub(r"\s+en solo\s*$","",label,flags=re.I) + "]"
        output.append(line)
    return "\n".join(output)


def mask_self_names(text, artist, clean):
    """Éviter qu'un contrôle sans renommage soit reconnu par son nom dans le texte."""
    names = {clean(name) for name in ALIASES.get(artist,[artist])}
    for name in sorted(names,key=len,reverse=True):
        if name:
            text = re.sub(r"(?<!\w)"+re.escape(name)+r"(?!\w)"," ",text)
    return re.sub(r"\s+"," ",text).strip()


def load_strict():
    funcs, _ = cleaning_functions()
    d = pd.read_csv(ROOT / "donnees/corpus_sans_feats.csv",
                    usecols=["artist", "title", "year", "lyrics", "url"]).dropna(subset=["artist", "lyrics", "year"])
    # Le corpus historique peut conserver une notice éditoriale avant les paroles.
    # Repartir des mêmes archives balisées permet de l'enlever avant suppression
    # des balises, uniformément pour tous les artistes.
    wanted_urls = set(d.url)
    raw = {}
    with (ROOT / "donnees/genius/corpus_balises.jsonl").open() as f:
        for line in f:
            r = json.loads(line)
            if r.get("url") in wanted_urls:
                raw[r["url"]] = r.get("lyrics_raw", "")
    ns = raw_namespace()
    cleaned, audit = [], []
    for r in d.itertuples():
        page = raw.get(r.url, "")
        before = funcs["clean_lyrics"](r.lyrics)
        text = strip_editorial_header(page) if page else ""
        valid = any(ns["est_balise_de_section"](line) for line in text.splitlines())
        aliases = alias_artiste(r.artist) | set(ALIASES.get(r.artist,[]))
        kept,_ = ns["texte_selon_option"](text, aliases, "titres") if valid else (None,{})
        clean_body = funcs["clean_lyrics"](ns["lg_clean"](kept)) if kept is not None else ""
        after = mask_self_names(clean_body,r.artist,funcs["clean_lyrics"])
        cleaned.append(after)
        if before != after:
            audit.append({"artist":r.artist,"title":r.title,"url":r.url,
                          "tokens_avant":len(funcs["tokenize"](before)),"tokens_apres":len(funcs["tokenize"](after)),
                          "notice_ou_reconstruction":before != clean_body,"nom_artiste_retire":clean_body != after,
                          "decision":"texte_reconstruit" if after else ("balises_utiles_absentes" if not valid else "invite_ou_intervenant_non_resolu")})
    d["text"] = cleaned
    OUT.mkdir(parents=True,exist_ok=True)
    pd.DataFrame(audit).to_csv(OUT / "nettoyage_notices_genius.csv",index=False)
    d["n_tokens"] = d.text.map(lambda t: len(funcs["tokenize"](t)))
    d = d[d.n_tokens >= 100].copy()
    d["song_hash"] = d.text.map(lambda t: hashlib.sha256(t.encode()).hexdigest())
    d = d[d.groupby("song_hash").artist.transform("nunique") == 1]
    d = d.sort_values(["artist", "title", "url"], kind="stable").drop_duplicates(["artist", "song_hash"])
    d["year"] = d.year.astype(int)
    d["title_key"] = d.title.map(title_key)
    # Des éditions, lives ou remixes ne doivent pas traverser la séparation.
    d = d[~d.title.str.contains(r"\b(?:remix|live|instrumental|karaok[eé])\b", case=False, regex=True)].copy()
    return d.drop(columns="lyrics").reset_index(drop=True)


def preparation_metadata():
    """Choisir les contrôles d'après les volumes, avant tout score stylométrique."""
    OUT.mkdir(parents=True, exist_ok=True)
    frozen = OUT / "controles_avant_catalogue.csv"
    if frozen.exists():
        # Conserver la présélection publiée après une correction du nettoyage.
        eligible = pd.read_csv(frozen)
        artists = [*RUPTURES,"Disiz","Ziak","web7",*eligible.artist.tolist()]
        write_json(CACHE / "artistes_catalogue.json",artists)
        return artists
    d = load_strict()
    excluded = {norme(x) for x in [*GROUPES, "Ziak", "Mikeysem", "web7", *RUPTURES, "Disiz"]}
    rows = []
    for a, g in d.groupby("artist"):
        if norme(a) in excluded:
            continue
        # Des références antérieures à l'émergence de Ziak et une suite distincte.
        years = sorted(g.year.unique())
        cuts = []
        for year in years[1:]:
            if year > 2020:
                continue
            early, late = g[g.year < year], g[g.year >= year]
            if len(early) >= 5 and len(late) >= 5:
                cuts.append((min(early.n_tokens.sum(), late.n_tokens.sum()), int(year)))
        if cuts:
            size, year = max(cuts)
            if size >= 4500:
                rows.append({"artist": a, "cut": year, "volume_min_avant_catalogue": int(size)})
    eligible = pd.DataFrame(rows).sort_values(["volume_min_avant_catalogue", "artist"], ascending=[False, True]).head(120)
    eligible.to_csv(OUT / "controles_avant_catalogue.csv", index=False)
    artists = [*RUPTURES, "Disiz", "Ziak", "web7", *eligible.artist.tolist()]
    write_json(CACHE / "artistes_catalogue.json", artists)
    return artists


def collect_metadata():
    artists = preparation_metadata()
    folder = CACHE / "catalogue"
    folder.mkdir(parents=True, exist_ok=True)
    for i, artist in enumerate(artists):
        for name in ALIASES.get(artist, [artist]):
            path = folder / f"{norme(name)}.json"
            if path.exists():
                continue
            query = {"term": name, "entity": "song", "attribute": "artistTerm", "country": "FR", "limit": 200}
            url = "https://itunes.apple.com/search?" + urllib.parse.urlencode(query)
            for attempt in range(3):
                try:
                    request = urllib.request.Request(url, headers={"User-Agent": "ZiakResearch/1.0 (local academic comparison)"})
                    with urllib.request.urlopen(request, timeout=40) as response:
                        data = json.load(response)
                    write_json(path, {"url": url, "date_collecte": "2026-11-18", "data": data})
                    break
                except Exception as e:
                    if attempt == 2:
                        write_json(folder / f"{norme(name)}_echec.json", {"url": url, "erreur": str(e)})
                    time.sleep(4)
            time.sleep(3.1)  # environ 20 appels/minute, sans collecte de paroles
        print(f"Catalogue {i+1}/{len(artists)} : {artist}", flush=True)


def match_albums(d):
    records = []
    mapping = {norme(name): artist for artist in json.loads((CACHE / "artistes_catalogue.json").read_text())
               for name in ALIASES.get(artist, [artist])}
    for path in sorted((CACHE / "catalogue").glob("*.json")):
        archived = json.loads(path.read_text())
        for r in archived.get("data", {}).get("results", []):
            artist = mapping.get(norme(r.get("artistName", "")))
            if not artist or r.get("wrapperType") != "track":
                continue
            album = r.get("collectionName", "")
            if not album or re.search(r"\b(?:single|compilation|best of|greatest hits)\b", album, re.I):
                continue
            if not isinstance(r.get("releaseDate"),str) or not r["releaseDate"][:4].isdigit():
                continue
            if not title_key(r.get("trackName","")) or not album_key(album):
                continue
            records.append({"artist": artist, "title_key": title_key(r.get("trackName", "")),
                            "album": album, "album_key": album_key(album), "catalogue_artist_id": r.get("artistId"),
                            "catalogue_year": int(r["releaseDate"][:4]),
                            "catalogue_url": r.get("trackViewUrl", ""), "catalogue_api": archived["url"]})
    meta = pd.DataFrame(records).drop_duplicates()
    # Les sous-titres d'édition peuvent être hors parenthèses. Fusionner les
    # préfixes longs d'un même artiste, avant de vérifier le holdout d'albums.
    families = {}
    for artist,g in meta.groupby("artist"):
        keys = sorted(set(g.album_key),key=lambda k:(len(k),k))
        for key in keys:
            families[artist,key] = next((base for base in keys if len(base) >= 8 and key.startswith(base)),key)
    meta["album_key"] = [families[a,k] for a,k in zip(meta.artist,meta.album_key)]
    merged = d.merge(meta, how="inner", on=["artist", "title_key"])
    # Un titre de 2010 réédité en 2023 ne devient pas une chanson de 2023.
    merged = merged[(merged.year - merged.catalogue_year).abs() <= 1]
    # Le nom seul ne suffit pas à écarter un homonyme : demander trois titres
    # concordants à des dates compatibles pour chaque identifiant de catalogue.
    anchors = merged.groupby(["artist","catalogue_artist_id"]).title_key.transform("nunique")
    merged = merged[anchors >= 3]
    ambiguous = merged.groupby(["artist", "song_hash"]).album_key.transform("nunique") > 1
    merged.loc[ambiguous].drop(columns="text").to_csv(OUT / "albums_ambigus_exclus.csv", index=False)
    merged = merged[~ambiguous].sort_values(["artist", "title", "catalogue_year", "catalogue_url"])
    merged = merged.drop_duplicates(["artist", "song_hash"])
    merged.drop(columns="text").to_csv(OUT / "albums_apparies.csv", index=False)
    return merged.reset_index(drop=True)


def enrich_metadata():
    """La recherche textuelle est incomplète : compléter par identifiant artiste."""
    artists = json.loads((CACHE / "artistes_catalogue.json").read_text())
    for i, artist in enumerate(artists):
        aliases = {norme(n) for n in ALIASES.get(artist, [artist])}
        ids = set()
        # Identifiants vérifiés sur les pages Apple publiques. Les recherches
        # textuelles omettent notamment ces albums et confondent deux Ziak.
        # music.apple.com/us/album/1654986997 ; /us/album/1542681600
        # music.apple.com/tr/artist/ziak/976216405
        ids.update({"Gims":[1654986997,1542681600],"Ziak":[976216405]}.get(artist,[]))
        for name in ALIASES.get(artist, [artist]):
            path = CACHE / "catalogue" / f"{norme(name)}.json"
            if not path.exists():
                continue
            data = json.loads(path.read_text())["data"]
            ids.update(r["artistId"] for r in data.get("results", []) if r.get("artistId")
                       and norme(r.get("artistName", "")) in aliases)
        for ident in sorted(ids):
            path = CACHE / "catalogue" / f"lookup_{ident}.json"
            if path.exists():
                continue
            url = f"https://itunes.apple.com/lookup?id={ident}&entity=song&country=FR&limit=200"
            for attempt in range(3):
                try:
                    with urllib.request.urlopen(url, timeout=40) as response:
                        data = json.load(response)
                    write_json(path, {"url": url, "date_collecte": "2026-11-18", "data": data})
                    break
                except Exception as e:
                    if attempt == 2:
                        write_json(path.with_name(path.stem + "_echec.json"), {"url": url, "erreur": str(e)})
                    time.sleep(4)
            time.sleep(3.1)
        print(f"Catalogue enrichi {i+1}/{len(artists)} : {artist}", flush=True)


def raw_namespace():
    """Charge les définitions existantes, sans exécuter analyses ni collecte."""
    nb = json.loads((ROOT / "ziak_stylometrie.ipynb").read_text())
    ns, _ = cleaning_functions()
    ns.update({"Path": Path, "json": json, "re": re, "unicodedata": unicodedata,
               "pd": pd, "annotation_non_interprete": annotation_non_interprete,
               "DONNEES": ROOT / "donnees", "DOSSIER_GENIUS": ROOT / "donnees/genius",
               "VARIANTE": "sans_feats_normalise", "OPTION_FEATURINGS": "titres"})
    for index in [12, 16, 59, 64]:
        tree = ast.parse("".join(nb["cells"][index]["source"]))
        if index == 16:
            nodes = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in ["lg_clean", "strip_genius_header"]]
        else:
            nodes = [n for n in tree.body if isinstance(n, (ast.Assign, ast.FunctionDef))]
        exec(compile(ast.Module(body=nodes, type_ignores=[]), f"notebook-cell-{index}", "exec"), ns)
    ns["strip_genius_header"] = strip_editorial_header
    return ns


def supplementary():
    ns = raw_namespace()
    rows = []
    for artist, filename, ident, aliases in [
        ("Ziak", "ziak_raw.json", 2113831, {"Ziak"}),
        ("web7", "web7_raw.json", 1078135, set(ALIASES["web7"]))]:
        for r in json.loads((ROOT / "donnees/genius" / filename).read_text()):
            if r.get("primary_artist_id") != ident or r.get("language") != "fr" or not r.get("lyrics_raw"):
                continue
            year = r.get("year")
            if year is None or int(year) > 2025:
                continue
            text = ns["strip_genius_header"](r["lyrics_raw"])
            if not any(ns["est_balise_de_section"](l) for l in text.splitlines()):
                continue
            text, _ = ns["texte_selon_option"](text, aliases, "titres", r.get("featured_artists"))
            if text is None:
                continue
            clean = mask_self_names(ns["clean_lyrics"](ns["lg_clean"](text)),artist,ns["clean_lyrics"])
            rows.append({"artist": artist, "title": r["title"], "year": int(year), "url": r["url"],
                         "text": clean, "n_tokens": len(ns["tokenize"](clean)),
                         "song_hash": hashlib.sha256(clean.encode()).hexdigest(),
                         "title_key": title_key(r["title"]), "album": r.get("album"),
                         "album_key": album_key(r.get("album") or ""), "source": filename})
    mikey = ns["charge_mikeysem"]()
    for r in mikey.itertuples():
        clean = mask_self_names(ns["clean_lyrics"](r.lyrics),"Mikeysem",ns["clean_lyrics"])
        rows.append({"artist": "Mikeysem", "title": r.title, "year": r.year,
                     "url": "", "text": clean, "n_tokens": len(ns["tokenize"](clean)),
                     "song_hash": hashlib.sha256(clean.encode()).hexdigest(),
                     "title_key": title_key(r.title), "album": None, "album_key": "", "source": r.source})
    d = pd.DataFrame(rows)
    d = d[d.n_tokens >= 100].drop_duplicates(["artist", "song_hash"])
    # Un même texte présent dans deux corpus supplémentaires est exclu des deux.
    d = d[d.groupby("song_hash").artist.transform("nunique") == 1]
    return d.reset_index(drop=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--enrichir", action="store_true")
    args = p.parse_args()
    if args.enrichir:
        enrich_metadata()
    else:
        collect_metadata()
