"""Pilote : un changement de pseudonyme déplace-t-il le style plus que le temps ?

Exécution, depuis la racine du projet :
    python3 Heteronymes/pilote.py                 # corpus français (cache réutilisé)
    python3 Heteronymes/pilote.py --recalculer
    python3 Heteronymes/pilote.py --corpus en     # corpus anglophone (collecte_anglophone.py)

Principe (voir PROTOCOLE.md) :
1. Chaque carrière est découpée en blocs chronologiques de chansons entières
   (au moins T tokens), sans qu'un bloc traverse un changement de nom.
2. Deux mesures classiques : Cosine Delta sur trigrammes de caractères et
   Delta de Burrows sur les mots les plus fréquents.
3. La dérive « normale » avec le temps est estimée sur les artistes témoins
   (pente distance ~ écart en années, effets fixes par artiste).
4. Effet du pseudonyme = écart moyen des paires de blocs traversant le changement
   par rapport à cette dérive, ramené sur une échelle 0 (même artiste, même
   période) à 1 (artistes différents de la même époque).
5. Placebo : la même statistique, calculée sur les témoins avec une coupure
   arbitraire, donne la distribution attendue sans changement de nom.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import CountVectorizer

ROOT = Path(__file__).resolve().parent.parent
ICI = ROOT / "Heteronymes"
CACHE = ICI / "cache"
RES = ICI / "resultats" / "fr"      # redéfinis dans main() selon le corpus
FIG = ICI / "figures" / "fr"
sys.path.insert(0, str(ROOT))

# Mode « caractéristiques » : HETERONYMES_COMPTES=1 fait lire aux scripts les comptes par bloc publiés
# dans Heteronymes/caracteristiques/ au lieu des paroles (qui ne sont pas redistribuées).
MODE_COMPTES = __import__("os").environ.get("HETERONYMES_COMPTES") == "1"
CARACT = ICI / "caracteristiques"

T_MIN = 1500          # tokens minimum par bloc (chansons entières)
N_CHAR = 2000         # trigrammes de caractères retenus
N_MOTS = 300          # mots les plus fréquents (Delta de Burrows)
ECART_EPOQUE = 2      # années max entre blocs de deux artistes « contemporains »


# --------------------------------------------------------------------------
# Cas étudiés : phases successives d'un même artiste (vérité terrain connue)
# --------------------------------------------------------------------------
CAS = pd.read_csv(ICI / "cas.csv", comment="#")

# Noms à neutraliser dans les paroles, pour qu'un texte ne soit pas rapproché
# (ou éloigné) simplement parce qu'il cite l'ancien ou le nouveau pseudonyme.
NOMS_A_MASQUER = {
    "Gims": ["Gims", "Maître Gims", "Maitre Gims", "Meugui", "Megui", "GIMS"],
    "Ateyaba": ["Ateyaba", "Joke"],
    "Dinos": ["Dinos", "Dinos Punchlinovic", "Punchlinovic"],
    "Disiz": ["Disiz", "Disiz la Peste", "Disiz Peter Punk", "Peter Punk"],
}

# Groupes présents dans le corpus : plusieurs plumes, donc exclus des témoins.
GROUPES_SUPPL = [
    "PNL", "Bigflo & Oli", "Sexion d’Assaut", "1995", "S-Crew", "47ter", "4Keus",
    "13 Block", "DTF", "Djadja & Dinaz", "Fonky Family", "Psy 4 de la Rime",
    "Saïan Supa Crew", "Scred Connexion", "Sniper", "Tandem", "TTC", "La Rumeur",
    "Klub des Loosers", "Stupeflip", "Svinkels", "L’Entourage", "Columbine",
    "Ideal J", "Ärsenik (Group)", "Assassin (FRA)", "Les Sages Poètes de la Rue",
    "Butter Bullets", "McFly & Carlito", "Set&Match", "Therapie TAXI", "Odezenne",
    "Cabadzi", "Casseurs Flowters", "Lunatic", "IAM", "Suprême NTM", "113",
    "Mafia K’1 Fry", "La Cliqua", "Expression Direkt", "Neg’ Marrons", "MZ", "SDM",
    "Bisso Na Bisso", "Manau", "Alliance Ethnik", "L’Skadrille", "Chiens de Paille",
    "Tout Simplement Noir", "Ministère A.M.E.R.", "Le Klub des 7", "Fatal Bazooka",
    "Kalash Criminel", "Shtar Academy", "Team BS", "Hocus Pocus", "La Swija",
    "Milk Coffee and Sugar", "High Five Crew", "Bastard Prod", "TSR Crew", "Triptik",
    "Puzzle (Fra)", "Octobre Rouge", "L’Armée des 12", "Unité 2 Feu", "Rapsonic",
    "Lala &ce", "Twin Twin", "Le 3ème Œil", "La Caution", "Psykick Lyrikah",
    "Spoke Orkestra", "Gravité Zéro", "Noyau Dur", "Mafia Trece", "La Brigade",
    "Raggasonic", "Fabulous Trobadors", "La Fine Equipe", "SKS Crew", "Ghetto Fabulous Gang",
    "Le Peuple de l’Herbe", "Démocrates D", "Les Spécialistes", "Intouchable",
    "Hippocampe Fou", "X-Men", "La Canaille", "Beat de Boul", "Kalash l’Afro",
]
EXCLUS_TEMOINS = ["Ziak", "web7", "Mikeysem", "Lorenzo", "Mister V", "Sofiane", "Black M",
                  "Gazo", "Kery James"]  # alias simultanés, persona ou changement non datable


# --------------------------------------------------------------------------
# 1. Corpus : même nettoyage que la validation d'alias (notices Genius retirées,
#    invités exclus, noms propres neutralisés), écrit dans le dossier de l'étude.
# --------------------------------------------------------------------------
def fichier_comptes(nom: str) -> Path:
    return CARACT / f"blocs_{nom}_T{T_MIN}.parquet"


def lire_comptes(nom: str) -> pd.DataFrame:
    """Blocs publiés (métadonnées et comptes), tels que blocs() les aurait produits."""
    f = fichier_comptes(nom)
    if not f.exists():
        raise SystemExit(f"{f} absent : ce calcul n'est pas disponible en mode caractéristiques.")
    return pd.read_parquet(f)


def est_table_de_blocs(d: pd.DataFrame) -> bool:
    return "n_mots" in d.columns and "annee" in d.columns


def charger_corpus(recalculer: bool) -> pd.DataFrame:
    chemin = CACHE / "corpus.parquet"
    if chemin.exists() and not recalculer:
        return pd.read_parquet(chemin)
    import validation_alias_donnees as vad
    vad.OUT = CACHE / "nettoyage"          # ne pas réécrire les sorties de l'ancienne étude
    for artiste, noms in NOMS_A_MASQUER.items():
        vad.ALIASES[artiste] = noms
    d = vad.load_strict()
    CACHE.mkdir(parents=True, exist_ok=True)
    d.to_parquet(chemin, index=False)
    return d


def charger_corpus_option2(recalculer: bool) -> pd.DataFrame:
    """Option 2 des featurings : seuls les passages des invités sont retirés.

    Même nettoyage que l'option 1 (notices Genius, balises, noms masqués), mais en
    partant du corpus qui garde les titres avec invités, et avec
    texte_selon_option(..., "parties"). Les artistes sont ceux de l'option 1, pour
    que seule la façon de traiter les featurings diffère.
    """
    import hashlib
    import json as js
    chemin = CACHE / "corpus_option2.parquet"
    if chemin.exists() and not recalculer:
        return pd.read_parquet(chemin)
    import validation_alias_donnees as vad
    from ziak_integrite import alias_artiste
    for artiste, noms in NOMS_A_MASQUER.items():
        vad.ALIASES[artiste] = noms
    funcs, _ = vad.cleaning_functions()
    ns = vad.raw_namespace()
    artistes = set(charger_corpus(False).artist)
    d = pd.read_csv(ROOT / "donnees/corpus_sans_invites.csv", usecols=["artist", "title", "year", "lyrics", "url"])
    d = d.dropna(subset=["artist", "lyrics", "year"])
    d = d[d.artist.isin(artistes)].copy()
    urls, brut = set(d.url), {}
    with (ROOT / "donnees/genius/corpus_balises.jsonl").open() as f:
        for ligne in f:
            r = js.loads(ligne)
            if r.get("url") in urls:
                brut[r["url"]] = r.get("lyrics_raw", "")
    textes = []
    for r in d.itertuples():
        page = brut.get(r.url, "")
        t = vad.strip_editorial_header(page) if page else ""
        valide = any(ns["est_balise_de_section"](l) for l in t.splitlines())
        alias = alias_artiste(r.artist) | set(vad.ALIASES.get(r.artist, []))
        garde, _ = ns["texte_selon_option"](t, alias, "parties") if valide else (None, {})
        corps = funcs["clean_lyrics"](ns["lg_clean"](garde)) if garde is not None else ""
        textes.append(vad.mask_self_names(corps, r.artist, funcs["clean_lyrics"]))
    d["text"] = textes
    d["n_tokens"] = d.text.map(lambda t: len(funcs["tokenize"](t)))
    d = d[d.n_tokens >= 100].copy()
    d["song_hash"] = d.text.map(lambda t: hashlib.sha256(t.encode()).hexdigest())
    d = d[d.groupby("song_hash").artist.transform("nunique") == 1]
    d = d.sort_values(["artist", "title", "url"], kind="stable").drop_duplicates(["artist", "song_hash"])
    d["year"] = d.year.astype(int)
    d = d[~d.title.str.contains(r"\b(?:remix|live|instrumental|karaok[eé])\b", case=False, regex=True)]
    d = d.drop(columns="lyrics").reset_index(drop=True)
    d.to_parquet(chemin, index=False)
    return d


def charger_fr(corpus: str, recalculer: bool = False) -> pd.DataFrame:
    if MODE_COMPTES:
        return lire_comptes(corpus)
    d = charger_corpus_option2(recalculer) if corpus == "fr2" else charger_corpus(recalculer)
    return retirer_quasi_doublons(d) if QUASI_DOUBLONS else d


def phase_de(row, cas_artiste: pd.DataFrame):
    for c in cas_artiste.itertuples():
        titres = [t.strip().lower() for t in str(c.titres).split("|")] if isinstance(c.titres, str) else []
        if titres and str(row.title).strip().lower() in titres:
            return c.phase
    for c in cas_artiste.itertuples():
        if isinstance(c.titres, str):
            continue
        if c.annee_debut <= row.year <= c.annee_fin:
            return c.phase
    return None   # année de transition ou hors phases : écartée


def preparer(d: pd.DataFrame) -> pd.DataFrame:
    if est_table_de_blocs(d):
        return d
    from ziak_integrite import GROUPES, norme
    exclus = {norme(x) for x in [*GROUPES, *GROUPES_SUPPL, *EXCLUS_TEMOINS]}
    d = d[~d.artist.map(norme).isin(exclus)].copy()
    d["phase"] = "unique"
    d["cas"] = False
    for artiste, g in CAS.groupby("artiste"):
        m = d.artist == artiste
        d.loc[m, "phase"] = d[m].apply(phase_de, axis=1, cas_artiste=g)
        d.loc[m, "cas"] = True
    return d[d.phase.notna()].copy()


# --------------------------------------------------------------------------
# 1 bis. Corpus anglophone (jeu publié, nettoyé ; voir collecte_anglophone.py)
# --------------------------------------------------------------------------
# Pages Genius exclues des témoins : groupes, personas, changements de nom connus.
MARQUES_GROUPE = r"(?:&| and | x |\+|\bclan\b|\bcrew\b|\bgang\b|\bsquad\b|\bmafia\b|\bboyz?\b|\bboys\b|" \
                 r"\bbrothers\b|\bbros\b|\bfamily\b|\bkids\b|\bclick\b|\bposse\b|\bcollective\b|" \
                 r"\bsociety\b|\bunion\b|\bcartel\b|\bcamp\b|\barmy\b|\bmob\b|\bcypher\b|\bgenius\b|" \
                 r"\bfreestyle\b|\bremix\b|\bvarious\b|\bsoundtrack\b|\bthe roots\b|\boutkast\b|\bduo\b)"
EXCLUS_TEMOINS_EN = [
    "Eminem", "Slim Shady", "Nicki Minaj", "Tyler, The Creator", "Childish Gambino", "Ghostface Killah",
    "Young Jeezy", "Jeezy", "Lil Boosie", "Boosie Badazz", "2 Chainz", "Tity Boi", "Bow Wow", "Lil Bow Wow",
    "Puff Daddy", "Diddy", "P. Diddy", "Kanye West", "Ye", "Madlib", "Quasimoto", "Method Man", "Raekwon",
    "Madvillain", "JJ DOOM", "DANGERDOOM", "KMD", "Czarface", "Prince Paul", "Dan the Automator",
]
SEUIL_TEMOIN_CHANSONS = 60       # chansons minimum pour un témoin
SEUIL_TEMOIN_DUREE = 6           # années de carrière minimum
MAX_TEMOINS = 150                # les plus fournis, pour borner le calcul


def nettoyer_en(t: str) -> str:
    import re
    t = re.sub(r"(?m)^\s*\[[^\]]*\]\s*$", " ", str(t))          # balises de section
    t = t.replace("’", "'").replace("‘", "'").lower()
    t = re.sub(r"[^a-z0-9' \n]", " ", t)
    return re.sub(r"\s+", " ", t).strip()


def masquer(t: str, noms) -> str:
    import re
    for n in sorted({nettoyer_en(x) for x in noms if x}, key=len, reverse=True):
        if n:
            t = re.sub(r"(?<![a-z0-9])" + re.escape(n) + r"(?![a-z0-9])", " ", t)
    return re.sub(r"\s+", " ", t).strip()



# Quasi-doublons : rééditions, versions « LP » ou « clean », remasters d'une même chanson, que le
# dédoublonnage exact laisse passer. Retirés par défaut ; HETERONYMES_QUASI_DOUBLONS=0 les garde (version
# antérieure de l'étude, pour comparaison) :
# au sein d'un même artiste, deux textes dont les suites de cinq mots se recouvrent à 50 % ou plus
# (indice de Jaccard) sont une même chanson ; on garde la version la plus ancienne.
QUASI_DOUBLONS = __import__("os").environ.get("HETERONYMES_QUASI_DOUBLONS", "1") == "1"
SEUIL_QUASI_DOUBLON = 0.5


def retirer_quasi_doublons(d: pd.DataFrame, colonne_texte: str = "text") -> pd.DataFrame:
    from sklearn.feature_extraction.text import HashingVectorizer
    hv = HashingVectorizer(analyzer="word", ngram_range=(5, 5), n_features=2 ** 22, binary=True, norm=None,
                           alternate_sign=False)
    retirer = []
    for _, g in d.sort_values(["year", "title"], kind="stable").groupby("artist", sort=False):
        X = hv.transform(g[colonne_texte]).tocsr().astype(np.float32)
        n = np.asarray(X.sum(1)).ravel()
        inter = (X @ X.T).toarray()
        J = np.where(n[:, None] + n[None, :] - inter > 0, inter / np.maximum(n[:, None] + n[None, :] - inter, 1), 0)
        garde = np.ones(len(g), bool)
        for k in range(len(g)):
            if garde[k]:
                dup = np.where(J[k, k + 1:] >= SEUIL_QUASI_DOUBLON)[0] + k + 1
                garde[dup] = False
        retirer += list(g.index[~garde])
    return d.drop(index=retirer)

def charger_en() -> pd.DataFrame:
    if MODE_COMPTES:
        return lire_comptes("en")
    import glob, hashlib, re
    from ziak_integrite import norme
    fichiers = sorted(glob.glob(str(CACHE / "anglophone" / "rap_*.parquet")))
    if not fichiers:
        raise SystemExit("Lancer d'abord : python3 Heteronymes/collecte_anglophone.py")
    meta = pd.concat([pd.read_parquet(f, columns=["artist", "tag", "year"]) for f in fichiers], ignore_index=True)
    cas = CAS.copy()
    page_vers_identite = {}
    for c in cas.itertuples():
        for page in str(c.pages).split("|"):
            page_vers_identite[norme(page)] = c.artiste
    pages_cas = {a for a in meta.artist.unique() if norme(a) in page_vers_identite}
    # témoins : pages solo, assez fournies, longue carrière, rap uniquement
    exclus = {norme(x) for x in EXCLUS_TEMOINS_EN}
    m = meta[~meta.artist.isin(pages_cas) & (meta.tag == "rap") & meta.year.between(1980, 2023)]
    stats = m.groupby("artist").agg(n=("year", "size"), y0=("year", "min"), y1=("year", "max"))
    ok = stats[(stats.n >= SEUIL_TEMOIN_CHANSONS) & (stats.y1 - stats.y0 >= SEUIL_TEMOIN_DUREE)]
    ok = ok[~ok.index.str.lower().str.contains(MARQUES_GROUPE, regex=True)]
    ok = ok[~ok.index.map(norme).isin(exclus)]
    temoins = set(ok.sort_values("n", ascending=False).head(MAX_TEMOINS).index)
    del meta, m
    garde = list(pages_cas | temoins)
    d = pd.concat([pd.read_parquet(f, filters=[("artist", "in", garde)]) for f in fichiers], ignore_index=True)
    d = d[d.year.between(1980, 2023) & (d.tag.eq("rap") | d.artist.isin(pages_cas))]
    d = d[~d.title.fillna("").str.contains(r"\b(?:remix|live|instrumental|skit|interview|snippet|demo)\b", case=False, regex=True)]
    d["identite"] = d.artist.map(lambda a: page_vers_identite.get(norme(a)))
    d["cas"] = d.identite.notna()
    d.loc[~d.cas, "identite"] = d.loc[~d.cas, "artist"]
    # noms masqués : toutes les pages de l'identité, et les noms de phase
    noms = {i: set() for i in d.identite.unique()}
    for c in cas.itertuples():
        noms.setdefault(c.artiste, set()).update(set(str(c.pages).split("|")) | {c.nom, c.artiste})
    for a in temoins:
        noms[a].add(a)
    d["text"] = [masquer(nettoyer_en(t), noms[i]) for t, i in zip(d.lyrics, d.identite)]
    d["n_tokens"] = d.text.str.split().str.len()
    d = d[d.n_tokens >= 100]
    d["h"] = d.text.map(lambda t: hashlib.sha256(t.encode()).hexdigest())
    # un même texte sur deux pages d'une même identité : on garde la page de persona (la plus rare)
    d["taille_page"] = d.groupby("artist").artist.transform("size")
    d = d.sort_values("taille_page").drop_duplicates(["identite", "h"])
    d = d[d.groupby("h").identite.transform("nunique") == 1]   # texte partagé entre identités : exclu
    d["year"] = d.year.astype(int)
    d = d.rename(columns={"artist": "page"}).rename(columns={"identite": "artist"})
    return retirer_quasi_doublons(d) if QUASI_DOUBLONS else d


def preparer_en(d: pd.DataFrame) -> pd.DataFrame:
    if est_table_de_blocs(d):
        return d
    from ziak_integrite import norme
    d["phase"] = "unique"
    for artiste, g in CAS.groupby("artiste"):
        m = d.artist == artiste
        ph = pd.Series(None, index=d.index[m], dtype=object)
        for c in g.itertuples():
            pages = {norme(x) for x in str(c.pages).split("|")}
            sel = d[m].page.map(norme).isin(pages) & d[m].year.between(c.annee_debut, c.annee_fin)
            ph[sel[sel].index] = c.phase
        d.loc[m, "phase"] = ph
    return d[d.phase.notna()].copy()


# --------------------------------------------------------------------------
# 2. Blocs chronologiques de chansons entières
# --------------------------------------------------------------------------
def blocs(d: pd.DataFrame) -> pd.DataFrame:
    if est_table_de_blocs(d):
        return d
    lignes = []
    for (artiste, phase), g in d.sort_values(["artist", "year", "title"]).groupby(["artist", "phase"], sort=False):
        textes, annees, n = [], [], 0
        for r in g.itertuples():
            textes.append(r.text); annees.append((r.year, r.n_tokens)); n += r.n_tokens
            if n >= T_MIN:
                poids = np.array([a[1] for a in annees]); ans = np.array([a[0] for a in annees])
                lignes.append({"artist": artiste, "phase": phase, "cas": bool(g.cas.iloc[0]),
                               "annee": float((ans * poids).sum() / poids.sum()),
                               "n_chansons": len(textes), "n_tokens": n, "texte": " ".join(textes)})
                textes, annees, n = [], [], 0
    b = pd.DataFrame(lignes)
    b["ordre"] = b.groupby("artist").annee.rank(method="first")
    return b.reset_index(drop=True)


# --------------------------------------------------------------------------
# 3. Distances classiques
# --------------------------------------------------------------------------
def zscores(X):
    X = X / X.sum(1, keepdims=True)
    return (X - X.mean(0)) / (X.std(0) + 1e-12)


# Mots outils (liste fermée) : pronoms, déterminants, prépositions, conjonctions,
# auxiliaires, négation. Ils portent le style sans porter le thème d'un projet.
MOTS_OUTILS = {
    "fr": """je tu il elle on nous vous ils elles me te se moi toi lui leur leurs eux y en le la les l un une des du
        de à au aux ce cet cette ces ça cela ceci mon ma mes ton ta tes son sa ses notre nos votre vos qui que quoi
        dont où quand comme si mais ou et donc or ni car pour par sur sous dans avec sans chez vers entre contre
        depuis pendant avant après jusqu ne pas plus jamais rien personne point non oui très trop peu bien mal
        tout tous toute toutes même aussi encore déjà toujours ici là alors puis être suis es est sommes êtes sont
        étais était été avoir ai as a avons avez ont avais avait eu faire fais fait vais va vont aller peux peut
        veux veut dois doit quel quelle quels quelles chaque autre autres""".split(),
    "en": """i me my mine myself you your yours yourself he him his himself she her hers herself it its itself we
        us our ours they them their theirs themselves a an the this that these those who whom whose which what
        where when why how and or but nor so yet if then than because as while though although until unless of
        to in on at by for with without from into onto upon about over under after before between through
        against during up down out off not no never nothing none very too just only also still even all any
        some each every both either neither am is are was were be been being have has had do does did will
        would shall should can could may might must gonna wanna gotta ain't don't can't won't i'm it's
        there here""".split(),
    # portugais (étude Pessoa) : même logique de liste fermée ; contractions courantes incluses
    "pt": """eu tu ele ela nós vós eles elas me te se lhe nos vos lhes mim ti si comigo contigo consigo meu minha
        meus minhas teu tua teus tuas seu sua seus suas nosso nossa nossos nossas vosso vossa vossos vossas o a os
        as um uma uns umas este esta estes estas isto esse essa esses essas isso aquele aquela aqueles aquelas
        aquilo do da dos das no na nas ao aos à às pelo pela pelos pelas num numa dum duma deste desta disto
        desse dessa disso daquele daquela daquilo neste nesta nisto nesse nessa nisso naquele naquela de em por
        para com sem sob sobre entre até contra desde após ante e ou mas nem que porque pois como quando onde
        enquanto embora porém logo também não sim já ainda sempre nunca jamais muito pouco mais menos tão tanto
        bem mal só apenas aqui ali lá cá assim então todo toda todos todas tudo nada nenhum nenhuma algum
        alguma alguém ninguém outro outra outros outras mesmo mesma cada quem qual quais cujo cuja ser é são era
        eram foi fui sou somos estar está estão estava estou ter tem têm tinha tenho haver há havia hei vai vou
        ir pode podem""".split(),
}
# Pronoms personnels et possessifs : ils suivent à qui l'on parle (« you » d'une
# chanson d'amour) autant que qui écrit. Retirés dans la quatrième méthode.
PRONOMS = {
    "fr": set("""je tu il elle on nous vous ils elles me te se moi toi lui leur leurs eux y en mon ma mes ton ta
        tes son sa ses notre nos votre vos""".split()),
    "en": set("""i me my mine myself you your yours yourself he him his himself she her hers herself it its
        itself we us our ours they them their theirs themselves i'm it's""".split()),
    "pt": set("""eu tu ele ela nós vós eles elas me te se lhe nos vos lhes mim ti si comigo contigo consigo meu
        minha meus minhas teu tua teus tuas seu sua seus suas nosso nossa nossos nossas vosso vossa vossos
        vossas""".split()),
}
LANGUE = "fr"


def comptes(b: pd.DataFrame) -> dict:
    """Comptes bruts par bloc : {"c3"|"mf"|"mo": (noms, matrice)}, et "n_mots".

    Lus dans la table si elle vient des caractéristiques publiées, sinon calculés sur les textes.
    """
    if "texte" not in b.columns:
        out = {}
        for p in ("c3", "mf", "mo"):
            cols = [c for c in b.columns if c.startswith(p + ":")]
            out[p] = ([c[len(p) + 1:] for c in cols], b[cols].to_numpy(np.float64))
        out["n_mots"] = b["n_mots"].to_numpy(np.float64)
        return out
    out = {}
    cv = CountVectorizer(analyzer="char", ngram_range=(3, 3), max_features=N_CHAR, dtype=np.float64)
    X = cv.fit_transform(b.texte).toarray()
    out["c3"] = (list(cv.get_feature_names_out()), X)
    cv = CountVectorizer(token_pattern=r"(?u)\b\w+\b|'", max_features=N_MOTS, dtype=np.float64)
    X = cv.fit_transform(b.texte).toarray()
    out["mf"] = (list(cv.get_feature_names_out()), X)
    voc = sorted(set(MOTS_OUTILS[LANGUE]))
    cv = CountVectorizer(token_pattern=r"(?u)\b[\w']+\b", vocabulary=voc, dtype=np.float64)
    out["mo"] = (voc, cv.fit_transform(b.texte).toarray())
    out["n_mots"] = np.array([len(t.split()) for t in b.texte], dtype=float)
    return out


def representations(b: pd.DataFrame) -> dict[str, tuple[np.ndarray, str]]:
    """Profils standardisés des blocs pour chaque mesure : (matrice, type de distance)."""
    c = comptes(b)
    out = {}
    Z = zscores(c["c3"][1])
    out["cosine_delta_car3"] = (Z / np.linalg.norm(Z, axis=1, keepdims=True), "cosinus")
    out["burrows_delta_mots"] = (zscores(c["mf"][1]), "manhattan")
    # même Delta, restreint aux mots outils : le thème (jah, love, weed...) ne compte plus
    voc, X = c["mo"]
    tot = c["n_mots"][:, None]
    for nom, garde in [("burrows_mots_outils", np.ones(len(voc), bool)),
                       ("burrows_outils_sans_pronoms", np.array([w not in PRONOMS[LANGUE] for w in voc]))]:
        Xg = X[:, garde]
        Xg = Xg[:, Xg.sum(0) > 0]
        F = Xg / tot                                     # fréquence relative au texte entier
        out[nom] = ((F - F.mean(0)) / (F.std(0) + 1e-12), "manhattan")
    return out


def distance(rep: tuple[np.ndarray, str], I, J) -> np.ndarray:
    """Distances entre les blocs I et J, calculées à la demande."""
    Z, genre = rep
    if genre == "cosinus":
        return 1 - Z[I] @ Z[J].T
    from scipy.spatial.distance import cdist
    return cdist(Z[I], Z[J], "cityblock") / Z.shape[1]


def distances(b: pd.DataFrame) -> dict[str, np.ndarray]:
    """Matrices complètes (analyses globales) ; même calcul que distance()."""
    idx = np.arange(len(b))
    return {m: distance(r, idx, idx).astype(np.float32) for m, r in representations(b).items()}


# --------------------------------------------------------------------------
# 4. Dérive temporelle, référence inter-artistes, effet normalisé
# --------------------------------------------------------------------------
def paires_intra(b, D, mask_artistes):
    rows = []
    for artiste, idx in b[mask_artistes].groupby("artist").groups.items():
        idx = np.array(sorted(idx))
        for i in range(len(idx)):
            for j in range(i + 1, len(idx)):
                a, c = idx[i], idx[j]
                rows.append((artiste, b.phase[a], b.phase[c], abs(b.annee[a] - b.annee[c]), D[a, c], a, c))
    return pd.DataFrame(rows, columns=["artist", "phase_a", "phase_b", "ecart", "d", "i", "j"])


def pente_derive(p: pd.DataFrame) -> float:
    """Pente distance ~ écart (années), effets fixes par artiste."""
    g = p.groupby("artist")
    x = p.ecart - g.ecart.transform("mean"); y = p.d - g.d.transform("mean")
    return float((x * y).sum() / (x * x).sum())


def reference_inter(b, D) -> float:
    temoins = np.where(~b.cas.values)[0]
    A = b.artist.values[temoins]; Y = b.annee.values[temoins]
    sub = D[np.ix_(temoins, temoins)]
    m = (A[:, None] != A[None, :]) & (np.abs(Y[:, None] - Y[None, :]) <= ECART_EPOQUE)
    return float(np.median(sub[np.triu(m, 1)]))


def base_meme_artiste(p_temoins: pd.DataFrame, pente: float) -> float:
    """Distance typique entre deux blocs d'un même artiste à écart nul (médiane des témoins)."""
    return float((p_temoins.d - pente * p_temoins.ecart).groupby(p_temoins.artist).mean().median())


def effet(p_artiste: pd.DataFrame, pa: str, pb: str, pente: float, echelle: float) -> dict:
    meme = p_artiste[p_artiste.phase_a == p_artiste.phase_b]
    meme = meme[meme.phase_a.isin([pa, pb])]
    trav = p_artiste[((p_artiste.phase_a == pa) & (p_artiste.phase_b == pb)) |
                     ((p_artiste.phase_a == pb) & (p_artiste.phase_b == pa))]
    if len(meme) == 0 or len(trav) == 0:
        return {}
    base = float((meme.d - pente * meme.ecart).mean())            # distance attendue à écart 0
    residu = float((trav.d - (base + pente * trav.ecart)).mean())  # au-delà de la dérive
    return {"base_meme_nom": base, "distance_traversante": float(trav.d.mean()),
            "ecart_moyen_annees": float(trav.ecart.mean()), "residu": residu,
            "echelle_0_1": residu / echelle, "n_paires_traversantes": len(trav),
            "n_paires_meme_phase": len(meme)}


def placebos(b, p_temoins, pente, echelle) -> pd.DataFrame:
    """Coupure arbitraire chez chaque témoin : au milieu de sa carrière en blocs."""
    rows = []
    for artiste, g in b[~b.cas].groupby("artist"):
        n = len(g)
        if n < 4:
            continue
        coupe = n // 2
        avant = set(g.index[g.ordre <= coupe])
        p = p_temoins[p_temoins.artist == artiste].copy()
        p["phase_a"] = np.where(p.i.isin(avant), "avant", "apres")
        p["phase_b"] = np.where(p.j.isin(avant), "avant", "apres")
        e = effet(p, "avant", "apres", pente, echelle)
        if e:
            rows.append({"artist": artiste, "n_blocs": n, **e})
    return pd.DataFrame(rows)


# --------------------------------------------------------------------------
# 5. Test d'attribution classique : l'artiste est-il retrouvé après le changement ?
# --------------------------------------------------------------------------
def rang_attribution(b, D, idx_requete, idx_reference_vraie, artiste):
    """Rang du bon artiste (profil = moyenne des distances à ses blocs de référence)
    parmi tous les témoins (profil = tous leurs blocs), pour chaque bloc requête."""
    autres = b[~b.cas & (b.artist != artiste)].groupby("artist").groups
    rangs = []
    annee_ref = b.annee[list(idx_reference_vraie)].mean()
    for q in idx_requete:
        vrai = D[q, list(idx_reference_vraie)].mean()
        concurrents = np.array([D[q, list(ix)].mean() for ix in autres.values()])
        rangs.append((1 + int((concurrents < vrai).sum()), abs(b.annee[q] - annee_ref)))
    return rangs


def main():
    global RES, FIG, CAS
    ap = argparse.ArgumentParser(); ap.add_argument("--recalculer", action="store_true")
    ap.add_argument("--corpus", choices=["fr", "fr2", "en"], default="fr")
    args = ap.parse_args()
    RES = ICI / "resultats" / args.corpus; FIG = ICI / "figures" / args.corpus
    RES.mkdir(parents=True, exist_ok=True); FIG.mkdir(parents=True, exist_ok=True)

    global LANGUE
    LANGUE = "en" if args.corpus == "en" else "fr"
    if args.corpus == "en":
        CAS = pd.read_csv(ICI / "cas_en.csv", comment="#")
        d = preparer_en(charger_en())
    else:
        d = preparer(charger_fr(args.corpus, args.recalculer))
    b = blocs(d)
    b.drop(columns="texte").to_csv(RES / "01_blocs.csv", index=False)
    vol = (b.groupby(["artist", "phase"]).agg(n_blocs=("annee", "size"), tokens=("n_tokens", "sum"),
                                              annee_min=("annee", "min"), annee_max=("annee", "max"))
           .reset_index())
    vol[vol.artist.isin(CAS.artiste)].to_csv(RES / "02_volumes_cas.csv", index=False)
    print(f"{b.artist.nunique()} artistes, {len(b)} blocs ; témoins : {b[~b.cas].artist.nunique()}")

    synth, plac_all, attrib = [], [], []
    for methode, D in distances(b).items():
        p_t = paires_intra(b, D, ~b.cas)
        pente = pente_derive(p_t)
        d_inter = reference_inter(b, D)
        d_meme = base_meme_artiste(p_t, pente)
        echelle = d_inter - d_meme
        pl = placebos(b, p_t, pente, echelle)
        # rangs d'attribution des témoins (2e moitié de carrière contre 1re moitié)
        rangs_pl = []
        for artiste, g in b[~b.cas].groupby("artist"):
            if len(g) < 4:
                continue
            coupe = len(g) // 2
            rangs_pl += rang_attribution(b, D, g.index[g.ordre > coupe], g.index[g.ordre <= coupe], artiste)
        rangs_pl = pd.DataFrame(rangs_pl, columns=["rang", "ecart"])
        pl["methode"] = methode; plac_all.append(pl)
        p_c = paires_intra(b, D, b.cas)
        for c in CAS[["artiste"]].drop_duplicates().itertuples():
            phases = list(CAS[CAS.artiste == c.artiste].sort_values("annee_debut", kind="stable").phase.drop_duplicates())
            pa_art = p_c[p_c.artist == c.artiste]
            for k in range(len(phases)):
                for l in range(k + 1, len(phases)):
                    e = effet(pa_art, phases[k], phases[l], pente, echelle)
                    if not e:
                        continue
                    pval = (1 + (pl.echelle_0_1 >= e["echelle_0_1"]).sum()) / (1 + len(pl))
                    synth.append({"methode": methode, "artiste": c.artiste, "phase_a": phases[k],
                                  "phase_b": phases[l], **e, "p_placebo": pval,
                                  "pente_derive_par_an": pente, "distance_inter_artistes": d_inter,
                                  "distance_meme_artiste": d_meme})
            # contrôle : attribution à l'intérieur d'une même phase (sans traverser le changement),
            # pour séparer l'effet du nom de la variabilité propre à l'artiste
            for ph in phases:
                g = b[(b.artist == c.artiste) & (b.phase == ph)].sort_values("annee")
                if len(g) < 4:
                    continue
                h = len(g) // 2
                r = pd.DataFrame(rang_attribution(b, D, g.index[h:], g.index[:h], c.artiste), columns=["rang", "ecart"])
                t = rangs_pl[(rangs_pl.ecart - r.ecart.mean()).abs() <= 1.5]
                attrib.append({"methode": methode, "artiste": c.artiste, "reference": ph + " (1re moitié)",
                               "requete": ph + " (2e moitié)", "n_blocs": len(r), "ecart_moyen": r.ecart.mean(),
                               "rang_median": r.rang.median(), "top1": (r.rang == 1).mean(),
                               "top5": (r.rang <= 5).mean(), "n_candidats": 1 + b[~b.cas].artist.nunique(),
                               "temoins_meme_ecart_n": len(t), "temoins_rang_median": t.rang.median(),
                               "temoins_top1": (t.rang == 1).mean(), "temoins_top5": (t.rang <= 5).mean()})
            # attribution : chaque phase après la première, référence = première phase
            ref = b.index[(b.artist == c.artiste) & (b.phase == phases[0])]
            for ph in phases[1:]:
                q = b.index[(b.artist == c.artiste) & (b.phase == ph)]
                r = pd.DataFrame(rang_attribution(b, D, q, ref, c.artiste), columns=["rang", "ecart"])
                # témoins au même écart temporel (± 1,5 an) : ce que le temps seul produirait
                t = rangs_pl[(rangs_pl.ecart - r.ecart.mean()).abs() <= 1.5]
                attrib.append({"methode": methode, "artiste": c.artiste, "reference": phases[0],
                               "requete": ph, "n_blocs": len(r), "ecart_moyen": r.ecart.mean(),
                               "rang_median": r.rang.median(), "top1": (r.rang == 1).mean(),
                               "top5": (r.rang <= 5).mean(), "n_candidats": 1 + b[~b.cas].artist.nunique(),
                               "temoins_meme_ecart_n": len(t), "temoins_rang_median": t.rang.median(),
                               "temoins_top1": (t.rang == 1).mean(), "temoins_top5": (t.rang <= 5).mean()})

    synth = pd.DataFrame(synth); plac = pd.concat(plac_all); attrib = pd.DataFrame(attrib)
    synth.to_csv(RES / "03_effet_pseudonyme.csv", index=False)
    plac.to_csv(RES / "04_placebos_temoins.csv", index=False)
    attrib.to_csv(RES / "05_attribution.csv", index=False)
    (RES / "parametres.json").write_text(json.dumps(
        {"T_MIN": T_MIN, "N_CHAR": N_CHAR, "N_MOTS": N_MOTS, "ECART_EPOQUE": ECART_EPOQUE,
         "n_artistes_temoins": int(b[~b.cas].artist.nunique()), "n_blocs": int(len(b))}, indent=1))

    pd.set_option("display.width", 200)
    cols = ["methode", "artiste", "phase_a", "phase_b", "ecart_moyen_annees", "residu", "echelle_0_1", "p_placebo"]
    print(synth[cols].round(3).to_string(index=False))
    print(plac.groupby("methode").echelle_0_1.describe(percentiles=[.5, .9, .95]).round(3).to_string())
    print(attrib.round(2).to_string(index=False))
    figure(synth, plac)


def figure(synth, plac):
    """Un point par comparaison, coloré par type ; bande grise = 5-95 % des coupures arbitraires."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    types = CAS.drop_duplicates("phase").set_index("phase")["type"].astype(str).str[-1].astype(int)
    s = synth.copy()
    s["type"] = [max(types[a], types[b]) for a, b in zip(s.phase_a, s.phase_b)]
    s["etiquette"] = s.phase_a + " → " + s.phase_b
    ordre = s.drop_duplicates("etiquette").sort_values(["type", "artiste"]).etiquette.tolist()[::-1]
    couleurs = {1: "#7a8699", 2: "#d9822b", 3: "#2b6cb0"}
    noms_types = {1: "1 · nom seul", 2: "2 · persona successive", 3: "3 · hétéronyme simultané"}
    methodes = list(s.methode.unique())
    fig, axes = plt.subplots(1, len(methodes), figsize=(5.2 * len(methodes), 0.32 * len(ordre) + 1.6), sharey=True)
    for ax, m in zip(np.atleast_1d(axes), methodes):
        pl = plac[plac.methode == m].echelle_0_1
        ax.axvspan(pl.quantile(.05), pl.quantile(.95), color="#e6e8ec", lw=0, label="coupures arbitraires (5–95 %)")
        ax.axvline(0, color="black", lw=.8); ax.axvline(1, color="black", lw=.8, ls="--")
        x = s[s.methode == m].set_index("etiquette")
        for t in [1, 2, 3]:
            xt = x[x.type == t]
            if len(xt):
                ax.scatter(xt.echelle_0_1, [ordre.index(e) for e in xt.index], color=couleurs[t], s=36,
                           zorder=3, label=noms_types[t])
                for e, r in xt.iterrows():
                    if r.p_placebo <= .05:
                        ax.annotate(f"p={r.p_placebo:.3f}", (r.echelle_0_1, ordre.index(e)), xytext=(5, 3),
                                    textcoords="offset points", fontsize=7)
        ax.set_yticks(range(len(ordre))); ax.set_yticklabels(ordre, fontsize=8)
        ax.set_title(m.replace("_", " ")); ax.set_xlabel("0 = même artiste, même époque · 1 = autre artiste")
        ax.grid(axis="y", color="#f0f0f0")
    np.atleast_1d(axes)[0].legend(fontsize=7, frameon=False, loc="lower left")
    fig.suptitle("Effet d'un changement de nom ou de persona, au-delà de la dérive temporelle")
    fig.tight_layout(); fig.savefig(FIG / "01_effet_pseudonyme.png", dpi=160)


if __name__ == "__main__":
    main()
