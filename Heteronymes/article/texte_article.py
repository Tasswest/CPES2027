"""Texte de l'article, sous forme de blocs communs aux versions LaTeX et Word.

Troisième version (4 décembre 2026), après la seconde relecture : structure autour de Ziak,
expérience Ziak / web7, attribution à 100 tirages, sensibilité aux blocs et aux marges.
Tous les chiffres sont lus dans Heteronymes/resultats/ au moment de la génération.
"""
from pathlib import Path

import numpy as np
import pandas as pd

RES = Path(__file__).resolve().parent.parent / "resultats"


def _num(x, d=2):
    return f"{x:.{d}f}".replace(".", ",").replace("-", "−")


def _pct(x):
    return f"{100 * x:.0f} %"


def _p(x):
    return "< 0,001" if x < 0.001 else _num(x, 3)


# ------------------------------------------------------------------ chiffres
ATT = {c: pd.read_csv(RES / c / "08_attribution_par_chanson.csv").set_index(["mode", "k_chansons"])
       for c in ["fr", "en", "fr2"]}


def att(c, mode, k, col="top1"):
    return ATT[c].loc[(mode, k), col]


ROB = {c: pd.read_csv(RES / c / "09_robustesse.csv") for c in ["fr", "en", "fr2"]}
DEL = ROB["en"].query("phase_b == 'Deltron 3030'").iloc[0]
SNOOP = ROB["en"].query("phase_a == 'Snoop Doggy Dogg'").iloc[0]
OCT = ROB["en"].query("phase_b == 'Dr. Octagon'").iloc[0]
DOO = ROB["en"].query("phase_b == 'Dr. Dooom'").iloc[0]
RET = ROB["en"].query("phase_b == 'Snoop Dogg (retour)'").iloc[0]


def sens(c, comp, t):
    f = RES / c / ("09_robustesse.csv" if t == 1500 else f"09_robustesse_T{t}.csv")
    r = pd.read_csv(f)
    return r[(r.phase_a + " → " + r.phase_b) == comp].iloc[0]


DEL_750 = sens("en", "Del the Funky Homosapien → Deltron 3030", 750)
DEL_3000 = sens("en", "Del the Funky Homosapien → Deltron 3030", 3000)
OCT_3000 = sens("en", "Kool Keith → Dr. Octagon", 3000)
DOO_750 = sens("en", "Kool Keith → Dr. Dooom", 750)
RET_750 = sens("en", "Snoop Lion → Snoop Dogg (retour)", 750)
DEL_DERIVES = [DEL.effet, DEL.derive_log, DEL.derive_propre_artiste, DEL.sans_correction]
AUD = {c: pd.read_csv(RES / c / "10_audit_inference.csv") for c in ["fr", "en"]}
AUD_EN = AUD["en"].set_index("phase_b")
COR = {c: pd.read_csv(RES / c / "10_correlations_mesures.csv", index_col=[0, 1]) for c in ["fr", "en"]}
COR_CAR_PRIN = [COR[c].loc[("cosine_delta_car3", "burrows_outils_sans_pronoms"), "mediane"] for c in ["fr", "en"]]
COR_OUTILS = [COR[c].loc[("burrows_mots_outils", "burrows_outils_sans_pronoms"), "mediane"] for c in ["fr", "en"]]
DTR = pd.read_csv(RES / "en" / "12_deltron_detail.csv").set_index("comparaison").effet
DTR_ATT = pd.read_csv(RES / "en" / "12_deltron_attribution.csv")
PSEUDO = pd.read_csv(RES / "en" / "11_pseudo_heteronymes.csv")
PARA = pd.read_csv(RES / "parametres_effet.csv")
PR = {c: PARA[(PARA.corpus == c) & (PARA.mesure == "burrows_outils_sans_pronoms")].iloc[0] for c in ["fr", "en"]}

ZW = RES / "ziak_web7"
Z_RANG = pd.read_csv(ZW / "02_rang_galerie.csv").set_index("mesure")
Z_STAB = pd.read_csv(ZW / "03_stabilite_rang.csv", index_col=0).iloc[:, 0]
Z_CAL = pd.read_csv(ZW / "04_calibration.csv").set_index("mesure")
Z_CTRL = pd.read_csv(ZW / "06_controles.csv")
Z_PER = pd.read_csv(ZW / "07_par_periode.csv")
M = "burrows_outils_sans_pronoms"
LR = Z_CAL.rapport_vraisemblance
POS = Z_CTRL[Z_CTRL.controle.str.startswith("changement")]
PER_M = Z_PER[Z_PER.mesure == M]
EHX_CAR = Z_PER[Z_PER.periode.str.contains("2024") & (Z_PER.mesure == "cosine_delta_car3")].iloc[0]
Z_INC = pd.read_csv(ZW / "08_incertitude_rapport.csv", index_col=0).iloc[:, 0]
Z_VAL = pd.read_csv(ZW / "09_validation_par_artiste.csv")
Z_SOUS = pd.read_csv(ZW / "10_sous_ensembles_ziak.csv")
Z_SOUS_TIR = Z_SOUS[~Z_SOUS.tirage.isin(["0", "18 blocs"])].astype({"LR": float, "effet_web7": float, "rang_web7": int})
Z_18 = Z_SOUS[Z_SOUS.tirage == "18 blocs"].iloc[0]
Z_H3 = pd.read_csv(ZW / "11_reperes_H3.csv")
DINOS = Z_H3[Z_H3.changement.str.startswith("Dinos")].iloc[0]

# Pessoa (poèmes, blocs de 1 000 mots, 6 blocs ; sensibilité : 750 mots, 4 blocs)
PE, PE2 = "T1000_K6", "T750_K4"


def _pe(cfg):
    e = pd.read_csv(RES / "pessoa" / f"02_effets_calibration_{cfg}.csv")
    return e[(e.mesure == M) & (e.perimetre == "tous les témoins")].set_index("comparaison")


PES = {c: _pe(c) for c in (PE, PE2)}
PES_REC = {c: pd.read_csv(RES / "pessoa" / f"05_recueils_{c}.csv")[f"effet_{M}"] for c in (PE, PE2)}
PES_VOL = pd.read_csv(RES / "pessoa" / f"01_volumes_{PE}.csv")
PES_N_TEMOINS = PES_VOL[PES_VOL.artist != "Fernando Pessoa"].artist.nunique()
PES_HET = ["Caeiro / Reis", "Caeiro / Campos", "Reis / Campos"]

# Gary / Ajar (romans, blocs de 2 000 mots, 10 blocs ; sensibilité : 1 000, 4 000 mots, 6 blocs)
AJ, AJ_CFG = "T2000_K10", ["T1000_K10", "T2000_K10", "T2000_K6", "T4000_K6"]


def _aj(cfg):
    d = pd.read_csv(RES / "ajar" / f"02_effets_paires_{cfg}.csv")
    d.index = d.livre_a + "/" + d.livre_b
    return d


AJS = {c: _aj(c) for c in AJ_CFG}
AJ_ATT = {c: pd.read_csv(RES / "ajar" / f"05_attribution_{c}.csv").query("mesure == @M") for c in AJ_CFG}
AJ_PREP = pd.read_json(Path(__file__).resolve().parent.parent / "ajar" / "preparation.json")


def aj(paire, cfg=AJ):
    return AJS[cfg].loc[paire, M]


def aj_rng(paire):
    v = [aj(paire, c) for c in AJ_CFG]
    return f"{_num(min(v))} à {_num(max(v))}"


def aj_cat(cat, f, cfg=AJ):
    d = AJS[cfg]
    return f(d[d.categorie == cat][M])


def aj_temoin_min(livre, cfg=AJ):
    d = AJS[cfg]
    return d[(d.categorie == "Gary ou Ajar / témoin") & d.index.str.contains(livre)][M].min()


def aj_part(livre_ou_voix, cible, variante, col="livre"):
    v = []
    for c in AJ_CFG:
        a = AJ_ATT[c]
        a = a[(a.variante == variante) & (a[col] == livre_ou_voix)]
        v.append((a.plus_proche == cible).mean())
    return min(v), max(v)


def _tableau_litteraire():
    rows = [["**Pessoa (poèmes)**", "", ""]]
    for comp, lib in [("Pessoa / Campos", "Pessoa / Campos"), ("Pessoa / Caeiro", "Pessoa / Caeiro"),
                      ("Pessoa / Reis", "Pessoa / Reis")]:
        rows.append([lib, _num(PES[PE].loc[comp, "effet"]), _num(PES[PE2].loc[comp, "effet"])])
    het = [PES[c].loc[PES_HET, "effet"] for c in (PE, PE2)]
    rows.append(["Entre deux hétéronymes", f"{_num(het[0].min())} à {_num(het[0].max())}",
                 f"{_num(het[1].min())} à {_num(het[1].max())}"])
    rows.append(["Même poète, deux recueils (témoins)", f"{_num(PES_REC[PE].min())} à {_num(PES_REC[PE].max())}",
                 f"{_num(PES_REC[PE2].min())} à {_num(PES_REC[PE2].max())}"])
    md = [PES[c].mediane_auteurs_differents.median() for c in (PE, PE2)]
    rows.append(["Deux poètes différents (médiane)", _num(md[0]), _num(md[1])])
    rng = lambda f: (lambda v: f"{_num(min(v))} à {_num(max(v))}")([f(c) for c in AJ_CFG])
    rows += [
        ["**Gary et Ajar (romans)**", "", ""],
        ["Ajar / Ajar", _num(aj("Vie/Salomon")), aj_rng("Vie/Salomon")],
        ["Gary / Gary", _num(aj("Clair/Cerfs")), aj_rng("Clair/Cerfs")],
        ["Clair de femme / L'Angoisse du roi Salomon", _num(aj("Clair/Salomon")), aj_rng("Clair/Salomon")],
        ["Les Cerfs-volants / L'Angoisse du roi Salomon", _num(aj("Cerfs/Salomon")), aj_rng("Cerfs/Salomon")],
        ["Clair de femme / La Vie devant soi", _num(aj("Clair/Vie")), aj_rng("Clair/Vie")],
        ["Les Cerfs-volants / La Vie devant soi", _num(aj("Cerfs/Vie")), aj_rng("Cerfs/Vie")],
        ["Tournier / Tournier (deux romans)", _num(aj("Aulnes/Gaspard")), aj_rng("Aulnes/Gaspard")],
        ["Deux témoins différents (médiane)", _num(aj_cat("témoins différents", np.median)),
         rng(lambda c: aj_cat("témoins différents", np.median, c))],
        ["Roman d'Ajar / témoin le plus proche", f"{_num(aj_temoin_min('Salomon'))} et {_num(aj_temoin_min('Vie'))}",
         rng(lambda c: aj_temoin_min("Salomon", c))[:4] + " à " + rng(lambda c: aj_temoin_min("Vie", c))[-4:]],
    ]
    return rows


TABLEAU_LITT = _tableau_litteraire()


def _pct1(x):
    return f"{100 * x:.1f} %".replace(".", ",")


def _liste(noms):
    noms = list(noms)
    return noms[0] if len(noms) == 1 else ", ".join(noms[:-1]) + " et " + noms[-1]


SL = ROB["en"].query("phase_b == 'Snoop Lion'").iloc[0]
_r = pd.concat([ROB["fr"], ROB["en"]])
EQ075 = [x.phase_b for _, x in _r.iterrows() if x["p_tost_0.75"] < 0.05 and not x["p_tost_0.5"] < 0.05]


def _nonconf():
    lignes = []
    for c in ["fr", "en"]:
        for _, x in NONCONF[c].iterrows():
            comp = f"{x.phase_a} → {x.phase_b}"
            autres = []
            for t in (750, 3000):
                try:
                    y = sens(c, comp, t)
                    autres.append(f"{_num(y.p_holm_maxT, 3)} à " + f"{t:,}".replace(",", " ") + " mots")
                except IndexError:
                    pass
            nom = x.phase_b if x["mode"] == "simultane" else comp
            lignes.append(f"{nom} (p max-T {_num(x.p_maxT, 3)}, p de Holm {_num(x.p_holm_maxT, 3)} ; "
                          + ", ".join(autres) + ")")
    if not lignes:
        return "Aucune autre comparaison n'approche du seuil."
    perdus = []
    for c in ["fr", "en"]:
        av = ROB_AVEC[c]
        av = av[(av.p_holm_maxT >= 0.05) & (av.p_maxT < 0.01)]
        for _, x in av.iterrows():
            if not ((NONCONF[c].phase_a == x.phase_a) & (NONCONF[c].phase_b == x.phase_b)).any() and \
                    not ((SIG[c].phase_a == x.phase_a) & (SIG[c].phase_b == x.phase_b)).any():
                y = ROB[c][(ROB[c].phase_a == x.phase_a) & (ROB[c].phase_b == x.phase_b)].iloc[0]
                perdus.append(f"{x.phase_b} (p max-T {_num(x.p_maxT, 3)} avant le filtre, {_num(y.p_maxT, 3)} après)")
    fin = ""
    if perdus:
        fin = (" Après le retrait des quasi-doublons, " + _liste(perdus)
               + (" n'est plus un signal." if len(perdus) == 1 else " ne sont plus des signaux."))
    n = {1: "Une comparaison a", 2: "Deux comparaisons ont", 3: "Trois comparaisons ont"}.get(len(lignes), f"{len(lignes)} comparaisons ont")
    return (n + " une valeur p max-T inférieure à 0,01 sans correction, mais pas après correction de Holm : "
            + " ; ".join(lignes) + ". Selon la taille des blocs, ces signaux franchissent ou non le seuil ; nous ne "
            "les tenons pas pour des résultats." + fin)


def _note_premier_mot():
    if DTR_MOTS.mot.iloc[0] == "may":
        return " : il vient surtout du refrain d'une seule chanson, « Upgrade »"
    return ""

# Quasi-doublons retirés, nombre de blocs (caractéristiques publiées), résultats avant le filtre
import json as _json
_QD = _json.loads((RES / "quasi_doublons.json").read_text())
QD = {"fr": f"{_QD['fr']['retirees']}", "fr_total": f"{_QD['fr']['chansons']:,}".replace(",", " "),
      "en": f"{_QD['en']['retirees']}", "en_total": f"{_QD['en']['chansons']:,}".replace(",", " ")}
_META = _json.loads((RES.parent / "caracteristiques" / "metadonnees.json").read_text())["fichiers"]
N_BLOCS = {c: f"{_META[f'blocs_{c}_T1500.parquet']['blocs']:,}".replace(",", " ") for c in ["fr", "fr2", "en"]}
ROB_AVEC = {c: pd.read_csv(RES / c / "09_robustesse_avec_quasi_doublons.csv") for c in ["fr", "en"]}
DEL_AVEC = ROB_AVEC["en"].query("phase_b == 'Deltron 3030'").iloc[0]
SIG = {c: ROB[c][ROB[c].p_holm_maxT < 0.05] for c in ["fr", "en"]}
NONCONF = {c: ROB[c][(ROB[c].p_holm_maxT >= 0.05) & (ROB[c].p_maxT < 0.01)] for c in ["fr", "en"]}
SIG_AVEC = {c: ROB_AVEC[c][ROB_AVEC[c].p_holm_maxT < 0.05] for c in ["fr", "en"]}

# Deltron : mots qui portent l'écart (deltron_mots.py)
DTR_MOTS = pd.read_csv(RES / "en" / "13_deltron_mots_outils.csv")
DTR_CAT = pd.read_csv(RES / "en" / "13_deltron_categories.csv", index_col=0).part_effet
DTR_MF = pd.read_csv(RES / "en" / "13_deltron_mots_frequents.csv")


def _mots(sens, n=5):
    t = DTR_MOTS[DTR_MOTS.plus_frequent_chez == sens].head(n)
    return ", ".join(f"« {w} »" for w in t.mot)


TABLEAU_MOTS = [[r.mot, r.categorie, r.plus_frequent_chez, _num(r.ecart_z), _pct(r.part_effet)]
                for r in DTR_MOTS.head(15).itertuples()]
CREDITS = [["Deltron 3030 (2000, 2013)", "Del + Dan the Automator (producteur), Kid Koala en 2013 ; Del crédité « lyricist »", "paroles de Del"],
           ["Dr. Octagon (1996, 2018)", "Kool Keith + Dan the Automator (producteur)", "paroles de Kool Keith"],
           ["WZRD (2012)", "Kid Cudi + Dot da Genius, son producteur habituel", "même équipe qu'en solo"],
           ["Snoop Lion (2013)", "5 à 14 auteurs par titre, dont Diplo, A. Rechtshaid, Angela Hunte ; un titre de Diane Warren seule", "écriture collective"],
           ["mgk (2020)", "Nick Long et Travis Barker sur presque tous les titres ; équipe différente en 2019", "nouvelle équipe"],
           ["Peter Punk (2010)", "aucun crédit publié trouvé", "inconnu"],
           ["Viktor Vaughn (2003)", "MF DOOM + ses producteurs", "même schéma, sans effet"]]


def _diff(x):
    return "oui" if x.p_holm_maxT < 0.05 else ("non confirmé" if x.p_maxT < 0.01 else "non")


def _equiv(x):
    return "–" if pd.isna(x["p_tost_0.5"]) else ("oui" if x["p_tost_0.5"] < 0.05 else "non")


def _tableau_complet():
    lignes = []
    for c, suffixe in [("fr", " (fr)"), ("en", "")]:
        for _, x in ROB[c].iterrows():
            sep = " / " if x["mode"] == "simultane" else " → "
            ic95 = f"[{_num(x.ic95_bas)} ; {_num(x.ic95_haut)}]" if pd.notna(x.ic95_bas) else "–"
            ic90 = f"[{_num(x.ic90_bas)} ; {_num(x.ic90_haut)}]" if pd.notna(x.ic90_bas) else "–"
            lignes.append((x.type, [f"{x.phase_a}{sep}{x.phase_b}{suffixe}", f"{x.n_blocs_a}/{x.n_blocs_b}",
                                    _num(x.effet), ic95, ic90, _num(x.seuil95_placebos), _p(x.p_maxT),
                                    _p(x.p_holm_maxT), _diff(x), _equiv(x)]))
    lignes.sort(key=lambda t: t[0])
    return [l for _, l in lignes]


def _synthese():
    """Trois décisions séparées : test de différence, test d'équivalence, quantité de données."""
    r = pd.concat([ROB["fr"], ROB["en"]], ignore_index=True)
    r["diff"] = [_diff(x) for _, x in r.iterrows()]
    r["equiv"] = [_equiv(x) for _, x in r.iterrows()]
    r["donnees"] = np.where((r.n_blocs_a < 3) | (r.n_blocs_b < 3), "< 3 blocs", "suffisantes")
    r["nom"] = [x.phase_b if x["mode"] == "simultane" else f"{x.phase_a} → {x.phase_b}" for _, x in r.iterrows()]
    ordre = {"oui": 0, "non confirmé": 1, "non": 2}
    out = []
    for (dn, df_, eq), g in sorted(r.groupby(["donnees", "diff", "equiv"]),
                                   key=lambda t: (t[0][0] != "suffisantes", ordre[t[0][1]], t[0][2])):
        out.append([df_, eq, dn, str(len(g)), ", ".join(sorted(g.nom))])
    return out


TABLEAU_COMPLET = _tableau_complet()
SYNTHESE = _synthese()

TITRE = "Changer de nom, changer de plume ?"
SOUS_TITRE = "Mesurer l'hétéronymie dans le rap, de Pessoa et Ajar à Deltron 3030 et Ziak"
ENTETE = ""
DATE = "Manuscrit de recherche exploratoire  •  septième version, décembre 2026"

RESUME = (
    "Un auteur qui s'invente un autre nom invente-t-il aussi une autre écriture ? La question, posée par les "
    "hétéronymes de Fernando Pessoa et par l'Émile Ajar de Romain Gary, n'a été étudiée en stylométrie que sur "
    "quelques auteurs canoniques, sans mesure de ce qu'est un écart « normal ». Le rap, où les changements de nom et "
    "les personas sont fréquents et datés, permet de la poser à grande échelle. Nous définissons l'autonomie "
    "stylistique d'une persona comme un écart à son auteur supérieur à la variation ordinaire d'un auteur, et la "
    f"mesurons sur deux corpus (français : 305 artistes témoins, {N_BLOCS['fr']} blocs de textes ; américain : 150 "
    f"témoins, {N_BLOCS['en']} blocs) : dix-huit changements de nom ou de persona sont comparés à des milliers de "
    "placebos de même structure pris chez les témoins, avec un Delta de Burrows sur les mots outils corrigé de la "
    f"dérive temporelle. Une chanson seule désigne son auteur au premier rang dans {_pct(att('fr', 'chronologique', 1))} "
    f"à {_pct(att('en', 'meme_periode', 1))} des cas seulement. Aucun simple changement de nom ne produit d'écart "
    "détectable, sans que l'absence d'écart soit établie sauf dans un cas. Un seul personnage s'écarte nettement : "
    "Deltron 3030, de Del the Funky Homosapien, de façon stable sur deux albums et surtout par des mots "
    "grammaticaux, sans qu'on puisse séparer l'effet du personnage de celui de son projet narratif. Une adaptation "
    "descriptive du protocole à Pessoa et à Gary retrouve des hétéronymes qui s'écartent de leur auteur sans s'en "
    "détacher. Appliquée au rappeur masqué Ziak, dont les textes seraient écrits par web7, la méthode favorise "
    f"faiblement deux auteurs différents (rapport de vraisemblance {_num(LR[M])}), mais l'indice s'inverse pour "
    f"{_pct((Z_SOUS_TIR.LR > 1).mean())} des choix de blocs. Les analyses sont exploratoires."
)
NOTE_IA = ("**Note sur l'usage de l'intelligence artificielle.** Cette étude a été réalisée avec l'aide de Claude "
           "(Anthropic), un assistant d'intelligence artificielle utilisé dans l'outil Claude Code. Les auteurs ont "
           "choisi la question, les cas étudiés et les corpus, et ont orienté et validé chaque étape. L'assistant a "
           "écrit la plus grande partie du code d'analyse, exécuté les calculs et proposé une première rédaction du "
           "texte, que les auteurs ont relue, corrigée, retravaillée et réorganisée. Tous les chiffres de l'article "
           "sont produits par le code publié dans le dépôt du projet, et peuvent donc être vérifiés.")
MOTS_CLES = ("Mots clés : hétéronymie ; pseudonymes ; stylométrie ; rap français ; Pessoa ; Émile Ajar ; "
             "attribution d'auteur ; tests de permutation.")

# Blocs : ("h", titre) · ("p", texte, ** pour le gras) · ("table", entêtes, lignes, note[, spec LaTeX])
#         · ("fig", chemin, légende) · ("encadre", titre, éléments) · ("annexe", titre) · ("refs", liste)
BLOCS = [
    ("h", "Introduction"),
    ("h2", "Le cas Ziak"),
    ("p", "En 2020, un rappeur cagoulé apparaît dans la drill française, un sous-genre du rap venu de Chicago et de "
          "Londres, au débit sec et aux thèmes de rue. Il s'appelle Ziak, vient d'Évry, dans l'Essonne, et ne dit rien "
          "de son identité. Son premier album, Akimbo (2021), est certifié disque d'or ; suivent Chrome (2023) et "
          "Essonne History X (2025). Dès ses débuts, son écriture paraît déjà sûre d'elle. En avril 2023, la presse "
          "relaie une théorie d'internautes : web7, rappeur actif depuis le milieu des années 2010 sous le nom de "
          "7 Jaws, écrirait ses textes (Génération, 2023). Interrogé, web7 a refusé d'en parler ; rien, à notre "
          "connaissance, ne l'établit."),
    ("h2", "Une question ancienne"),
    ("p", "Derrière l'anecdote se trouve une question ancienne : un nom nouveau s'accompagne-t-il d'une écriture "
          "nouvelle ? La littérature en offre deux cas célèbres. Fernando Pessoa a écrit sous les noms de poètes "
          "inventés, ses hétéronymes ; Romain Gary a obtenu un second prix Goncourt sous le nom d'Émile Ajar sans que "
          "personne ne le reconnaisse. Ziak pose la question inverse : non pas un auteur qui se cache sous un autre "
          "nom, mais un nom qui cache peut-être un autre auteur."),
    ("p", "La stylométrie, qui mesure le style par la fréquence des mots et des suites de caractères, a commencé à "
          "étudier ces cas (Tirvengadum, 1998 ; Skorinkin et Orekhov, 2023). Mais elle a surtout comparé quelques "
          "œuvres entre elles, sans savoir de combien un auteur s'écarte ordinairement de lui-même, ni de combien deux "
          "auteurs diffèrent. Sans cette référence, un écart ne dit rien : un roman peut s'éloigner d'un autre parce "
          "que son auteur a changé de nom, de sujet, de narrateur ou simplement d'époque. Le rap offre cette "
          "référence. Les changements de nom et les personas y sont fréquents et datés, et de grands corpus permettent "
          "de comparer chaque cas à des centaines d'artistes qui n'ont pas changé de nom."),
    ("h2", "Contributions"),
    ("p", "Cet article examine dans quelle mesure l'adoption d'un nouveau nom ou d'une persona "
          "s'accompagne d'une transformation stylistique mesurable. Son apport tient en trois points. Sur le plan théorique, "
          "nous distinguons le nom, la fiction biographique, la simultanéité et l'identité de l'auteur, et nous "
          "définissons l'autonomie stylistique d'une persona comme un écart à son auteur plus grand que la "
          "variation ordinaire d'un auteur, mesuré sur une échelle où 0 désigne un même auteur et 1 deux auteurs "
          "différents. Sur le plan méthodologique, nous proposons un protocole qui corrige l'évolution d'un style avec le "
          "temps et compare chaque cas à des milliers de découpages placebo de carrières d'artistes témoins. "
          "Sur le plan empirique, nous montrons, sur dix-huit changements de nom ou de persona du rap français et "
          "américain, que les changements de nom ne produisent pas d'écart détectable, et qu'un seul personnage, Deltron 3030, "
          "dépasse nettement la variation ordinaire. Nous examinons ensuite la portée de cette approche pour Pessoa et "
          "Gary, puis ses limites dans le cas Ziak, où l'auteur est inconnu. L'objectif n'est pas de tenir toute "
          "différence de style pour la preuve d'une nouvelle identité d'écriture, mais de déterminer quand une "
          "différence excède ce que l'on observe chez un même auteur."),
    ("h2", "Plan de l'article"),
    ("p", "La section 2 définit les notions et présente les cas littéraires et les travaux antérieurs. Les "
          "sections 3 et 4 décrivent les corpus et la méthode. La section 5 donne les résultats sur le rap, la "
          "section 6 les étend à Pessoa et Gary, la section 7 les applique à Ziak. La section 8 discute ce que ces "
          "mesures permettent, et ne permettent pas, de conclure sur l'hétéronymie."),

    ("h", "Cadre théorique et travaux antérieurs"),
    ("h2", "Pseudonyme, persona, hétéronyme"),
    ("p", "Les mots « pseudonyme », « persona » et « hétéronyme » mêlent plusieurs dimensions que nous séparons (tableau 1). "
          "Un pseudonyme est un autre nom, sans autre changement annoncé : Maître Gims devient Gims. Une "
          "persona ajoute un personnage, une image, parfois un genre musical : Snoop Dogg devient Snoop Lion le "
          "temps d'un album de reggae. Un hétéronyme, au sens de Pessoa, est un auteur fictif doté d'une "
          "biographie et d'une poétique propres, qui écrit en parallèle de son créateur : Caeiro, Reis et Campos chez "
          "Pessoa, et dans le rap Deltron 3030, soldat rebelle de l'an 3030 incarné par Del the Funky Homosapien. La "
          "plume prêtée, enfin, est un nom derrière lequel écrirait un autre auteur. La transformation du style "
          "ne figure pas parmi ces critères : c'est ce que nous mesurons. Snoop Lion et Deltron 3030 ne sont donc pas "
          "équivalents : le premier change d'identité publique et de genre musical, le second construit un "
          "personnage dans un univers de fiction, mené en parallèle du nom habituel."),
    ("table", ["Situation", "Nom nouveau", "Personnage fictif", "Simultané", "Auteur caché", "Exemples"],
     [["Pseudonyme", "oui", "non", "non", "non", "Gims, Dinos, Common"],
      ["Persona successive", "oui", "en partie", "non", "non", "Disiz Peter Punk, Snoop Lion, mgk"],
      ["Persona ou hétéronyme simultané", "oui", "oui", "oui", "non", "Viktor Vaughn, Dr. Octagon, Deltron 3030 ; Caeiro, Reis, Campos"],
      ["Pseudonyme secret", "oui", "en partie", "oui", "oui (temporairement)", "Émile Ajar"],
      ["Plume prêtée", "non", "non", "–", "oui (supposé)", "Ziak / web7 (hypothèse)"]],
     "Tableau 1. Les dimensions de l'hétéronymie. La transformation stylistique n'est pas un critère de "
     "définition : c'est le résultat que l'étude mesure.",
     "@{}>{\\raggedright\\arraybackslash}p{3.2cm}cccc>{\\raggedright\\arraybackslash}X@{}"),
    ("h2", "Deux hétéronymies littéraires : Pessoa et Ajar"),
    ("p", "Fernando Pessoa (1888-1935), poète de Lisbonne qui publia peu de son vivant, a écrit sous plusieurs noms. "
          "Il ne s'agit pas de pseudonymes mais d'hétéronymes : des poètes inventés, dotés d'une biographie, d'une "
          "pensée et d'une manière propres. Alberto Caeiro, présenté comme le « maître » des autres, écrit en vers "
          "libres simples sur la nature ; Ricardo Reis, médecin nourri de culture latine, compose des odes à la "
          "manière d'Horace ; Álvaro de Campos, ingénieur naval, écrit de longs poèmes exaltés sur la modernité. Ce "
          "que Pessoa signe de son propre nom forme l'orthonyme. En janvier 1935, dans une lettre à Adolfo Casais "
          "Monteiro, il raconte la naissance de ces poètes comme celle de personnes distinctes de lui."),
    ("p", "Romain Gary (1914-1980), né Roman Kacew à Vilnius, aviateur de la France libre puis diplomate, reçoit le "
          "prix Goncourt en 1956 pour Les Racines du ciel. En 1974 paraît Gros-Câlin, premier roman d'un inconnu, "
          "Émile Ajar, qu'un parent de Gary, Paul Pavlowitch, incarne auprès de la presse. En 1975, La Vie devant soi, "
          "où Momo, un jeune garçon de Belleville, raconte sa vie auprès de Madame Rosa, reçoit le Goncourt, un prix "
          "qu'un auteur ne peut recevoir qu'une fois : Gary l'obtient donc deux fois. Ajar publie encore Pseudo (1976) "
          "et L'Angoisse du roi Salomon (1979). La supercherie n'est révélée qu'après la mort de Gary, par un texte "
          "posthume (Gary, 1981). Ajar n'est pas un hétéronyme au sens de Pessoa, puisqu'il est caché ; mais il en a "
          "les traits : une voix propre, menée en parallèle des livres signés Gary."),
    ("h2", "Ce que la stylométrie a montré"),
    ("p", "Comparant les mots les plus fréquents de deux romans de Gary et de "
          "deux romans d'Ajar, Tirvengadum (1998) conclut que Gary a adopté une autre « empreinte » pour La Vie devant "
          "soi. Skorinkin et Orekhov (2023) montrent que trois hétéronymes de Pessoa, et Ajar, présentent une "
          "« autonomie stylométrique » face au Delta de Burrows, alors que les autres pseudonymes de Gary n'en ont "
          "aucune ; ils proposent un continuum entre le pseudonyme de pure forme et la sous-personnalité littéraire. "
          "Plus largement, l'attribution d'auteur (Stamatatos, 2009) devient fragile sur des textes courts "
          "(Eder, 2015) et quand le thème ou le genre diffère entre les textes comparés (Stamatatos, 2013 ; Sapkota "
          "et al., 2014). La vérification d'auteur se demande si deux ensembles de textes ont le même auteur, sans "
          "liste fermée de candidats (Koppel et Winter, 2014), et la stylométrie adversariale montre qu'un auteur "
          "peut masquer délibérément son style (Brennan et al., 2012)."),
    ("h2", "Une définition opérationnelle"),
    ("p", "Ces travaux mesurent des écarts sans référence : un écart de Delta entre "
          "Gary et Ajar est-il grand ? Nous appelons autonomie stylistique d'une persona le fait que ses textes "
          "s'écartent de ceux de son auteur, à la même époque, plus que ne le font deux ensembles de textes d'un même "
          "auteur découpés de la même façon, c'est-à-dire au-delà de placebos de même structure. Cette définition ne "
          "dit pas pourquoi l'écart existe : un personnage, un thème, un genre musical ou un narrateur peuvent le "
          "produire. La section 8 revient sur cette question, qui est sans doute la plus importante."),

    ("h", "Corpus et préparation des données"),
    ("h2", "Corpus de rap"),
    ("p", "Le corpus français est le corpus strict du projet, issu des archives LRFAF (regicid, s. d.) et "
          "Genius. Les featurings y sont traités de deux façons : l'option 1 retire tout titre avec un invité "
          "identifié ; l'option 2 garde ces titres mais en retire les couplets des invités. Les deux options "
          "concordent ; sauf mention, les chiffres sont ceux de l'option 1. Les notices éditoriales de Genius sont "
          "retirées, les noms et alias des artistes masqués, les élisions et la négation normalisées. Les refrains "
          "sont gardés tels qu'ils sont transcrits. Quatre artistes y ont changé de nom avec assez de textes de part "
          "et d'autre : Gims, Dinos, Ateyaba (ex-Joke) et Disiz."),
    ("p", "Le corpus américain provient d'un jeu de données publié, dérivé de Genius (theelderemo, 2026). "
          "Nous en gardons le rap et les pages des cas. Cette version a perdu les crédits d'invités : les featurings "
          "n'ont pas pu être exclus. Les balises de section sont retirées, le texte mis en minuscules et la "
          "ponctuation supprimée ; les titres de remix, de versions live, d'interludes et d'interviews sont écartés. "
          "Une persona y correspond à sa propre page Genius (Viktor Vaughn, Dr. Octagon, Snoop Lion…), sauf Bobby "
          "Digital, K.Dot, Common Sense, Snoop Doggy Dogg et mgk, repérés par les années de sortie. Les témoins sont "
          "les pages solo les plus fournies, hors groupes et personas connues. Le tableau 2 présente les cas."),
    ("table", ["Artiste", "Noms ou personas étudiés", "En bref"],
     [["Gims (fr)", "Maître Gims → Gims (2019)", "ex-membre de Sexion d'Assaut, devenu chanteur pop"],
      ["Dinos (fr)", "Dinos Punchlinovic → Dinos", "nom raccourci vers 2017"],
      ["Ateyaba (fr)", "Joke → Ateyaba (2018)", "abandonne son nom de scène pour son prénom"],
      ["Disiz (fr)", "Disiz la Peste → Disiz Peter Punk → Disiz", "persona rock le temps d'un album (2010)"],
      ["Snoop Dogg", "Snoop Doggy Dogg → Snoop Dogg ; Snoop Lion", "Snoop Lion : album reggae, 2013"],
      ["Kendrick Lamar", "K.Dot → Kendrick Lamar", "nom de ses premières mixtapes"],
      ["Common", "Common Sense → Common", "nom raccourci dans les années 1990"],
      ["Machine Gun Kelly", "Machine Gun Kelly → mgk", "virage pop-punk (2020)"],
      ["Kid Cudi", "WZRD", "duo rock avec son producteur (2012)"],
      ["MF DOOM", "Viktor Vaughn", "personnage de méchant, album de 2003"],
      ["RZA", "Bobby Digital", "alter ego du producteur du Wu-Tang Clan"],
      ["Kool Keith", "Dr. Octagon ; Dr. Dooom", "chirurgien extraterrestre (1996), puis son meurtrier (1999)"],
      ["Mac Miller", "Delusional Thomas", "mixtape à la voix transformée (2013)"],
      ["Del the Funky Homosapien", "Deltron 3030", "album concept de science-fiction (2000, 2013) : un soldat rebelle en l'an 3030"]],
     "Tableau 2. Les cas étudiés (fr : rap français ; les autres sont américains). Successifs : un nom remplace "
     "l'autre ; simultanés (Viktor Vaughn, Bobby Digital, Dr. Octagon, Deltron 3030…) : la persona coexiste avec "
     "le nom habituel.",
     "@{}>{\\raggedright\\arraybackslash}p{2.9cm}>{\\raggedright\\arraybackslash}p{5.6cm}>{\\raggedright\\arraybackslash}X@{}"),
    ("h2", "Doublons et rééditions"),
    ("p", "Les textes identiques d'un même artiste sont dédoublonnés. Un examen du cas Deltron 3030 a "
          "montré que cela ne suffit pas : rééditions, versions « LP » ou « clean » et remasters d'une même chanson "
          "restent, parfois datés de leur réédition (des titres de Del de 1991-1994 réapparaissent en 2015). Nous "
          "retirons donc les quasi-doublons : au sein d'un artiste, deux textes dont les suites de cinq mots se "
          "recouvrent à 50 % ou plus (indice de Jaccard) sont une même chanson, dont on garde la version la plus "
          f"ancienne. Le filtre retire {QD['en']} chansons sur {QD['en_total']} du corpus américain et {QD['fr']} sur "
          f"{QD['fr_total']} du corpus français. Les résultats avant ce filtre sont donnés en section 5 pour "
          "comparaison."),
    ("p", "Les textes de Ziak (2020-2025) et de web7 sont nettoyés par la même chaîne que le corpus "
          "français, titres avec invités exclus. La référence principale de web7 réunit ses textes antérieurs à "
          "l'apparition de Ziak (2016-2019). Les titres de web7 rangés dans un album de Ziak devaient être retirés ; "
          "aucun ne restait après le filtre des invités."),
    ("h2", "Corpus littéraires"),
    ("p", "Deux corpus littéraires servent de comparaison. Pour Pessoa, les poèmes de Wikisource en portugais : "
          "l'orthonyme (37 000 mots), Campos (38 000), Caeiro (15 000) et Reis (5 000), face à "
          f"{PES_N_TEMOINS} poètes témoins portugais et brésiliens, en orthographe normalisée (prose, traductions et "
          "poèmes en anglais exclus). Pour Gary et Ajar, deux romans de chaque nom (Clair de femme, 1977, et Les "
          "Cerfs-volants, 1980 ; La Vie devant soi, 1975, et L'Angoisse du roi Salomon, 1979) et quatre romans "
          "témoins de la même décennie : Modiano (Rue des Boutiques Obscures, prix Goncourt 1978), Tournier (Le Roi "
          "des Aulnes, prix Goncourt 1970 ; Gaspard, Melchior et Balthazar) et Sagan (Des bleus à l'âme), soit "
          f"{AJ_PREP.mots.sum() / 1e3:.0f} 000 mots sans paratexte (préfaces, bibliographies, notes)."),
    ("table", ["", "Français", "Américain"],
     [["Artistes témoins (sans changement de nom)", "305 (option 1) ; 308 (option 2)", "150"],
      ["Candidats de l'expérience d'attribution (≥ 16 chansons)", "285 (option 1) ; 305 (option 2)", "150"],
      ["Comparaisons de changements de nom ou de persona", "5", "13"],
      [f"Blocs de textes de 1 500 mots ou plus", f"{N_BLOCS['fr']} (option 1) ; {N_BLOCS['fr2']} (option 2)", f"{N_BLOCS['en']}"],
      ["Ziak : blocs 2020-2022 / 2023 / 2024-2025", "7 / 5 / 6", "–"],
      ["web7 : blocs 2016-2019 / 2020-2023", "10 / 8", "–"],
      ["Featurings", "titres exclus (option 1) ou couplets d'invités retirés (option 2)", "non exclus"]],
     "Tableau 3. Les corpus de rap."),
    ("h2", "Limites des sources"),
    ("p", "Genius est une transcription collaborative : l'orthographe, la notation des "
          "refrains et des répétitions varient d'une page à l'autre. Les dates sont celles des pages, parfois celles "
          "d'une réédition. Les crédits d'écriture ne sont pas complets ; nous les avons relevés sur Wikipédia pour "
          "les personas (tableau A2)."),

    ("h", "Méthodologie"),
    ("h2", "Blocs et distances"),
    ("fig", "figure_1_protocole.png",
     "Figure 1. Le protocole. Chaque cas est comparé, près de la transition, à des fenêtres de même structure "
     "prises chez des artistes qui n'ont pas changé de nom."),
    ("p", "Chaque carrière est découpée en blocs chronologiques de chansons entières, "
          "d'au moins 1 500 mots (médiane 1 770, trois chansons) ; les dernières chansons qui ne remplissent pas un "
          "bloc sont écartées, et un bloc ne traverse jamais un changement de nom. La distance entre deux blocs est "
          "mesurée de quatre façons : le Cosine Delta sur 2 000 suites de trois caractères (Smith et Aldridge, 2011 ; "
          "Evert et al., 2017), le Delta de Burrows sur les 300 mots les plus fréquents (Burrows, 2002), le même "
          "Delta restreint à une liste fermée de mots outils (articles, prépositions, auxiliaires, négation…), et ce "
          "Delta sans pronoms personnels ni possessifs, qui est la mesure principale."),
    ("p", "Les pronoms suivent la situation d'énonciation : à qui la chanson "
          "s'adresse (« you » d'une chanson d'amour), qui raconte (« I » d'un récit, « we » d'un hymne). Ils peuvent "
          "donc changer avec un personnage, et c'est précisément le risque : un écart porté par les pronoms dirait "
          "qu'une persona parle autrement, pas qu'elle écrit autrement. Les mots outils restants (prépositions, "
          "auxiliaires, articles, conjonctions) sont ceux que la stylométrie tient pour les moins contrôlés par "
          "l'auteur et les moins liés au thème. Le tableau 4 résume ces réglages et leur origine. La version avec pronoms est l'une des quatre mesures, et entre dans le "
          "test max-T : un écart porté par eux reste visible."),
    ("table", ["Choix", "Valeur", "Raison", "Origine", "Sensibilité"],
     [["Taille des blocs", "1 500 mots", "l'attribution perd vite en fiabilité sous quelques milliers de mots (Eder, 2015) ; il faut pourtant assez de blocs par phase", "littérature et contrainte", "750 et 3 000 mots"],
      ["Mesure principale", "mots outils sans pronoms", "ignore le thème et l'adresse", "exploration", "trois autres mesures, max-T"],
      ["Blocs par phase", "6 au plus", "rester près de la transition ; phases courtes", "contrainte", "placebos de même structure"],
      ["Dérive temporelle", "linéaire, pente commune", "le style évolue avec le temps", "exploration", "logarithmique, propre à l'artiste, aucune"],
      ["Marges d'équivalence", "0,25 ; 0,5 ; 0,75", "un quart, la moitié, trois quarts de l'écart entre deux artistes", "convention", "trois marges"],
      ["Refrains", "gardés", "ils font partie du texte écrit", "choix", "placebos appariés en registre"],
      ["Quasi-doublons", "Jaccard ≥ 0,5", "une même chanson ne doit compter qu'une fois", "après inspection", "résultats avant filtre"]],
     "Tableau 4. Les réglages de la méthode, leur raison et leur origine. « Exploration » : choisi après un premier "
     "examen des données, donc non préenregistré.",
     "@{}>{\\raggedright\\arraybackslash}p{2.4cm}>{\\raggedright\\arraybackslash}p{2.4cm}>{\\raggedright\\arraybackslash}X>{\\raggedright\\arraybackslash}p{2.0cm}>{\\raggedright\\arraybackslash}p{2.8cm}@{}"),
    ("h2", "Mesurer un écart"),
    ("p", "Soit A (avant, ou nom habituel) et B (après, ou persona) deux ensembles de blocs, §d_{ij}§ la "
          "distance entre les blocs §i§ et §j§, §y_i§ l'année d'un bloc et §g_{ij} = |y_i - y_j|§. La distance corrigée de la "
          "dérive et la distance de référence au sein d'une phase sont"),
    ("eq", r"\tilde d_{ij} = d_{ij} - b\,g_{ij}, \qquad "
           r"\beta = \frac{1}{|P_A| + |P_B|} \sum_{(i,j) \in P_A \cup P_B} \tilde d_{ij},",
     "(1)  d̃ij = dij − b·gij ;  β = moyenne de d̃ij sur les paires PA ∪ PB internes à chaque phase"),
    ("p", "où §P_A§ et §P_B§ sont les paires non ordonnées de blocs distincts au sein de A et de B (chaque paire pèse "
          "autant : la phase la plus fournie pèse donc davantage). L'effet est"),
    ("eq", r"E = \frac{1}{s} \cdot \frac{1}{|A|\,|B|} \sum_{i \in A} \sum_{j \in B} \bigl(\tilde d_{ij} - \beta\bigr).",
     "(2)  E = [ moyenne sur i ∈ A, j ∈ B de (d̃ij − β) ] / s"),
    ("p", "La pente §b§ est estimée chez les témoins par une régression intra-artiste (effet fixe par artiste) de "
          "§d_{ij}§ sur §g_{ij}§, sur toutes les paires de blocs d'un même témoin. L'échelle vaut"),
    ("eq", r"s = \operatorname{med}_{\,(i,j) \in \mathcal{I}}\, d_{ij} \;-\; "
           r"\operatorname{med}_{a}\ \frac{1}{|P_a|}\sum_{(i,j) \in P_a} \tilde d_{ij},",
     "(3)  s = médiane des distances sur l'ensemble I des paires de blocs de deux témoins différents contemporains "
     "(± 2 ans) − médiane, sur les témoins a, de la moyenne de d̃ij sur leurs paires internes Pa"),
    ("p", "où §\\mathcal{I}§ est l'ensemble des paires de blocs de deux témoins différents dont les années diffèrent d'au "
          "plus deux ans (chaque paire pèse autant) et §P_a§ l'ensemble des paires de blocs du témoin §a§ (chaque "
          "témoin pèse autant dans la médiane). Ainsi §E = 0§ correspond à deux blocs d'un même artiste à la même "
          f"époque et §E = 1§ à deux artistes différents. Pour la mesure principale, §b§ vaut "
          f"{_num(PR['fr'].pente_b_par_an, 4)} par an en français et {_num(PR['en'].pente_b_par_an, 4)} en anglais, et "
          f"§s§ vaut {_num(PR['fr'].echelle_s, 3)} et {_num(PR['en'].echelle_s, 3)}, pour des distances typiques "
          "d'environ 0,7 : la distance entre artistes ne dépasse que d'environ 10 % celle au sein d'un artiste, et "
          "l'échelle amplifie donc les écarts. §b§ et §s§ sont estimés une fois puis tenus fixes, pour les cas comme "
          "pour les placebos. Chaque comparaison n'utilise qu'au plus six blocs de chaque côté : les plus proches de "
          "la transition pour un changement successif ; pour un hétéronyme simultané, six blocs de la persona "
          "régulièrement espacés dans le temps et les six blocs du nom habituel les plus proches de leur année "
          "moyenne."),
    ("h2", "Placebos et inférence"),
    ("p", "L'unité d'inférence est la comparaison entière ; les paires de blocs ne sont "
          "jamais traitées comme indépendantes. Pour chaque cas, on prélève chez les témoins jusqu'à 4 000 fenêtres "
          "de même structure : même nombre de blocs de part et d'autre et écart temporel voisin (à 1,5 an ou 50 % "
          "près) pour un changement successif ; répartition aléatoire des blocs d'une fenêtre de carrière entre deux "
          "groupes de mêmes tailles pour un hétéronyme simultané. Tous les témoins ayant assez de blocs sont "
          "utilisés. Ces placebos forment la distribution de l'effet quand rien ne change de nom. Les comparer "
          "au cas suppose l'échangeabilité : hors changement de nom, le cas se comporte comme un témoin de même "
          "structure. Deux faiblesses en découlent. Les fenêtres d'un même témoin se recouvrent, et un témoin à "
          "longue carrière en fournit davantage : nous refaisons donc le test en donnant le même poids à chaque "
          "témoin. Et un cas peut différer des témoins autrement que par le nom (registre, sous-genre) : nous refaisons "
          "le test avec des placebos appariés aussi sur l'écart de registre (part de lignes répétées, mots par "
          "ligne) entre les deux côtés. La valeur p situe donc l'écart observé parmi des comparaisons artificielles ; "
          "elle n'est pas la probabilité que la persona ait un autre style."),
    ("p", "Pour chaque mesure §m§, l'effet est centré et réduit par la moyenne "
          "§\\mu_m§ et l'écart-type §\\sigma_m§ de ses placebos ; la statistique max-T (Westfall et Young, 1993) et "
          "sa valeur p unilatérale sont"),
    ("eq", r"T = \max_{m} \frac{E_m - \mu_m}{\sigma_m}, \qquad "
           r"p_{\max T} = \frac{1 + \#\{k : T^{(k)} \ge T\}}{1 + K},",
     "(4)  T = max sur les mesures m de (Em − μm)/σm ;  p max-T = (1 + nombre de placebos k avec T(k) ≥ T) / (1 + K)"),
    ("p", "où §T^{(k)}§ est la même statistique calculée sur le placebo §k§ parmi §K§, avec les quatre mesures de ce "
          "même placebo. Comme chaque placebo fournit ses quatre effets ensemble, la corrélation entre mesures est "
          "conservée, sans hypothèse sur sa forme. Cette valeur p teste « au moins une des quatre mesures "
          "s'écarte » ; la correction de Holm (1979) est ensuite appliquée aux comparaisons de chaque corpus."),
    ("h2", "Incertitude et équivalence"),
    ("p", "Un intervalle de confiance est obtenu par bootstrap des blocs dans chaque "
          "phase (au moins trois blocs). Les blocs d'une même phase ne sont pas indépendants : ils viennent souvent du "
          "même album ou de la même période, et le bootstrap par blocs sous-estime alors l'incertitude ; un bootstrap "
          "par album n'est pas possible avec six blocs. Les intervalles sont donc à lire comme des bornes basses de "
          "l'incertitude. L'équivalence à une absence d'effet est testée par deux tests unilatéraux (Lakens, 2017), "
          "soit un intervalle à 90 % contenu dans la marge. Les résultats sont recalculés avec des blocs de 750 et "
          "3 000 mots et trois autres modèles de dérive."),
    ("encadre", "Comment lire les résultats", [
        "**Effet 0** : l'écart est celui de deux blocs d'un même artiste à la même époque.",
        "**Effet 1** : l'écart est celui de deux artistes différents de la même époque.",
        "**Écart détecté** : l'effet dépasse ses placebos, après correction pour les quatre mesures et les "
        "comparaisons multiples (p de Holm < 0,05).",
        "**Signal non confirmé** : p max-T < 0,01 pour la comparaison seule, mais pas après la correction de Holm ; "
        "ce n'est pas un résultat.",
        "**Indéterminé** : aucun écart n'est détecté, mais l'intervalle est trop large pour conclure que les styles "
        "sont identiques.",
        "**Équivalent à 0** : l'intervalle à 90 % reste entre −0,5 et 0,5 ; l'écart, s'il existe, est petit.",
        "**Non informatif** : une phase compte moins de trois blocs ; seul un écart très grand serait détectable.",
    ]),

    ("h", "Résultats : l'autonomie stylistique dans le rap"),
    ("h2", "Peut-on reconnaître une plume ?"),
    ("p", "Avant de mesurer si un nom déplace l'écriture, il faut "
          "savoir si l'écriture d'un rappeur se reconnaît. Pour chaque artiste témoin, une moitié de ses chansons sert "
          "de référence et l'autre de réserve de tests, sans aucune chanson commune. Deux protocoles sont comparés : "
          "diachronique (référence = première moitié de carrière, tests = seconde moitié) et contemporain "
          "(carrière mélangée au hasard puis coupée en deux). On tire 1, 2, 4 ou 8 chansons de la réserve, réunies en "
          "un seul texte, et on classe tous les artistes par Cosine Delta ; le vocabulaire et la standardisation sont "
          "appris sur les seules références. L'expérience est répétée 100 fois ; les intervalles sont obtenus par "
          "bootstrap des artistes."),
    ("fig", "figure_2_attribution.png",
     "Figure 2. Part des requêtes où le bon artiste est classé premier, selon le nombre de chansons (100 tirages ; "
     "bandes : intervalles de confiance à 95 % par bootstrap des artistes). Les deux corpus n'ont pas le même nombre "
     "de candidats : les taux ne sont pas directement comparables entre langues."),
    ("p", f"Avec une seule chanson (environ 500 mots), le bon artiste est premier dans "
          f"{_pct(att('fr', 'chronologique', 1))} des cas en français en diachronique, "
          f"{_pct(att('fr', 'meme_periode', 1))} en contemporain ; {_pct(att('en', 'chronologique', 1))} et "
          f"{_pct(att('en', 'meme_periode', 1))} en anglais. Le hasard donnerait {_pct1(1 / att('fr', 'chronologique', 1, 'n_candidats'))} "
          f"({int(att('fr', 'chronologique', 1, 'n_candidats'))} candidats) et {_pct1(1 / att('en', 'chronologique', 1, 'n_candidats'))} "
          f"({int(att('en', 'chronologique', 1, 'n_candidats'))} candidats) ; en diachronique, le bon artiste est parmi les cinq premiers dans "
          f"{_pct(att('fr', 'chronologique', 1, 'top5'))} et {_pct(att('en', 'chronologique', 1, 'top5'))} des cas. Avec "
          f"huit chansons (4 000 mots), les taux de premier rang montent à {_pct(att('fr', 'chronologique', 8))}, "
          f"{_pct(att('fr', 'meme_periode', 8))}, {_pct(att('en', 'chronologique', 8))} et "
          f"{_pct(att('en', 'meme_periode', 8))}. Le français, avec deux fois plus de candidats, est plus difficile ; "
          f"l'option 2 donne des taux voisins ({_pct(att('fr2', 'chronologique', 1))} pour une chanson, "
          f"{_pct(att('fr2', 'chronologique', 8))} pour huit). Ces chiffres sont optimistes : l'artiste cherché est "
          "toujours dans la liste. Une plume se reconnaît donc, mais sur plusieurs milliers de mots : c'est pourquoi "
          "la suite compare des blocs, et non des chansons."),
    ("h2", "Dix-huit changements de nom ou de persona"),
    ("table", ["Écart détecté", "Équivalent à 0", "Données", "N", "Comparaisons"], SYNTHESE,
     "Tableau 5. Synthèse des dix-huit comparaisons (mesure principale, blocs de 1 500 mots, option 1), selon trois "
     "décisions distinctes. Écart détecté : max-T puis Holm < 0,05 (« non confirmé » : p max-T < 0,01 sans "
     "correction de Holm, signal exploratoire qui n'est pas un résultat). Équivalent à 0 : test d'équivalence avec "
     "une marge de 0,5 (« – » : non testable, phase de moins de trois blocs). Détail en annexe (tableau A1).",
     "ccc c>{\\raggedright\\arraybackslash}X"),
    ("fig", "figure_3_effets.png",
     "Figure 3. Effet local de chaque comparaison (mesure principale). Point : effet ; trait fin de couleur : "
     "intervalle de confiance à 95 % (au moins trois blocs par phase) ; bande grise : 90 % des placebos appariés "
     "(5e au 95e centile) ; tiret noir vertical : seuil de décision (95e centile des placebos). Symbole plein : écart "
     "significatif après correction."),
    ("h2", "Deltron 3030"),
    ("p", f"Deltron 3030 constitue le seul cas dont la mesure "
          f"principale dépasse nettement ses placebos après correction pour comparaisons multiples. Face aux blocs "
          f"contemporains de Del the Funky Homosapien, son écriture s'écarte de {_num(DEL.effet)} (IC 95 % "
          f"[{_num(DEL.ic95_bas)} ; {_num(DEL.ic95_haut)}]), au-delà de la distance entre deux artistes, avec une "
          f"valeur p de Holm de {_num(DEL.p_holm_maxT, 3)}. Les quatre mesures concordent (caractères "
          f"{_num(DEL.effet_cosine_delta_car3)}, mots fréquents {_num(DEL.effet_burrows_delta_mots)}, mots outils "
          f"{_num(DEL.effet_burrows_mots_outils)}), comme les quatre modèles de dérive ({_num(min(DEL_DERIVES))} à "
          f"{_num(max(DEL_DERIVES))}), les trois tailles de blocs (p de Holm {_num(DEL_750.p_holm_maxT, 3)} à 750 mots, "
          f"{_num(DEL_3000.p_holm_maxT, 3)} à 3 000), les placebos appariés en variabilité "
          f"({_num(DEL.p_holm_maxT_variabilite, 3)}) ou en registre "
          f"({_num(AUD_EN.loc['Deltron 3030', 'p_holm_maxT_registre_apparie'], 3)}), la pondération par artiste, et le "
          f"retrait des quasi-doublons (écart de {_num(DEL_AVEC.effet)} avant ce filtre). Les crédits désignent Del comme "
          "parolier ; son seul co-auteur crédité est le producteur, Dan the Automator (tableau A2). Les quatre mesures "
          "ne sont pas quatre preuves indépendantes : sur les placebos, leurs corrélations de rang vont de "
          f"{_num(min(COR_CAR_PRIN))} (caractères et mesure principale) à {_num(max(COR_OUTILS))} (mots outils avec et "
          "sans pronoms)."),
    ("p", "Deltron 3030 compte deux albums, en 2000 et en 2013. Leurs "
          f"écritures sont proches l'une de l'autre (écart {_num(DTR.filter(like='Deltron 2000 → Deltron 2013').iloc[0])}, "
          f"malgré treize ans), et chacune s'écarte de Del à la même époque "
          f"({_num(DTR.filter(like='autour de 2000').iloc[0])} en 2000, {_num(DTR.filter(like='autour de 2013').iloc[0])} "
          f"en 2013). L'auteur reste néanmoins repérable : pris un par un parmi {int(DTR_ATT.n_candidats.iloc[0])} "
          f"candidats, les blocs de Deltron placent Del au rang {int(DTR_ATT.rang_del.median())} en médiane (de "
          f"{int(DTR_ATT.rang_del.min())} à {int(DTR_ATT.rang_del.max())}), jamais au premier. Ces observations "
          "suggèrent un profil stylistique propre et relativement stable. Elles ne permettent pas d'attribuer cette "
          "différence à la seule construction du personnage : les contraintes narratives, thématiques et artistiques "
          "du projet peuvent aussi y contribuer."),
    ("p", "Le Delta de Burrows est une somme sur les mots : on peut donc décomposer "
          "l'effet de Deltron mot par mot (tableau A3). Les dix premiers mots en portent "
          f"{_pct(DTR_MOTS.part_effet.head(10).sum())}. Ce sont surtout des auxiliaires et des prépositions "
          f"({_pct(DTR_CAT.get('auxiliaires et modaux', 0))} et {_pct(DTR_CAT.get('prépositions', 0))} de l'effet). "
          f"Deltron emploie davantage {_mots('Deltron')} ; Del, davantage {_mots('Del')}. Le personnage écrit donc "
          "avec plus de modaux, de passé et de prépositions de lieu ou d'opposition, et moins de formes orales "
          f"contractées : un registre plus narratif et plus écrit. Un mot, « {DTR_MOTS.mot.iloc[0]} », pèse à lui seul "
          f"{_pct(DTR_MOTS.part_effet.iloc[0])}{_note_premier_mot()} ; sans lui, la somme des autres contributions vaut "
          f"encore {_num(DTR_MOTS.contribution.iloc[1:].sum())}. Parmi les 300 mots les plus fréquents, qui incluent le "
          f"vocabulaire du thème, les mots outils portent encore {_pct(DTR_MF[DTR_MF.mot_outil].part_effet.sum())} de "
          f"l'effet ; les mots pleins les plus contributifs (« {DTR_MF[~DTR_MF.mot_outil].mot.iloc[0]} », "
          f"« {DTR_MF[~DTR_MF.mot_outil].mot.iloc[1]} », « {DTR_MF[~DTR_MF.mot_outil].mot.iloc[2]} ») restent "
          "génériques. L'écart n'est donc pas seulement lexical ou thématique ; il est grammatical, ce qui est "
          "compatible avec un personnage, mais aussi avec la forme du récit."),
    ("h2", "Pseudo-hétéronymie"),
    ("p", "Pour savoir si un écart de "
          "cette taille apparaît dès qu'un auteur sépare des projets différents, nous coupons artificiellement la "
          "carrière de chaque témoin américain en deux « personas » qui n'existent pas : selon le thème (deux "
          "groupes de chansons formés par k-moyennes sur les mots pleins) ou selon le registre (moitié la plus "
          "chantée, moitié la plus rappée), puis nous calculons la même statistique. Dans ce même espace, "
          f"Deltron 3030 vaut {_num(PSEUDO[PSEUDO.decoupage == 'thème'].effet_deltron_meme_espace.iloc[0])}. Le "
          f"découpage thématique donne un écart médian de {_num(PSEUDO[PSEUDO.decoupage == 'thème'].effet.median())} ; "
          f"{int((PSEUDO[PSEUDO.decoupage == 'thème'].effet >= PSEUDO[PSEUDO.decoupage == 'thème'].effet_deltron_meme_espace).sum())} "
          f"témoins sur {int((PSEUDO.decoupage == 'thème').sum())} atteignent Deltron. Le découpage de registre donne "
          f"{_num(PSEUDO[PSEUDO.decoupage == 'registre'].effet.median())} en médiane et au plus "
          f"{_num(PSEUDO[PSEUDO.decoupage == 'registre'].effet.max())}. Un écart de cette taille est donc rare, mais "
          "pas impossible sans persona, quand les thèmes d'un même auteur divergent fortement."),
    ("h2", "Changements de nom et autres personas"),
    ("p", f"Les changements de nom ne présentent aucun écart détectable. Aucun des cinq changements de nom seul, "
          f"ni le passage de Joke à Ateyaba (classé comme persona successive), ne dépasse ses placebos. Ce n'est pas "
          f"la preuve que l'écriture ne bouge pas : avec une marge de 0,5, seul Snoop Doggy Dogg devenu Snoop Dogg est "
          f"équivalent à une absence d'effet (IC 90 % [{_num(SNOOP.ic90_bas)} ; {_num(SNOOP.ic90_haut)}]) ; aucun cas ne "
          f"l'est avec une marge de 0,25 ; avec 0,75, {_liste(EQ075)} le deviennent aussi. Pour les autres, "
          "l'intervalle reste trop large pour exclure un écart modéré. Le cas de Snoop Doggy Dogg illustre pourquoi "
          f"le tableau 5 sépare les décisions : sa valeur p max-T ({_num(SNOOP.p_maxT, 3)}) est petite alors que la "
          f"mesure principale ne bouge pas ({_num(SNOOP.effet)}). Elle est portée par les suites de caractères "
          f"({_num(SNOOP.effet_cosine_delta_car3)}), qui suivent aussi l'orthographe des transcriptions ; après "
          f"correction de Holm, elle n'est plus significative ({_num(SNOOP.p_holm_maxT, 3)})."),
    ("p", f"Le retour de Snoop Dogg après Snoop Lion dépasse ses "
          f"placebos après correction (p de Holm {_num(RET.p_holm_maxT, 3)}), mais de justesse : avec des placebos "
          f"appariés en variabilité, la valeur passe à {_num(RET.p_holm_maxT_variabilite, 3)}. Surtout, la mesure "
          f"principale ne s'écarte que de {_num(RET.effet)} ; le test est porté par les 300 mots les plus fréquents "
          f"({_num(RET.effet_burrows_delta_mots)}), c'est-à-dire aussi par le vocabulaire du thème. Le passage de Snoop "
          f"Dogg à Snoop Lion donne le même profil ({_num(SL.effet)} sur la mesure principale, "
          f"{_num(SL.effet_burrows_delta_mots)} sur les mots fréquents), mais Snoop Lion ne compte que trois blocs "
          f"(p de Holm {_num(SL.p_holm_maxT, 3)}). L'album reggae de Snoop Lion change de thème, de genre et d'équipe "
          "d'écriture (cinq à quatorze auteurs par titre, tableau A2) : c'est un écart de projet et de plumes, pas un "
          "hétéronyme. Avant le retrait des quasi-doublons, ces deux comparaisons ne dépassaient pas le seuil."),
    ("p", f"{_nonconf()} Les phases d'un ou deux blocs (WZRD, Peter Punk, Delusional "
          "Thomas) ne sont pas informatives : leurs placebos dépassent 1,6 au 95e centile. La pondération par artiste "
          "et l'appariement en registre ne changent pas ces conclusions."),

    ("h", "Extension aux hétéronymes littéraires : Pessoa et Gary / Ajar"),
    ("h2", "Une adaptation descriptive"),
    ("p", "Nous appliquons ici une adaptation descriptive du protocole aux deux cas qui ont posé la question. Elle "
          "diffère de l'analyse du rap sur trois points. Les poèmes ne sont pas datés dans la source et les romans de "
          "Gary et d'Ajar couvrent les mêmes années (1975-1980) : la dérive n'est pas corrigée (§b = 0§). Les blocs "
          "ont une autre taille : au plus six blocs de 1 000 mots par voix pour Pessoa, dix blocs de 2 000 mots par "
          "roman, découpés dans l'ordre du livre, pour Gary et Ajar. Surtout, avec si peu d'auteurs, il n'y a pas de "
          "placebos : chaque écart est lu face à des repères (tableau 6 : deux recueils d'un même poète, deux romans d'un même "
          "romancier, deux auteurs différents), et non testé. L'échelle §s§ est estimée sur les témoins de chaque "
          "corpus, si bien que 0 désigne toujours deux textes d'un même auteur et 1 deux auteurs différents. Ces "
          "résultats sont des comparaisons exploratoires, pas une validation de même niveau que celle du rap."),
    ("table", ["Comparaison", "Effet", "Autres réglages"], TABLEAU_LITT,
     "Tableau 6. Pessoa et Gary / Ajar, mesure principale. Effet : blocs de 1 000 mots (Pessoa) ou "
     "de 2 000 mots (romans). Autres réglages : blocs de 750 mots (Pessoa) ; fourchette sur quatre réglages de "
     "1 000 à 4 000 mots (romans). 0 : même auteur ; 1 : deux auteurs différents.",
     "@{}>{\\raggedright\\arraybackslash}Xcc@{}"),
    ("h2", "Pessoa et ses hétéronymes"),
    ("p", "Les hétéronymes de Pessoa s'écartent, mais pas plus qu'un poète d'un recueil à l'autre. Caeiro, Reis "
          f"et Campos s'éloignent tous de l'orthonyme ({_num(PES[PE].loc['Pessoa / Campos', 'effet'])} à "
          f"{_num(PES[PE].loc['Pessoa / Reis', 'effet'])}), bien au-delà de deux moitiés d'un même poète tirées au hasard "
          "(centiles 99 à 100), et deux hétéronymes s'écartent parfois davantage l'un de l'autre que deux poètes "
          f"différents (Caeiro et Reis : {_num(PES[PE].loc['Caeiro / Reis', 'effet'])}). Mais deux recueils d'un même "
          f"témoin, Cruz e Sousa ou Augusto dos Anjos, s'écartent de {_num(PES_REC[PE].min())} à "
          f"{_num(PES_REC[PE].max())} : Pessoa ne s'éloigne pas plus de lui-même sous un autre nom qu'un poète qui "
          "change de recueil. Avec des blocs de 750 mots, les écarts grandissent tous, mais l'ordre reste le même."),
    ("h2", "Gary et Ajar"),
    ("p", "Ajar est une autre voix, mais Gary y reste repérable. Les deux romans d'Ajar sont très proches "
          f"l'un de l'autre ({_num(aj('Vie/Salomon'))}), plus que les deux romans de Gary entre eux "
          f"({_num(aj('Clair/Cerfs'))}) : Ajar a une écriture cohérente. Gary et Ajar s'écartent de "
          f"{_num(aj('Clair/Salomon'))} à {_num(aj('Cerfs/Vie'))}, comme deux auteurs différents. Pourtant, chaque roman "
          "d'Ajar a pour plus proche voisin, hors Ajar, un roman de Gary, et non un témoin. Si l'on cherche l'auteur "
          "parmi Gary et les témoins, comme on aurait pu le faire en 1975, les blocs de La Vie devant soi et de "
          f"L'Angoisse du roi Salomon sont attribués à Gary dans {_pct(min(aj_part('Vie', 'Gary', 'voix écartée')[0], aj_part('Salomon', 'Gary', 'voix écartée')[0]))} "
          "à 100 % des cas selon le réglage. Le lien est asymétrique : les blocs de Gary ne sont presque jamais "
          f"attribués à Ajar ({_pct(aj_part('Gary', 'Ajar', 'voix écartée', 'voix')[0])} à "
          f"{_pct(aj_part('Gary', 'Ajar', 'voix écartée', 'voix')[1])}). La Vie devant soi, le plus éloigné de tout, est "
          "racontée par un enfant à la langue cassée : la voix du narrateur pèse sans doute autant que le nom."),
    ("p", "Gary attire aussi des livres qui n'ont rien à voir avec "
          "lui : Des bleus à l'âme, de Sagan, lui est attribué dans "
          f"{_pct(aj_part('Bleus', 'Gary', 'livre écarté')[0])} à {_pct(aj_part('Bleus', 'Gary', 'livre écarté')[1])} "
          "des cas, et Rue des Boutiques Obscures, de Modiano, dans "
          f"{_pct(aj_part('Boutiques', 'Gary', 'livre écarté')[0])} à {_pct(aj_part('Boutiques', 'Gary', 'livre écarté')[1])}. "
          "Une explication probable : Gary est le seul candidat représenté par deux romans de genres très différents "
          "(un récit intime, une fresque historique), ce qui élargit la région de l'espace qu'il occupe. "
          "L'attribution d'Ajar à Gary ne vaut donc que par l'écart avec ce niveau de base : "
          f"{_pct(min(aj_part('Vie', 'Gary', 'voix écartée')[0], aj_part('Salomon', 'Gary', 'voix écartée')[0]))} à 100 % "
          f"contre {_pct(min(aj_part('Bleus', 'Gary', 'livre écarté')[0], aj_part('Boutiques', 'Gary', 'livre écarté')[0]))} à "
          f"{_pct(max(aj_part('Bleus', 'Gary', 'livre écarté')[1], aj_part('Boutiques', 'Gary', 'livre écarté')[1]))}. "
          "Avec trois témoins seulement, ce niveau de base est lui-même mal connu."),
    ("h2", "Bilan"),
    ("p", "Ces deux cas confirment l'autonomie relevée par Skorinkin et Orekhov (2023) et l'« empreinte » distincte "
          "d'Ajar (Tirvengadum, 1998), mais la relativisent : un auteur varie beaucoup d'un livre à l'autre "
          "(Gary / Gary, recueils de Cruz e Sousa), et l'hétéronyme laisse son auteur repérable, comme Del derrière "
          "Deltron. Ce sont des sondages : trois témoins pour les romans, une seule paire « même auteur » "
          "(Tournier), des poèmes non datés et d'orthographe hétérogène. Les poèmes viennent de Wikisource "
          "(domaine public) ; les romans, protégés, ne sont pas redistribués."),

    ("h", "Application exploratoire : Ziak et web7"),
    ("h2", "Trois hypothèses"),
    ("p", "La stylométrie ne peut pas dire qui porte le masque ; elle peut au mieux dire si deux ensembles de textes "
          "sont compatibles avec une même plume. Nous comparons trois hypothèses : H1, une plume commune et "
          "peu transformée ; H2, des auteurs différents ; H3, une écriture collective, ou une plume commune "
          "transformée volontairement par le personnage. Seules H1 et H2 ont une population de référence chez les "
          "témoins : H1 ressemble à deux périodes d'un même artiste, H2 à deux artistes différents. Le rapport de "
          "vraisemblance qui suit compare donc deux modèles simplifiés ; il ne dit rien de H3, qui n'est éclairée "
          "que par des repères. La statistique est celle de l'équation (2), entre les six blocs de web7 antérieurs à "
          "2020 les plus proches de 2020 et six des dix-huit blocs de Ziak, choisis régulièrement espacés dans le "
          f"temps (années {', '.join(str(int(float(v))) for v in Z_SOUS.iloc[0].blocs.split())}), selon la règle des "
          "hétéronymes simultanés ; cette règle n'a pas été préenregistrée, et le quatrième test en mesure l'influence."),
    ("h2", "Cinq tests"),
    ("p", f"Le premier test montre que web7 n'est pas le candidat le plus proche. Parmi {int(Z_RANG.loc[M, 'n_candidats'])} artistes "
          f"contemporains (au moins trois blocs depuis 2015), web7 se classe {int(Z_RANG.loc[M, 'rang_web7'])}e avec la "
          f"mesure principale, et entre {int(Z_RANG.rang_web7.min())}e et {int(Z_RANG.rang_web7.max())}e avec les quatre "
          "mesures. Ce rang dépend de la liste de candidats : c'est un indice, pas une preuve, et les premiers rangs "
          "ne désignent pas des auteurs possibles."),
    ("p", f"Le deuxième test montre que l'écart est un peu plus typique de deux auteurs différents. Nous comparons l'écart web7–Ziak "
          f"({_num(Z_CAL.loc[M, 'effet_observe'])}) à deux distributions de même structure prises chez les témoins "
          f"français : {int(Z_INC['n_paires_meme_auteur'])} paires « même auteur » (deux périodes d'un des "
          f"{int(Z_INC['n_artistes_meme_auteur'])} témoins assez fournis) et 4 000 paires « auteurs différents » (la "
          f"seconde contemporaine de Ziak). Il se situe au {Z_CAL.loc[M, 'percentile_meme_auteur'] * 100:.0f}e centile des "
          f"paires même auteur ({Z_INC['percentile_meme_auteur_poids_artiste'] * 100:.0f}e si chaque témoin pèse autant) et "
          f"au {Z_CAL.loc[M, 'percentile_auteurs_differents'] * 100:.0f}e des paires d'auteurs différents (figure 4). "
          "Les deux densités sont estimées par noyau gaussien, avec la largeur de bande de Scott (choix par défaut, "
          "non ajusté) ; le rapport de vraisemblance est le quotient des deux densités au point observé. Il vaut "
          f"{_num(LR[M])} ; en tirant des artistes plutôt que des paires (bootstrap par artiste), sa médiane est de "
          f"{_num(Z_INC['lr_boot_artistes_mediane'])} et son intervalle à 90 % "
          f"[{_num(Z_INC['lr_boot_artistes_q05'])} ; {_num(Z_INC['lr_boot_artistes_q95'])}], et il vaut "
          f"{_num(Z_INC['lr_chaque_artiste_pese_1'])} si chaque témoin pèse autant. Les quatre mesures donnent "
          f"{_num(LR.min())} à {_num(LR.max())}. Un rapport de {_num(LR[M], 1)} signifie que l'observation est environ "
          f"{_num(1 / LR[M], 1)} fois plus probable sous H2 que sous H1 : c'est une preuve faible. Ce n'est pas la "
          "probabilité que web7 soit l'auteur."),
    ("fig", "figure_4_ziak_web7.png",
     "Figure 4. Écart entre web7 (2016-2019) et Ziak (2020-2025), face aux paires « même auteur » et « auteurs "
     "différents » de même structure prises chez les témoins français. Triangles : changements de nom français "
     "connus, calculés dans le même espace et avec la même structure (repères pour H3)."),
    ("p", f"Le troisième test valide la méthode sur des artistes qu'elle n'a pas vus. Nous coupons {len(Z_VAL)} fois "
          "les témoins en deux moitiés d'artistes disjointes ; la dérive, l'échelle et les densités sont estimées sur la "
          "première, et les paires évaluées ne contiennent que des artistes de la seconde. L'AUC moyenne est de "
          f"{_num(Z_VAL.auc_test.mean())} (de {_num(Z_VAL.auc_test.min())} à {_num(Z_VAL.auc_test.max())}) ; le rapport "
          f"dépasse 1 pour {_pct(Z_VAL.meme_auteur_LR_sup_1.mean())} des paires même auteur et "
          f"{_pct(Z_VAL.auteurs_diff_LR_sup_1.mean())} des paires d'auteurs différents. Le rapport de web7 y varie de "
          f"{_num(Z_VAL.LR_web7.min())} à {_num(Z_VAL.LR_web7.max())} (médiane {_num(Z_VAL.LR_web7.median())}). Ces témoins "
          "ont toutefois servi à mettre au point le protocole : la validation est séparée par artiste, mais pas "
          "indépendante des choix de méthode."),
    ("p", f"Le quatrième test montre que le choix des blocs de Ziak peut inverser l'indice. C'est la limite principale du cas. Sur "
          f"{len(Z_SOUS_TIR)} sous-ensembles de six blocs tirés au hasard parmi les dix-huit, l'écart varie de "
          f"{_num(Z_SOUS_TIR.effet_web7.quantile(.05))} à {_num(Z_SOUS_TIR.effet_web7.quantile(.95))} (90 % des "
          f"tirages), le rang de web7 de {int(Z_SOUS_TIR.rang_web7.quantile(.05))} à "
          f"{int(Z_SOUS_TIR.rang_web7.quantile(.95))}, et le rapport de vraisemblance de "
          f"{_num(Z_SOUS_TIR.LR.quantile(.05))} à {_num(Z_SOUS_TIR.LR.quantile(.95))} : il dépasse 1, donc penche vers "
          f"H1, dans {_pct((Z_SOUS_TIR.LR > 1).mean())} des tirages. web7 n'entre jamais dans les cinq premiers. Avec les "
          f"dix-huit blocs, l'écart vaut {_num(float(Z_18.effet_web7))} et web7 se classe {int(Z_18.rang_web7)}e. Période "
          f"par période, l'écart se situe entre le {PER_M.percentile_meme_auteur.min() * 100:.0f}e et le "
          f"{PER_M.percentile_meme_auteur.max() * 100:.0f}e centile des paires même auteur. Seule exception : avec les "
          f"suites de caractères, la dernière période (Essonne History X) est plus proche ({_num(EHX_CAR.effet)}, "
          f"{EHX_CAR.percentile_meme_auteur * 100:.0f}e centile), période où Genius annote web7 parmi les auteurs de "
          "plusieurs titres ; la coïncidence ne repose que sur une mesure."),
    ("p", f"Le cinquième test donne des repères pour H3. Les changements de nom français connus, calculés dans le même espace, donnent "
          + " ; ".join(f"{x.changement} {_num(x.effet)} (rapport {_num(x.LR)})" for x in Z_H3.itertuples()
                      if not x.changement.startswith("web7")) +
          f". Celui de Dinos, d'un même auteur par définition, donne un écart de {_num(DINOS.effet)}, proche de "
          "celui de web7 et Ziak, et un rapport inférieur à 1 : il serait classé du mauvais côté. Ce ne sont pas des "
          "validations indépendantes (quatre cas, examinés pendant la mise au point), mais ils montrent qu'un auteur "
          "connu peut produire l'écart observé."),
    ("h2", "Ce que l'on peut conclure"),
    ("p", "En somme, les textes de Ziak ne présentent pas la proximité attendue d'une plume commune "
          "peu transformée avec web7 : H1 est faiblement défavorisée, sans être exclue, et cette conclusion dépend "
          "des blocs retenus. H3 reste ouverte : un auteur qui change de nom, comme Dinos, peut s'éloigner autant de "
          "son écriture antérieure, et une écriture collective n'a pas de référence. La stylométrie évalue la "
          "compatibilité d'une hypothèse d'écriture ; elle n'établit l'identité de personne."),

    ("h", "Discussion générale"),
    ("h2", "Persona ou projet ?"),
    ("p", "La question la plus importante que laissent ces résultats est celle de la cause. "
          "Quand Deltron 3030 s'écarte de Del, est-ce parce que Del se fait un autre auteur, ou parce que l'album "
          "concept impose ses contraintes : un récit suivi, un monde de science-fiction, un registre ? Notre protocole "
          "ne peut pas séparer complètement ces deux explications, mais quatre indices vont dans le même sens. "
          "D'abord, un projet très différent peut produire un grand écart sans persona : en coupant les carrières "
          "des témoins par thème, quelques découpages atteignent celui de Deltron, même s'ils sont rares. Ensuite, "
          "l'écart de Deltron tient surtout à des mots grammaticaux : auxiliaires et prépositions en portent "
          f"{_pct(DTR_CAT.get('auxiliaires et modaux', 0) + DTR_CAT.get('prépositions', 0))}, et les formes orales "
          "(« don't », « ain't ») reculent. Ce déplacement ressemble à celui d'une écriture plus narrative et plus "
          "écrite, celle d'un récit. Chez Pessoa, deux recueils d'un même poète s'écartent autant que l'orthonyme de "
          "ses hétéronymes. Et chez Ajar, le roman le plus éloigné de Gary est celui dont le narrateur est un enfant. "
          "Ces indices suggèrent que ce que la stylométrie mesure n'est pas un nom ni même un personnage, mais un "
          "régime d'écriture : une manière de raconter, un registre, une forme, que le personnage peut imposer "
          "mais qu'un projet, un genre ou un narrateur imposent aussi. L'hétéronymie, vue par les mots outils, serait "
          "l'autonomie durable d'un régime d'écriture attaché à un nom."),
    ("p", "Cette lecture a une conséquence. Un nom nouveau n'a d'effet mesurable que s'il s'accompagne d'un projet "
          "d'écriture distinct et durable. Les simples changements de nom n'en ont pas ; les personas jouées dans "
          "l'univers habituel de l'artiste (Viktor Vaughn, Bobby Digital) ne s'écartent pas nettement ; les personas "
          "qui changent de genre musical ou d'équipe d'écriture (Snoop Lion, écrit à plusieurs mains) peuvent "
          "s'écarter sans être des hétéronymes ; et un hétéronyme comme Deltron, qui combine un personnage, un monde "
          "et une forme, s'écarte le plus. Pour séparer le personnage du projet, il faudrait comparer des albums "
          "concepts sans changement de nom à des personas sans album concept : c'est la principale piste ouverte."),
    ("h2", "Un continuum de l'hétéronymie"),
    ("p", "Nos résultats donnent une échelle au continuum proposé par Skorinkin et Orekhov "
          "(2023). À une extrémité, le nom-étiquette : Maître Gims devenu Gims, Snoop Doggy Dogg devenu Snoop Dogg, "
          "K.Dot devenu Kendrick Lamar ; aucun écart n'est détecté, comme pour les pseudonymes ordinaires de Gary. Au "
          "milieu, la persona jouée dans l'univers habituel de l'artiste : Viktor Vaughn, Bobby Digital, Dr. Dooom "
          "ou Dr. Octagon s'écartent peu de leur auteur, sans que l'écart soit établi. À l'autre extrémité, "
          "l'hétéronyme autonome : Deltron 3030 écrit aussi loin de Del qu'un autre artiste, de façon stable d'un "
          "album à l'autre, comme Ajar se détache de Gary et Caeiro ou Reis de Pessoa. Même là, l'auteur reste "
          "repérable : Del derrière Deltron, Gary derrière Ajar. La plume prêtée échappe à ce continuum, puisque le "
          "masque peut cacher un autre auteur ; le cas de Dinos montre qu'un même auteur peut produire l'écart observé "
          "entre web7 et Ziak, si bien que les deux lectures restent ouvertes."),
    ("h2", "Établi, hypothétique, extrapolé"),
    ("p", "Il faut séparer ce qui est établi de ce qui ne l'est pas. Sont établis, dans ces corpus et avec ce protocole : la faible "
          "reconnaissance d'une chanson seule ; l'absence d'écart détectable pour les changements de nom, ce qui "
          "n'équivaut à une absence d'écart que pour Snoop Doggy Dogg devenu Snoop Dogg ; l'écart robuste de "
          "Deltron 3030 ; et une préférence faible, dépendante des blocs retenus, pour deux auteurs dans le cas Ziak. "
          "Restent des hypothèses : que l'écart de Deltron tienne au personnage plutôt qu'à son projet narratif ; "
          "que les signaux non confirmés soient de vrais écarts ; que la proximité des suites de caractères sur la "
          "dernière période de Ziak reflète une contribution de web7. Seraient des extrapolations : conclure que les "
          "hétéronymes transforment toujours l'écriture (un seul cas établi dans le rap), que les changements de nom "
          "ne la changent jamais (des écarts modérés restent possibles), ou que web7 n'écrit pas pour Ziak."),
    ("h2", "Leçons de méthode"),
    ("p", "Une comparaison naïve, sans placebos ni correction, faisait apparaître six écarts "
          "forts (dont WZRD, Snoop Lion et Peter Punk) ; une comparaison appariée et corrigée n'en confirme qu'un "
          "nettement, Deltron 3030, et un autre de justesse, porté par le vocabulaire (le retour de Snoop Dogg). La qualité des données compte autant : les quasi-doublons du corpus américain (rééditions "
          "datées de leur réédition) modifiaient l'âge de certains textes et la distance entre blocs ; leur retrait "
          "change les conclusions secondaires sur Snoop Lion et Dr. Octagon, mais pas celle sur Deltron 3030 (section 5). Juger d'un changement d'écriture demande donc des "
          "placebos de même structure, une correction des tests multiples, une calibration sur des auteurs connus, "
          "assez de texte, et un corpus vérifié. Les crédits rappellent enfin qu'une persona peut changer d'auteurs : "
          "Snoop Lion et mgk mobilisent d'autres plumes (tableau A2)."),
    ("h2", "Limites"),
    ("p", "Cette étude a plusieurs limites. Les cas sont peu nombreux et plusieurs phases sont trop courtes. La mesure principale a été "
          "choisie après exploration, et la validation séparée par artiste réutilise les témoins qui ont servi à "
          "mettre au point le protocole : seule une validation sur des données neuves permettrait de parler d'analyse "
          "confirmatoire. Les marges d'équivalence sont des conventions. La validité des valeurs p repose sur "
          "l'échangeabilité entre cas et témoins de même structure ; les placebos sont appariés sur la structure "
          "temporelle, la variabilité et le registre, mais pas sur le sous-genre, les producteurs ou les "
          "collaborations, faute d'étiquettes pour les témoins. Les intervalles de confiance ignorent la dépendance "
          "entre blocs d'un même album. Les featurings ne sont pas exclus du corpus américain, et les transcriptions "
          "de Genius varient. Pour Ziak, la vérité de référence est inconnue et H3 n'est calibrée que par des "
          "repères ; pour Pessoa et Gary, les témoins sont trop peu nombreux pour des placebos."),
    ("h2", "Perspectives"),
    ("p", "Quatre extensions renforceraient ces résultats : une validation sur un corpus neuf, "
          "collecté après la mise au point du protocole ; davantage de témoins littéraires, en particulier plusieurs "
          "romans par auteur ; la prise en compte des albums et des collaborations, par un bootstrap par album et des "
          "crédits complets ; et, pour le rap français, un recensement des personas documentées, encore rares dans "
          "notre corpus."),
    ("h2", "Reproductibilité"),
    ("p", "Le code, les résultats, les placebos et les distributions de calibration sont dans le "
          "dossier Heteronymes/ du dépôt public du projet (https://github.com/Tasswest/CPES2027), avec un guide "
          "(README.md) et les graines aléatoires. Les paroles et les romans ne sont pas redistribués, mais les comptes "
          "par bloc (suites de caractères, mots fréquents, mots outils) le sont : ils redonnent les résultats des "
          "analyses principales et du test Ziak / web7 à §10^{-13}§ près. Le corpus américain se reconstruit depuis "
          "le jeu public, dont les empreintes SHA-256 sont vérifiées. Environnement : Python 3.9, NumPy 1.26.4, "
          "pandas 2.3.3, scikit-learn 1.3.0, SciPy 1.13.1. Une archive pérenne avec un identifiant DOI reste à créer."),

    ("h", "Conclusion"),
    ("p", "Un changement de nom ne s'accompagne pas nécessairement d'une transformation stylistique mesurable. Parmi "
          "les dix-huit comparaisons examinées dans le rap, aucun simple changement de nom ne produit d'écart "
          "détectable, et seul le projet Deltron 3030 présente un écart robuste et durable, sans qu'on puisse "
          "séparer entièrement l'effet du personnage de celui du projet narratif. Appliquée à Pessoa et à Gary, la "
          "même mesure retrouve des hétéronymes qui s'écartent de leur auteur, mais sans s'en détacher : Gary reste le "
          "plus proche d'Ajar, et Pessoa ne s'éloigne pas plus de lui-même qu'un poète d'un recueil à l'autre. Le cas "
          "Ziak montre enfin la difficulté de conclure sur l'identité d'une plume à partir des seules distances : les "
          "textes donnent des indices, jamais une identité."),
    ("p", "La contribution principale de l'étude est un cadre de comparaison qui replace chaque écart dans la "
          "variabilité ordinaire des auteurs plutôt que de l'interpréter isolément. Il manquait aux études de cas "
          "littéraires ; le rap, avec ses changements de nom nombreux et datés, permet de le construire. Des "
          "validations sur de nouveaux corpus, mieux contrôlés pour le genre, le thème et les collaborations, "
          "diront dans quelle mesure il caractérise une autonomie propre aux hétéronymes."),

    ("refs", [
        "Brennan, M., Afroz, S. et Greenstadt, R. (2012). Adversarial stylometry: Circumventing authorship recognition "
        "to preserve privacy and anonymity. ACM Transactions on Information and System Security, 15(3).",
        "Burrows, J. (2002). 'Delta': a measure of stylistic difference and a guide to likely authorship. Literary "
        "and Linguistic Computing, 17(3), 267–287.",
        "carlosgdcj (s. d.). Genius Song Lyrics with Language Information [jeu de données]. Kaggle. "
        "https://www.kaggle.com/datasets/carlosgdcj/genius-song-lyrics-with-language-information",
        "Eder, M. (2015). Does size matter? Authorship attribution, small samples, big problem. Digital Scholarship "
        "in the Humanities, 30(2), 167–182.",
        "Evert, S., Proisl, T., Jannidis, F., Reger, I., Pielström, S., Schöch, C. et Vitt, T. (2017). Understanding "
        "and explaining Delta measures for authorship attribution. Digital Scholarship in the Humanities, 32(suppl. 2), ii4–ii16.",
        "Gary, R. (1981). Vie et mort d'Émile Ajar. Paris, Gallimard.",
        "Génération (2023, 4 avril). Ziak : 7 Jaws/Web 7 se cache-t-il sous le masque ? Sa réponse cash ! "
        "https://generations.fr/news/musique/72742/ziak-7-jaws-web-7-se-cache-t-il-sous-le-masque-sa-reponse-cash",
        "Holm, S. (1979). A simple sequentially rejective multiple test procedure. Scandinavian Journal of "
        "Statistics, 6(2), 65–70.",
        "Koppel, M. et Winter, Y. (2014). Determining if two documents are written by the same author. Journal of "
        "the Association for Information Science and Technology, 65(1), 178–187.",
        "Lakens, D. (2017). Equivalence tests: A practical primer for t tests, correlations, and meta-analyses. "
        "Social Psychological and Personality Science, 8(4), 355–362.",
        "regicid (s. d.). LRFAF : corpus de paroles de rap français [jeu de données]. Hugging Face. "
        "https://huggingface.co/datasets/regicid/LRFAF",
        "Sapkota, U., Solorio, T., Montes-y-Gómez, M., Bethard, S. et Rosso, P. (2014). Cross-topic authorship "
        "attribution: Will out-of-topic data help? Proceedings of COLING 2014, 1228–1237.",
        "Skorinkin, D. et Orekhov, B. (2023). Hacking stylometry with multiple voices: Imaginary writers can override "
        "authorial signal in Delta. Digital Scholarship in the Humanities, 38(3), 1247–1266.",
        "Smith, P. W. H. et Aldridge, W. (2011). Improving authorship attribution: Optimizing Burrows' Delta method. "
        "Journal of Quantitative Linguistics, 18(1), 63–88.",
        "Stamatatos, E. (2009). A survey of modern authorship attribution methods. Journal of the American Society "
        "for Information Science and Technology, 60(3), 538–556.",
        "Stamatatos, E. (2013). On the robustness of authorship attribution based on character n-gram features. "
        "Journal of Law and Policy, 21(2), 421–439.",
        "theelderemo (2026). Genius English Song Lyrics – Cleaned & Deduplicated [jeu de données, licence MIT]. "
        "Hugging Face. doi:10.57967/hf/7978. https://huggingface.co/datasets/theelderemo/genius-lyrics-cleaned",
        "Tirvengadum, V. (1998). Linguistic fingerprints and literary fraud. Computing in the Humanities Working "
        "Papers, A.9. https://chwp.arts.ubc.ca/tirven/tirv1.htm",
        "Westfall, P. H. et Young, S. S. (1993). Resampling-Based Multiple Testing: Examples and Methods for p-Value "
        "Adjustment. New York, Wiley.",
    ]),

    ("annexe", "Annexe"),
    ("table", ["Comparaison", "Blocs", "Effet", "IC 95 %", "IC 90 %", "Seuil", "p max-T", "p Holm", "Écart", "Équiv."],
     TABLEAU_COMPLET,
     "Tableau A1. Résultats détaillés (mesure principale, blocs de 1 500 mots, option 1). Seuil : 95e centile des "
     "placebos appariés (mesure principale), qui indique la sensibilité de la comparaison. p max-T : test de « au "
     "moins une des quatre mesures s'écarte ». Écart, Équiv. : décisions du tableau 5. Classement par type : nom "
     "seul, persona successive, hétéronyme simultané.",
     "@{}>{\\raggedright\\arraybackslash}p{4.6cm}ccccccccc@{}"),
    ("table", ["Persona", "Crédits d'écriture", "Lecture"], CREDITS,
     "Tableau A2. Crédits d'écriture relevés sur Wikipédia le 2 décembre 2026 (détail et sources : credits_albums.csv)."),
    ("table", ["Mot", "Catégorie", "Plus fréquent chez", "Écart (z)", "Part de l'effet"], TABLEAU_MOTS,
     "Tableau A3. Les quinze mots outils qui contribuent le plus à l'écart entre Deltron 3030 et Del (mesure "
     "principale). Écart (z) : différence des fréquences standardisées moyennes, Deltron moins Del. Part de l'effet : "
     "contribution du mot à l'effet de l'équation (2), dérive ignorée (deltron_mots.py).",
     "@{}l>{\\raggedright\\arraybackslash}Xccc@{}"),

]


# ------------------------------------------------------------------ titres d'œuvres en italique
# Appliqué à tout le texte (résumé, paragraphes, tableaux, légendes, références), sauf aux formules.
import re as _re
TITRES = ["Vie et mort d'Émile Ajar", "L'Angoisse du roi Salomon", "Rue des Boutiques Obscures",
          "Gaspard, Melchior et Balthazar", "Les Racines du ciel", "La Vie devant soi", "Les Cerfs-volants",
          "Le Roi des Aulnes", "Des bleus à l'âme", "Clair de femme", "Gros-Câlin", "Essonne History X",
          "Akimbo", "Chrome"]
_MOTIF = _re.compile(r"(?<![\w*])(" + "|".join(_re.escape(t) for t in TITRES) + r"|Pseudo(?= \(1976\)))(?![\w*])")


def _ital(x):
    if isinstance(x, str):
        return _MOTIF.sub(r"*\1*", x)
    if isinstance(x, list):
        return [_ital(v) for v in x]
    return x


RESUME = _ital(RESUME)
BLOCS = [b if b[0] == "eq" else tuple(_ital(v) for v in b) for b in BLOCS]
