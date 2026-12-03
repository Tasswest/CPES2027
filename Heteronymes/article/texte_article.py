"""Texte de l'article, sous forme de blocs communs aux versions LaTeX et Word.

Troisième version (4 décembre 2026), après la seconde relecture : structure autour de Ziak,
expérience Ziak / web7, attribution à 100 tirages, sensibilité aux blocs et aux marges.
Tous les chiffres sont lus dans Heteronymes/resultats/ au moment de la génération.
"""
from pathlib import Path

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


def _tableau_complet():
    lignes = []
    for c, suffixe in [("fr", " (fr)"), ("en", "")]:
        for x in ROB[c].itertuples():
            sep = " / " if x.mode == "simultane" else " → "
            ic95 = f"[{_num(x.ic95_bas)} ; {_num(x.ic95_haut)}]" if pd.notna(x.ic95_bas) else "–"
            ic90 = f"[{_num(x.ic90_bas)} ; {_num(x.ic90_haut)}]" if pd.notna(x.ic90_bas) else "–"
            v = {"non informatif": "non informatif", "écart détecté (corrigé)": "**écart détecté**",
                 "équivalent (|effet| < 0,5)": "équivalent à 0"}.get(x.verdict, "indéterminé")
            lignes.append((x.type, [f"{x.phase_a}{sep}{x.phase_b}{suffixe}", f"{x.n_blocs_a}/{x.n_blocs_b}",
                                    _num(x.effet), ic95, ic90, _num(x.seuil95_placebos), _p(x.p_maxT),
                                    _p(x.p_holm_maxT), v]))
    lignes.sort(key=lambda t: t[0])
    return [l for _, l in lignes]


def _synthese():
    r = pd.concat([ROB["fr"], ROB["en"]], ignore_index=True)
    sugg = r[(r.verdict == "indéterminé") & (r.p_maxT < 0.01)]
    cat = [("Écart détecté après correction", r[r.verdict.str.startswith("écart")]),
           ("Suggestif (p max-T < 0,01, non significatif après Holm)", sugg),
           ("Équivalent à une absence d'effet (marge 0,5)", r[r.verdict.str.startswith("équivalent")]),
           ("Indéterminé", r[(r.verdict == "indéterminé") & ~r.index.isin(sugg.index)]),
           ("Non informatif (phase de moins de 3 blocs)", r[r.verdict == "non informatif"])]
    out = []
    for nom, g in cat:
        noms = ", ".join(sorted({x.phase_b if x.mode == "simultane" else f"{x.phase_a} → {x.phase_b}"
                                 for x in g.itertuples()}))
        out.append([nom, str(len(g)), noms])
    return out


TABLEAU_COMPLET = _tableau_complet()
SYNTHESE = _synthese()

TITRE = "Changer de nom, changer de plume ?"
SOUS_TITRE = "Ce que la stylométrie peut dire des pseudonymes du rap, et du cas Ziak"
ENTETE = "PSEUDONYMES  •  STYLOMÉTRIE DU RAP"
DATE = "Manuscrit de recherche exploratoire  •  troisième version, 4 décembre 2026"

RESUME = (
    "Peut-on reconnaître une plume derrière un personnage musical, et quand une transformation artistique "
    "rend-elle cette reconnaissance impossible ? Nous partons d'une rumeur : les textes du rappeur masqué Ziak "
    "seraient écrits par web7. Trois résultats en découlent. D'abord, une chanson seule ne suffit pas à "
    f"reconnaître son auteur : elle le désigne au premier rang dans {_pct(att('fr', 'chronologique', 1))} à "
    f"{_pct(att('en', 'meme_periode', 1))} des cas selon la langue et la période. Ensuite, sur dix-huit "
    "changements de nom ou de persona, comparés à des milliers de placebos de même structure, un seul déplace "
    "nettement l'écriture après correction des tests multiples : le projet de science-fiction Deltron 3030 de "
    "Del the Funky Homosapien. Les simples changements de nom ne présentent aucun écart détectable, sans "
    "qu'on puisse exclure des écarts modérés. Enfin, appliquée à Ziak, la même méthode ne place jamais web7 "
    "parmi les candidats les plus proches, et l'écart observé est plus typique de deux auteurs différents que "
    "d'un même auteur. Ce résultat ne réfute pas l'hypothèse : une plume peut se transformer, comme le montre "
    "Deltron 3030. Les analyses sont exploratoires."
)
MOTS_CLES = ("Mots clés : stylométrie ; attribution d'auteur ; pseudonymes ; hétéronymes ; rap ; Ziak ; "
             "tests de permutation ; rapport de vraisemblance.")

# Blocs : ("h", titre) · ("p", texte, ** pour le gras) · ("table", entêtes, lignes, note[, spec LaTeX])
#         · ("fig", chemin, légende) · ("encadre", titre, éléments) · ("annexe", titre) · ("refs", liste)
BLOCS = [
    ("h", "Le mystère Ziak"),
    ("p", "En 2020, un rappeur cagoulé, Ziak, sort de nulle part avec une écriture déjà sûre d'elle. Son identité "
          "n'est pas connue publiquement. En avril 2023, la presse musicale relaie une théorie d'internautes : web7, "
          "anciennement 7 Jaws, écrirait les textes, Seezy produirait la musique et Mikeysem porterait le masque "
          "(Génération, 2023). L'article la présente comme une hypothèse ; interrogé en direct, web7 a refusé d'en "
          "parler, sans confirmer ni démentir. Rien, à notre connaissance, ne l'établit."),
    ("p", "Cette rumeur dissocie trois rôles que l'on confond souvent : celui qui interprète, celui qui produit "
          "et celui qui écrit. Seul le dernier laisse une trace dans les paroles. La stylométrie, qui compare des "
          "habitudes d'écriture (petits mots, constructions, suites de lettres), ne peut donc pas dire qui porte "
          "le masque. Elle peut au mieux dire si les textes de Ziak sont **compatibles** avec ceux de web7."),
    ("p", "Avant de poser cette question, il faut vérifier deux présupposés. Le premier est que l'on sait "
          "reconnaître une plume à partir de quelques chansons. Le second est qu'un auteur qui change de nom ou "
          "de personnage garde une écriture reconnaissable. Le rap offre un terrain rare pour tester ce second "
          "point : les changements de pseudonyme y sont fréquents et datés, et certains artistes mènent des "
          "personas en parallèle, à la manière des hétéronymes de Pessoa. Sur Pessoa, Skorinkin et Orekhov (2023) "
          "ont montré que des hétéronymes développés peuvent tromper le Delta de Burrows, alors que de simples "
          "pseudonymes ne le trompent pas."),
    ("p", "Nous distinguons trois situations : le **changement de nom seul** (Maître Gims devient Gims), la "
          "**persona successive**, qui remplace l'ancienne identité pour un temps ou pour de bon (Disiz la Peste "
          "devient Disiz Peter Punk, puis Disiz), et l'**hétéronyme simultané**, mené en parallèle du nom habituel "
          "(MF DOOM publie aussi sous le nom de Viktor Vaughn, personnage distinct, dans les mêmes années). L'article "
          "suit trois étapes : peut-on reconnaître une plume ? une persona la déplace-t-elle ? les textes de Ziak "
          "sont-ils compatibles avec ceux de web7 ?"),

    ("h", "Données"),
    ("p", "Le **corpus français** est le corpus strict du projet, issu des archives LRFAF (regicid, s. d.) et "
          "Genius. Les featurings y sont traités de deux façons : l'**option 1** retire tout titre avec un invité "
          "identifié ; l'**option 2** garde ces titres mais en retire les couplets des invités. Les deux options "
          "concordent ; sauf mention, les chiffres sont ceux de l'option 1. Les notices éditoriales de Genius sont "
          "retirées, les noms et alias des artistes masqués, les élisions et la négation normalisées. Les refrains "
          "sont gardés tels qu'ils sont transcrits. Quatre artistes y ont changé de nom avec assez de textes de part "
          "et d'autre : Gims, Dinos, Ateyaba (ex-Joke) et Disiz."),
    ("p", "Le **corpus américain** provient d'un jeu de données publié, dérivé de Genius (theelderemo, 2026). "
          "Nous en gardons le rap et les pages des cas. Cette version a perdu les crédits d'invités : les featurings "
          "n'ont pas pu être exclus. Les balises de section sont retirées, le texte mis en minuscules et la "
          "ponctuation supprimée. Une persona y correspond à sa propre page Genius (Viktor Vaughn, Dr. Octagon, "
          "Snoop Lion…), sauf Bobby Digital, K.Dot, Common Sense, Snoop Doggy Dogg et mgk, repérés par les années "
          "de sortie. Les témoins sont les pages solo les plus fournies, hors groupes et personas connues."),
    ("p", "Les textes de **Ziak** (2020-2025) et de **web7** sont nettoyés par la même chaîne que le corpus "
          "français, titres avec invités exclus. La référence principale de web7 réunit ses textes antérieurs à "
          "l'apparition de Ziak (2016-2019). Les titres de web7 rangés dans un album de Ziak devaient être retirés ; "
          "aucun ne restait après le filtre des invités."),
    ("table", ["", "Français", "Américain"],
     [["Artistes témoins (sans changement de nom)", "305 (option 1) ; 308 (option 2)", "150"],
      ["Candidats de l'expérience d'attribution (≥ 16 chansons)", "285 (option 1) ; 305 (option 2)", "150"],
      ["Comparaisons de changements de nom ou de persona", "5", "13"],
      ["Blocs de textes de 1 500 mots ou plus (médiane 1 770)", "5 300 (option 1) ; 6 434 (option 2)", "15 367"],
      ["Ziak : blocs 2020-2022 / 2023 / 2024-2025", "7 / 5 / 6", "–"],
      ["web7 : blocs 2016-2019 / 2020-2023", "10 / 8", "–"],
      ["Featurings", "titres exclus (option 1) ou couplets d'invités retirés (option 2)", "non exclus"]],
     "Tableau 1. Les corpus."),

    ("h", "Méthode"),
    ("fig", "figure_1_protocole.png",
     "Figure 1. Le protocole. Chaque cas est comparé, près de la transition, à des fenêtres de même structure "
     "prises chez des artistes qui n'ont pas changé de nom."),
    ("p", "**Blocs et distances.** Chaque carrière est découpée en blocs chronologiques de chansons entières, "
          "d'au moins 1 500 mots (médiane 1 770, trois chansons) ; les dernières chansons qui ne remplissent pas un "
          "bloc sont écartées, et un bloc ne traverse jamais un changement de nom. La distance entre deux blocs est "
          "mesurée de quatre façons : le Cosine Delta sur 2 000 suites de trois caractères (Smith et Aldridge, 2011 ; "
          "Evert et al., 2017), le Delta de Burrows sur les 300 mots les plus fréquents (Burrows, 2002), le même "
          "Delta restreint à une liste fermée de mots outils, et ce Delta sans pronoms personnels ni possessifs. "
          "Cette dernière mesure, qui ignore le thème et l'adresse des chansons, est la **mesure principale**. Elle "
          "a été choisie après une première exploration : les analyses ne sont donc pas préenregistrées, et la "
          "correction porte sur les quatre mesures."),
    ("p", "**Statistique.** Pour deux ensembles de blocs A (avant, ou nom habituel) et B (après, ou persona), avec "
          "d la distance, y l'année d'un bloc et b la pente de dérive, on calcule base = moyenne, sur les paires de "
          "blocs d'une même phase, de d − b·|Δy| ; l'effet est la moyenne, sur les paires qui traversent la "
          "transition, de d − base − b·|Δy|, divisée par une échelle s. L'échelle vaut la distance médiane entre "
          "artistes contemporains (± 2 ans) moins la distance typique au sein d'un artiste : **0** correspond à deux "
          "blocs d'un même artiste à la même époque, **1** à deux artistes différents. La pente b vient d'une "
          "régression de la distance sur l'écart en années chez les témoins, avec un effet fixe par artiste. Chaque "
          "comparaison n'utilise qu'au plus six blocs de chaque côté, les plus proches de la transition."),
    ("p", "**Placebos appariés et inférence.** L'unité d'inférence est la comparaison entière ; les paires de blocs "
          "ne sont jamais traitées comme indépendantes. Pour chaque cas, on prélève chez les témoins jusqu'à 4 000 "
          "fenêtres de même structure : même nombre de blocs de part et d'autre et écart temporel voisin (à "
          "1,5 an ou 50 % près) pour un changement successif ; répartition aléatoire des blocs d'une fenêtre de "
          "carrière entre deux groupes de mêmes tailles pour un hétéronyme simultané. Tous les témoins ayant "
          "assez de blocs sont utilisés, et les fenêtres d'une même carrière peuvent se recouvrir. Ce dispositif "
          "suppose que, hors changement de nom, le cas se comporte comme un témoin de même structure. Une "
          "procédure max-T (Westfall et Young, 1993) corrige pour les quatre mesures en préservant leur corrélation, "
          "puis la méthode de Holm (1979) pour les comparaisons de chaque corpus."),
    ("p", "**Incertitude, équivalence, sensibilité.** Un intervalle de confiance est obtenu par bootstrap des blocs "
          "dans chaque phase, seulement si chaque phase compte au moins trois blocs. L'équivalence à une absence "
          "d'effet est testée par deux tests unilatéraux (Lakens, 2017), soit un intervalle à 90 % contenu dans la "
          "marge, pour trois marges : 0,25, 0,5 et 0,75. Les résultats sont recalculés avec des blocs de 750 et "
          "3 000 mots, avec trois autres modèles de dérive (logarithmique, pente propre à l'artiste, aucune "
          "correction), et avec des placebos appariés aussi sur la variabilité interne de l'artiste."),
    ("encadre", "Comment lire les résultats", [
        "**Effet 0** : l'écart est celui de deux blocs d'un même artiste à la même époque.",
        "**Effet 1** : l'écart est celui de deux artistes différents de la même époque.",
        "**Écart détecté** : l'effet dépasse ses placebos, après correction pour les quatre mesures et les "
        "comparaisons multiples.",
        "**Indéterminé** : aucun écart n'est détecté, mais l'intervalle est trop large pour conclure que les styles "
        "sont identiques.",
        "**Équivalent à 0** : l'intervalle à 90 % reste entre −0,5 et 0,5 ; l'écart, s'il existe, est petit.",
        "**Non informatif** : une phase compte moins de trois blocs ; seul un écart très grand serait détectable.",
    ]),

    ("h", "Peut-on reconnaître une plume ?"),
    ("p", "Pour chaque artiste témoin, une moitié de ses chansons sert de référence et l'autre de réserve de tests, "
          "sans aucune chanson commune. Deux protocoles sont comparés : **diachronique** (référence = première moitié "
          "de carrière, tests = seconde moitié) et **contemporain** (carrière mélangée au hasard puis coupée en deux). "
          "On tire 1, 2, 4 ou 8 chansons de la réserve, réunies en un seul texte, et on classe tous les artistes par "
          "Cosine Delta ; le vocabulaire et la standardisation sont appris sur les seules références. L'expérience est "
          "répétée 100 fois ; les intervalles sont obtenus par bootstrap des artistes."),
    ("fig", "figure_2_attribution.png",
     "Figure 2. Part des requêtes où le bon artiste est classé premier, selon le nombre de chansons (100 tirages ; "
     "bandes : intervalles de confiance à 95 % par bootstrap des artistes)."),
    ("p", f"**Une chanson ne suffit pas.** Avec une seule chanson (environ 500 mots), le bon artiste est premier dans "
          f"{_pct(att('fr', 'chronologique', 1))} des cas en français en diachronique, "
          f"{_pct(att('fr', 'meme_periode', 1))} en contemporain ; {_pct(att('en', 'chronologique', 1))} et "
          f"{_pct(att('en', 'meme_periode', 1))} en anglais. Avec huit chansons (4 000 mots), ces taux montent à "
          f"{_pct(att('fr', 'chronologique', 8))}, {_pct(att('fr', 'meme_periode', 8))}, "
          f"{_pct(att('en', 'chronologique', 8))} et {_pct(att('en', 'meme_periode', 8))}. Le français, avec deux fois "
          f"plus de candidats, est plus difficile ; l'option 2 donne des taux voisins "
          f"({_pct(att('fr2', 'chronologique', 1))} pour une chanson, {_pct(att('fr2', 'chronologique', 8))} pour huit). "
          "Ces chiffres sont optimistes : l'artiste cherché est toujours dans la liste. Certains artistes sont en outre "
          "peu reconnaissables par nature : Gims n'est retrouvé qu'au rang 39 à partir de ses propres titres de la même "
          "période, quand le témoin typique l'est au rang 4 à 5."),

    ("h", "Changer de nom ou de persona déplace-t-il l'écriture ?"),
    ("table", ["Conclusion", "Nombre", "Comparaisons"], SYNTHESE,
     "Tableau 2. Synthèse des dix-huit comparaisons (mesure principale, blocs de 1 500 mots, option 1). Le détail "
     "figure en annexe (tableau A1).",
     ">{\\raggedright\\arraybackslash}p{4.4cm}c>{\\raggedright\\arraybackslash}X"),
    ("p", f"**Un seul écart est détecté : Deltron 3030.** Face aux blocs contemporains de Del the Funky Homosapien, "
          f"l'écriture de Deltron 3030 s'écarte de {_num(DEL.effet)} (IC 95 % [{_num(DEL.ic95_bas)} ; {_num(DEL.ic95_haut)}]), "
          f"au-delà de la distance entre deux artistes, avec une valeur p de Holm de {_num(DEL.p_holm_maxT, 3)}. Les "
          f"quatre mesures concordent (caractères {_num(DEL.effet_cosine_delta_car3)}, mots fréquents "
          f"{_num(DEL.effet_burrows_delta_mots)}, mots outils {_num(DEL.effet_burrows_mots_outils)}), comme les quatre "
          f"modèles de dérive ({_num(min(DEL_DERIVES))} à {_num(max(DEL_DERIVES))}), les trois tailles de blocs (p de Holm "
          f"{_num(DEL_750.p_holm_maxT, 3)} à 750 mots, {_num(DEL_3000.p_holm_maxT, 3)} à 3 000) et les placebos "
          f"appariés en variabilité ({_num(DEL.p_holm_maxT_variabilite, 3)}). Les crédits désignent Del comme parolier ; "
          "son seul co-auteur crédité est le producteur, Dan the Automator (tableau A2). Ce que l'analyse établit est un "
          "écart d'écriture ; qu'il soit causé par l'autonomie du personnage plutôt que par l'univers de science-fiction "
          "ou les contraintes narratives de l'album reste une hypothèse."),
    ("fig", "figure_3_effets.png",
     "Figure 3. Effet local de chaque comparaison (mesure principale). Point : effet ; trait : intervalle de confiance "
     "à 95 % (au moins trois blocs par phase) ; bande grise : intervalle couvrant 90 % des placebos appariés de cette "
     "comparaison (du 5e au 95e centile). Symbole plein : écart significatif après correction."),
    ("p", f"**Les changements de nom ne présentent aucun écart détectable.** Aucun des cinq changements de nom seul, "
          f"ni le passage de Joke à Ateyaba (classé comme persona successive), ne dépasse ses placebos. Avec une marge de "
          f"0,5, seul Snoop Doggy Dogg devenu Snoop Dogg est équivalent à une absence d'effet (IC 90 % "
          f"[{_num(SNOOP.ic90_bas)} ; {_num(SNOOP.ic90_haut)}]) ; aucun cas ne l'est avec une marge de 0,25 ; avec 0,75, "
          "mgk, Viktor Vaughn et Bobby Digital le deviennent aussi. Pour les autres, l'intervalle reste trop large pour "
          "exclure un écart modéré : dans les limites de sensibilité du protocole, ils ne présentent pas d'écart "
          "détectable au-delà de la variabilité temporelle de référence."),
    ("p", f"**Trois écarts restent suggestifs.** Kool Keith face à Dr. Octagon (p max-T {_num(OCT.p_maxT, 3)}) et "
          f"Dr. Dooom ({_num(DOO.p_maxT, 3)}), et Snoop Lion face au Snoop Dogg revenu ({_num(RET.p_maxT, 3)}) ne "
          "survivent pas à la correction de Holm avec des blocs de 1 500 mots. Dr. Octagon devient significatif avec "
          f"des blocs de 3 000 mots ({_num(OCT_3000.p_holm_maxT, 3)}), Dr. Dooom et le retour de Snoop Dogg avec des "
          f"blocs de 750 mots ({_num(DOO_750.p_holm_maxT, 3)} et {_num(RET_750.p_holm_maxT, 3)}). Les phases d'un ou deux "
          "blocs (WZRD, Peter Punk, Delusional Thomas) ne sont pas informatives : leurs placebos dépassent 1,6 au "
          "95e centile."),

    ("h", "Retour à Ziak : les textes sont-ils compatibles avec ceux de web7 ?"),
    ("p", "Nous testons trois hypothèses : **H1**, une plume commune et peu transformée ; **H2**, des auteurs "
          "différents ; **H3**, une écriture collective, ou une plume commune transformée par le personnage, comme "
          "pour Deltron 3030. La stylométrie ne peut pas séparer H2 de H3 ; elle peut dire si les textes sont plus "
          "typiques de H1 ou de H2. La statistique est la même que précédemment, entre les blocs de web7 antérieurs "
          "à 2020 et six blocs de Ziak répartis sur 2020-2025."),
    ("p", f"**Test 1 : web7 n'est pas le candidat le plus proche.** Parmi {int(Z_RANG.loc[M, 'n_candidats'])} artistes "
          f"contemporains (au moins trois blocs depuis 2015, critère fixé avant le calcul), web7 se classe "
          f"{int(Z_RANG.loc[M, 'rang_web7'])}e avec la mesure principale, et entre "
          f"{int(Z_RANG.rang_web7.min())}e et {int(Z_RANG.rang_web7.max())}e avec les quatre mesures. En rééchantillonnant "
          f"les blocs de Ziak, son rang varie entre {int(Z_STAB['rang_q05'])} et {int(Z_STAB['rang_q95'])} (90 % des "
          "tirages), et il n'entre jamais dans les cinq premiers. Les premiers rangs changent d'une mesure à l'autre ; "
          "nous ne les interprétons pas comme des auteurs possibles."),
    ("p", f"**Test 2 : l'écart est plus typique de deux auteurs différents.** Nous comparons l'écart web7–Ziak "
          f"({_num(Z_CAL.loc[M, 'effet_observe'])}) à deux distributions de même structure prises chez les témoins : des "
          f"paires « même auteur » (deux périodes d'un témoin) et des paires « auteurs différents » (la seconde "
          f"contemporaine de Ziak). Il se situe au {Z_CAL.loc[M, 'percentile_meme_auteur'] * 100:.0f}e centile des "
          f"paires même auteur et au {Z_CAL.loc[M, 'percentile_auteurs_differents'] * 100:.0f}e des paires d'auteurs "
          f"différents (figure 4). Le rapport de vraisemblance, estimé par densités à noyau, est inférieur à 1 pour les "
          f"quatre mesures ({_num(LR.min())} à {_num(LR.max())}) : les données favorisent modérément H2 face à H1. Ce "
          "rapport mesure la force de l'observation ; ce n'est pas la probabilité que web7 soit l'auteur."),
    ("fig", "figure_4_ziak_web7.png",
     "Figure 4. Écart entre web7 (2016-2019) et Ziak (2020-2025), face aux paires « même auteur » et « auteurs "
     "différents » de même structure prises chez les témoins français. Repère : l'écart Del / Deltron 3030, mesuré "
     "dans le corpus américain (échelle propre à ce corpus, valeur indicative)."),
    ("p", f"**Test 3 : la méthode distingue bien les deux situations.** À cette quantité de texte, la statistique "
          f"sépare les paires même auteur des paires d'auteurs différents avec une AUC de {_num(Z_CAL['auc'].min())} à "
          f"{_num(Z_CAL['auc'].max())}. Sur des paires tenues à part, le rapport dépasse 1 pour "
          f"{_pct(Z_CTRL.iloc[0].part_LR_sup_1)} des paires même auteur et seulement {_pct(Z_CTRL.iloc[1].part_LR_sup_1)} "
          f"des paires d'auteurs différents. Les changements de nom français connus sont reconnus dans "
          f"{int((POS.LR > 1).sum())} cas sur {len(POS)} (rapport de {_num(POS.LR.min())} pour Dinos à "
          f"{_num(POS.LR.max())} pour Disiz)."),
    ("p", f"**Tests 4 et 5 : le résultat est stable, avec une exception.** Les quatre mesures donnent la même "
          f"conclusion. Période par période, l'écart avec web7 se situe entre le {PER_M.percentile_meme_auteur.min() * 100:.0f}e "
          f"et le {PER_M.percentile_meme_auteur.max() * 100:.0f}e centile des paires même auteur pour la mesure principale "
          "(Akimbo, Chrome, Essonne History X). Seule exception : avec les suites de caractères, la dernière période est "
          f"plus proche ({_num(EHX_CAR.effet)}, {EHX_CAR.percentile_meme_auteur * 100:.0f}e centile des paires même auteur). "
          "Cette période est aussi celle où Genius annote web7 parmi les auteurs de plusieurs titres ; la coïncidence "
          "est notable, mais elle ne repose que sur une mesure."),
    ("p", "**Que peut-on conclure ?** Les textes de Ziak ne présentent pas la proximité attendue d'une plume commune "
          "peu transformée avec web7 : H1 est défavorisée, sans être exclue. H3 reste ouverte : un auteur qui "
          "invente un personnage peut s'éloigner de son écriture plus encore que ne le font Ziak et web7, comme Del "
          "avec Deltron 3030. La stylométrie évalue la compatibilité d'une hypothèse d'écriture ; elle n'établit "
          "l'identité de personne."),

    ("h", "Analyses exploratoires"),
    ("p", "Une première version de l'étude comparait des phases entières à des coupures placebo non appariées. Elle "
          "faisait apparaître de forts écarts pour WZRD, Snoop Lion, Dr. Octagon et Peter Punk, que l'analyse appariée "
          "ne confirme pas. Les résultats qui suivent portent sur cette version et restent descriptifs. Chez les "
          "témoins, l'écart entre la moitié la plus chantée et la moitié la plus rappée d'une carrière (part de lignes "
          "répétées, mots par ligne) n'est que faiblement associé à l'écart de style (R² ≤ 0,06 dans une régression "
          "linéaire de l'effet sur l'écart de registre) : dans ce modèle, chanter davantage explique peu les écarts. "
          "Par ailleurs, les blocs de Viktor Vaughn, Dr. Dooom et Bobby Digital désignent leur auteur aux tout premiers "
          "rangs ; Delusional Thomas (voix et écriture volontairement déformées par Mac Miller ; Brennan et al., 2012), "
          "Snoop Lion et mgk le perdent. Les crédits d'écriture (tableau A2) montrent que Snoop Lion et mgk mobilisent "
          "d'autres auteurs."),

    ("h", "Discussion"),
    ("p", "La stylométrie ne mesure pas directement une identité : elle mesure des régularités textuelles, qui "
          "dépendent de l'auteur, mais aussi du projet et de ses contraintes. Nos résultats en montrent les deux faces. "
          "La plupart des changements de nom ne déplacent pas l'écriture de façon détectable, et les personnages joués "
          "dans l'univers habituel de l'artiste non plus. Mais un auteur peut, avec un projet conçu comme un monde à "
          "part, écrire aussi loin de lui-même qu'un autre artiste : Deltron 3030 en est le seul exemple établi ici."),
    ("p", "La principale leçon est méthodologique. Une comparaison naïve faisait apparaître six écarts forts ; une "
          "comparaison appariée et corrigée n'en confirme qu'un. Pour juger d'un changement d'écriture, ou d'une plume "
          "commune, il faut des références qui reproduisent la structure des données, une correction des tests "
          "multiples, une calibration sur des auteurs connus, et assez de texte : une ou deux chansons, ou une phase "
          "d'un seul bloc, ne permettent pas de conclure."),
    ("p", "**Limites.** Les cas sont peu nombreux et plusieurs phases sont trop courtes. La mesure principale a été "
          "choisie après exploration ; seule une validation sur des données indépendantes permettrait de parler "
          "d'analyse confirmatoire. Les marges d'équivalence sont des conventions, présentées à trois niveaux. Les "
          "placebos d'une même carrière se recouvrent, ce qui rend leur distribution plus irrégulière ; la validité "
          "des valeurs p repose sur l'échangeabilité entre cas et témoins de même structure. Le genre musical n'est "
          "contrôlé qu'indirectement (mots outils, registre), faute d'étiquettes de sous-genre pour les témoins. Les "
          "featurings ne sont pas exclus du corpus américain. Les crédits viennent de Wikipédia. Pour Ziak, la vérité "
          "de référence est inconnue, et la référence de web7 ne compte que dix blocs."),
    ("p", "**Reproductibilité.** Le code, les tableaux de résultats, les placebos et les distributions de calibration "
          "sont dans le dossier Heteronymes/ du dépôt du projet : pilote.py et noyau.py (blocs, distances), "
          "robustesse.py (analyse principale, graine 20261203, option --tmin), ziak_web7.py (graine 20261204), "
          "attribution_chanson.py, separation_genre.py, puis figures_article.py et generer_article.py. Chaque script "
          "se lance avec --corpus fr, fr2 ou en ; les paramètres sont rappelés en tête de chaque fichier. "
          "Environnement : Python 3.9, NumPy 1.26.4, pandas 2.3.3, scikit-learn 1.3.0, SciPy 1.13.1. Les paroles ne "
          "sont pas redistribuées. Une archive pérenne du code, avec un identifiant DOI, reste à créer."),

    ("h", "Conclusion"),
    ("p", "Une chanson ne suffit pas à reconnaître son auteur, et le temps brouille la piste. Les changements de nom "
          "étudiés ne laissent pas d'écart d'écriture détectable, sans qu'on puisse exclure des écarts modérés ; un "
          "seul projet-persona, Deltron 3030, déplace nettement l'écriture de son auteur. Appliquée à Ziak, la méthode "
          "ne trouve pas chez web7 la proximité attendue d'une plume commune, mais elle ne peut pas exclure une plume "
          "transformée ou partagée. Derrière un masque, les textes donnent des indices, jamais une identité."),

    ("refs", [
        "Brennan, M., Afroz, S. et Greenstadt, R. (2012). Adversarial stylometry: Circumventing authorship recognition "
        "to preserve privacy and anonymity. ACM Transactions on Information and System Security, 15(3).",
        "Burrows, J. (2002). 'Delta': a measure of stylistic difference and a guide to likely authorship. Literary "
        "and Linguistic Computing, 17(3), 267–287.",
        "carlosgdcj (s. d.). Genius Song Lyrics with Language Information [jeu de données]. Kaggle. "
        "https://www.kaggle.com/datasets/carlosgdcj/genius-song-lyrics-with-language-information",
        "Evert, S., Proisl, T., Jannidis, F., Reger, I., Pielström, S., Schöch, C. et Vitt, T. (2017). Understanding "
        "and explaining Delta measures for authorship attribution. Digital Scholarship in the Humanities, 32(suppl. 2), ii4–ii16.",
        "Génération (2023, 4 avril). Ziak : 7 Jaws/Web 7 se cache-t-il sous le masque ? Sa réponse cash ! "
        "https://generations.fr/news/musique/72742/ziak-7-jaws-web-7-se-cache-t-il-sous-le-masque-sa-reponse-cash",
        "Holm, S. (1979). A simple sequentially rejective multiple test procedure. Scandinavian Journal of "
        "Statistics, 6(2), 65–70.",
        "Lakens, D. (2017). Equivalence tests: A practical primer for t tests, correlations, and meta-analyses. "
        "Social Psychological and Personality Science, 8(4), 355–362.",
        "regicid (s. d.). LRFAF : corpus de paroles de rap français [jeu de données]. Hugging Face. "
        "https://huggingface.co/datasets/regicid/LRFAF",
        "Skorinkin, D. et Orekhov, B. (2023). Hacking stylometry with multiple voices: Imaginary writers can override "
        "authorial signal in Delta. Digital Scholarship in the Humanities, 38(3), 1247–1266.",
        "Smith, P. W. H. et Aldridge, W. (2011). Improving authorship attribution: Optimizing Burrows' Delta method. "
        "Journal of Quantitative Linguistics, 18(1), 63–88.",
        "theelderemo (2026). Genius English Song Lyrics – Cleaned & Deduplicated [jeu de données, licence MIT]. "
        "Hugging Face. doi:10.57967/hf/7978. https://huggingface.co/datasets/theelderemo/genius-lyrics-cleaned",
        "Westfall, P. H. et Young, S. S. (1993). Resampling-Based Multiple Testing: Examples and Methods for p-Value "
        "Adjustment. New York, Wiley.",
    ]),

    ("annexe", "Annexe"),
    ("table", ["Comparaison", "Blocs", "Effet", "IC 95 %", "IC 90 %", "Seuil", "p max-T", "p Holm", "Conclusion"],
     TABLEAU_COMPLET,
     "Tableau A1. Résultats détaillés (mesure principale, blocs de 1 500 mots, option 1). Seuil : 95e centile des "
     "placebos appariés, qui indique la sensibilité de la comparaison. Classement par type : nom seul, persona "
     "successive, hétéronyme simultané.",
     "@{}>{\\raggedright\\arraybackslash}p{3.4cm}ccccccc>{\\raggedright\\arraybackslash}X@{}"),
    ("table", ["Persona", "Crédits d'écriture", "Lecture"],
     [["Deltron 3030 (2000, 2013)", "Del + Dan the Automator (producteur), Kid Koala en 2013 ; Del crédité « lyricist »", "paroles de Del"],
      ["Dr. Octagon (1996, 2018)", "Kool Keith + Dan the Automator (producteur)", "paroles de Kool Keith"],
      ["WZRD (2012)", "Kid Cudi + Dot da Genius, son producteur habituel", "même équipe qu'en solo"],
      ["Snoop Lion (2013)", "5 à 14 auteurs par titre, dont Diplo, A. Rechtshaid, Angela Hunte ; un titre de Diane Warren seule", "écriture collective"],
      ["mgk (2020)", "Nick Long et Travis Barker sur presque tous les titres ; équipe différente en 2019", "nouvelle équipe"],
      ["Peter Punk (2010)", "aucun crédit publié trouvé", "inconnu"],
      ["Viktor Vaughn (2003)", "MF DOOM + ses producteurs", "même schéma, sans effet"]],
     "Tableau A2. Crédits d'écriture relevés sur Wikipédia le 2 décembre 2026 (détail et sources : credits_albums.csv)."),

]
