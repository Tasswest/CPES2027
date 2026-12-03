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


def _diff(x):
    return "oui" if x.p_holm_maxT < 0.05 else ("suggestif" if x.p_maxT < 0.01 else "non")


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
    ordre = {"oui": 0, "suggestif": 1, "non": 2}
    out = []
    for (dn, df_, eq), g in sorted(r.groupby(["donnees", "diff", "equiv"]),
                                   key=lambda t: (t[0][0] != "suffisantes", ordre[t[0][1]], t[0][2])):
        out.append([df_, eq, dn, str(len(g)), ", ".join(sorted(g.nom))])
    return out


TABLEAU_COMPLET = _tableau_complet()
SYNTHESE = _synthese()

TITRE = "Changer de nom, changer de plume ?"
SOUS_TITRE = "Ce que la stylométrie peut dire des pseudonymes du rap, et du cas Ziak"
ENTETE = "PSEUDONYMES  •  STYLOMÉTRIE DU RAP"
DATE = "Manuscrit de recherche exploratoire  •  quatrième version, décembre 2026"

RESUME = (
    "Peut-on reconnaître une plume derrière un personnage musical ? Partant d'une rumeur selon laquelle web7 "
    "écrirait les textes du rappeur masqué Ziak, nous menons trois expériences exploratoires sur deux corpus de rap : "
    "français (305 artistes témoins, 5 300 blocs de textes) et américain (150 témoins, 15 367 blocs). La mesure "
    "principale est un Delta de Burrows sur les mots outils sans pronoms, calculé entre blocs d'au moins 1 500 mots, "
    "corrigé de la dérive temporelle et comparé à des placebos de même structure pris chez les témoins. "
    f"(1) Une chanson seule désigne son auteur au premier rang dans {_pct(att('fr', 'chronologique', 1))} à "
    f"{_pct(att('en', 'meme_periode', 1))} des cas. (2) Sur dix-huit changements de nom ou de persona, un seul "
    "déplace nettement l'écriture après correction des tests multiples : Deltron 3030, de Del the Funky Homosapien, "
    "de façon stable sur deux albums ; des découpages artificiels de carrières par thème ou par registre "
    "n'atteignent cet écart que dans 2 cas sur 299. Les simples changements de nom ne présentent aucun écart "
    "détectable, sans qu'on puisse exclure des écarts modérés. (3) Pour Ziak, web7 n'est jamais parmi les cinq "
    f"candidats les plus proches, et le rapport de vraisemblance favorise faiblement deux auteurs différents "
    f"({_num(LR[M])} ; intervalle à 90 % par artiste [{_num(Z_INC['lr_boot_artistes_q05'])} ; "
    f"{_num(Z_INC['lr_boot_artistes_q95'])}]). Mais un changement de nom documenté, celui de Dinos, produit le même "
    "écart : les données n'excluent pas une plume commune transformée."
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
    ("p", "La question croise plusieurs littératures. L'attribution d'auteur (Stamatatos, 2009) devient fragile sur "
          "des textes courts (Eder, 2015) et quand le thème ou le genre diffère entre les textes de référence et les "
          "textes à attribuer (Stamatatos, 2013 ; Sapkota et al., 2014). La vérification d'auteur se demande si deux "
          "ensembles de textes ont le même auteur, sans liste fermée de candidats (Koppel et Winter, 2014) : c'est la "
          "question posée pour Ziak. La stylométrie adversariale montre enfin qu'un auteur peut masquer "
          "délibérément son style (Brennan et al., 2012). Une persona cumule ces difficultés : textes courts, "
          "changement de domaine et, parfois, volonté de se démarquer."),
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
    ("p", "**Statistique.** Soit A (avant, ou nom habituel) et B (après, ou persona) deux ensembles de blocs, §d_{ij}§ la "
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
    ("eq", r"s = \operatorname{med}_{\,a \neq a',\ |y_i - y_j| \le 2}\, d_{ij} \;-\; "
           r"\operatorname{med}_{a}\ \overline{\tilde d}_{a},",
     "(3)  s = médiane des distances entre blocs de témoins différents contemporains (± 2 ans) − médiane, sur les "
     "témoins, de leur distance intra-artiste corrigée moyenne"),
    ("p", "si bien que §E = 0§ correspond à deux blocs d'un même artiste à la même époque et §E = 1§ à deux artistes "
          f"différents. Pour la mesure principale, §b§ vaut {_num(PR['fr'].pente_b_par_an, 4)} par an en français et "
          f"{_num(PR['en'].pente_b_par_an, 4)} en anglais, et §s§ vaut {_num(PR['fr'].echelle_s, 3)} et "
          f"{_num(PR['en'].echelle_s, 3)}, pour des distances typiques d'environ 0,7 : la distance entre artistes ne "
          "dépasse que de 9 à 10 % celle au sein d'un artiste (toutes les mesures : parametres_effet.csv). L'échelle, estimée sur des dizaines de milliers de paires, est précise, mais elle amplifie "
          "les écarts : un effet de 1 correspond à moins de 10 % de variation de distance. §b§ et §s§ sont estimés une fois puis "
          "tenus fixes : leur incertitude n'est pas propagée dans les intervalles, mais les placebos utilisent les "
          "mêmes valeurs, si bien que le test reste valide conditionnellement à elles. Chaque comparaison n'utilise "
          "qu'au plus six blocs de chaque côté : les plus proches de la transition pour un changement successif ; "
          "pour un hétéronyme simultané, six blocs de la persona régulièrement espacés dans le temps et les six "
          "blocs du nom habituel les plus proches de leur année moyenne."),
    ("p", "**Placebos appariés et inférence.** L'unité d'inférence est la comparaison entière ; les paires de blocs "
          "ne sont jamais traitées comme indépendantes. Pour chaque cas, on prélève chez les témoins jusqu'à 4 000 "
          "fenêtres de même structure : même nombre de blocs de part et d'autre et écart temporel voisin (à "
          "1,5 an ou 50 % près) pour un changement successif ; répartition aléatoire des blocs d'une fenêtre de "
          "carrière entre deux groupes de mêmes tailles pour un hétéronyme simultané. Tous les témoins ayant "
          "assez de blocs sont utilisés. Ce dispositif suppose que, hors changement de nom, le cas se comporte comme "
          "un témoin de même structure. Pour chaque mesure §m§, l'effet est centré et réduit par la moyenne "
          "§\\mu_m§ et l'écart-type §\\sigma_m§ de ses placebos ; la statistique max-T (Westfall et Young, 1993) et "
          "sa valeur p unilatérale sont"),
    ("eq", r"T = \max_{m} \frac{E_m - \mu_m}{\sigma_m}, \qquad "
           r"p_{\max T} = \frac{1 + \#\{k : T^{(k)} \ge T\}}{1 + K},",
     "(4)  T = max sur les mesures m de (Em − μm)/σm ;  p max-T = (1 + nombre de placebos k avec T(k) ≥ T) / (1 + K)"),
    ("p", "où §T^{(k)}§ est la même statistique calculée sur le placebo §k§ parmi §K§. Cette valeur p teste "
          "l'hypothèse « au moins une des quatre mesures s'écarte » en tenant compte de leur corrélation ; la "
          "correction de Holm (1979) est ensuite appliquée aux comparaisons de chaque corpus. Deux contrôles "
          "s'ajoutent : une version où chaque témoin pèse autant, quel que soit le nombre de fenêtres, qui se "
          "recouvrent, qu'il fournit ; une version où les placebos sont aussi appariés sur l'écart de registre "
          "(part de lignes répétées, mots par ligne) entre les deux côtés."),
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
     "bandes : intervalles de confiance à 95 % par bootstrap des artistes). Les deux corpus n'ont pas le même nombre "
     "de candidats : les taux ne sont pas directement comparables entre langues."),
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
    ("table", ["Écart détecté", "Équivalent à 0", "Données", "N", "Comparaisons"], SYNTHESE,
     "Tableau 2. Synthèse des dix-huit comparaisons (mesure principale, blocs de 1 500 mots, option 1), selon trois "
     "décisions distinctes. Écart détecté : max-T puis Holm < 0,05 (« suggestif » : p max-T < 0,01 sans "
     "correction de Holm). Équivalent à 0 : test d'équivalence avec une marge de 0,5 (« – » : non testable, "
     "phase de moins de trois blocs). Détail en annexe (tableau A1).",
     "ccc c>{\\raggedright\\arraybackslash}X"),
    ("p", f"**Un seul écart est détecté : Deltron 3030.** Face aux blocs contemporains de Del the Funky Homosapien, "
          f"l'écriture de Deltron 3030 s'écarte de {_num(DEL.effet)} (IC 95 % [{_num(DEL.ic95_bas)} ; {_num(DEL.ic95_haut)}]), "
          f"au-delà de la distance entre deux artistes, avec une valeur p de Holm de {_num(DEL.p_holm_maxT, 3)}. Les "
          f"quatre mesures concordent (caractères {_num(DEL.effet_cosine_delta_car3)}, mots fréquents "
          f"{_num(DEL.effet_burrows_delta_mots)}, mots outils {_num(DEL.effet_burrows_mots_outils)}), comme les quatre "
          f"modèles de dérive ({_num(min(DEL_DERIVES))} à {_num(max(DEL_DERIVES))}), les trois tailles de blocs (p de Holm "
          f"{_num(DEL_750.p_holm_maxT, 3)} à 750 mots, {_num(DEL_3000.p_holm_maxT, 3)} à 3 000), les placebos "
          f"appariés en variabilité ({_num(DEL.p_holm_maxT_variabilite, 3)}) ou en registre "
          f"({_num(AUD_EN.loc['Deltron 3030', 'p_holm_maxT_registre_apparie'], 3)}), et la pondération par artiste. Les "
          "crédits désignent Del comme parolier ; son seul co-auteur crédité est le producteur, Dan the Automator "
          "(tableau A2). Les quatre mesures ne sont pas quatre preuves indépendantes : sur les placebos, leurs "
          f"corrélations de rang vont de {_num(min(COR_CAR_PRIN))} (caractères et mesure principale) à "
          f"{_num(max(COR_OUTILS))} (mots outils avec et sans pronoms)."),
    ("p", "**L'écart est propre au personnage, pas à un album.** Deltron 3030 compte deux albums, en 2000 et en 2013. "
          "Leurs écritures sont proches l'une de l'autre (écart "
          f"{_num(DTR.filter(like='Deltron 2000 → Deltron 2013').iloc[0])}, malgré treize ans), et chacune s'écarte de "
          f"Del à la même époque ({_num(DTR.filter(like='autour de 2000').iloc[0])} en 2000, "
          f"{_num(DTR.filter(like='autour de 2013').iloc[0])} en 2013). L'auteur reste néanmoins repérable : pris un par "
          f"un parmi {int(DTR_ATT.n_candidats.iloc[0])} candidats, les blocs de Deltron placent Del au rang "
          f"{int(DTR_ATT.rang_del.median())} en médiane (de {int(DTR_ATT.rang_del.min())} à "
          f"{int(DTR_ATT.rang_del.max())}), jamais au premier. Le personnage a donc une écriture stable et distincte, "
          "que l'on retrouve d'un album à l'autre."),
    ("p", "**Pseudo-hétéronymie : un projet très différent ne suffit pas.** Pour savoir si un écart de cette taille "
          "apparaît dès qu'un auteur sépare des projets différents, nous coupons artificiellement la carrière de chaque "
          "témoin américain en deux « personas » qui n'existent pas : selon le thème (deux groupes de chansons formés "
          "par k-moyennes sur les mots pleins) ou selon le registre (moitié la plus chantée, moitié la plus rappée), "
          "puis nous calculons la même statistique. Dans ce même espace, Deltron 3030 vaut "
          f"{_num(PSEUDO[PSEUDO.decoupage == 'thème'].effet_deltron_meme_espace.iloc[0])}. Le découpage thématique donne "
          f"un écart médian de {_num(PSEUDO[PSEUDO.decoupage == 'thème'].effet.median())} ; "
          f"{int((PSEUDO[PSEUDO.decoupage == 'thème'].effet >= PSEUDO[PSEUDO.decoupage == 'thème'].effet_deltron_meme_espace).sum())} "
          f"témoins sur {int((PSEUDO.decoupage == 'thème').sum())} atteignent Deltron. Le découpage de registre donne "
          f"{_num(PSEUDO[PSEUDO.decoupage == 'registre'].effet.median())} en médiane et au plus "
          f"{_num(PSEUDO[PSEUDO.decoupage == 'registre'].effet.max())} ; aucun témoin n'atteint Deltron. Un écart de 1,5 "
          "est donc rare, mais pas impossible sans persona, quand les thèmes d'un même auteur divergent fortement. Il "
          "reste que le thème et l'univers d'un projet peuvent produire une partie de l'écart : notre résultat ne "
          "sépare pas complètement le personnage de son univers."),
    ("fig", "figure_3_effets.png",
     "Figure 3. Effet local de chaque comparaison (mesure principale). Point : effet ; trait fin de couleur : "
     "intervalle de confiance à 95 % (au moins trois blocs par phase) ; bande grise : 90 % des placebos appariés "
     "(5e au 95e centile) ; tiret noir vertical : seuil de décision (95e centile des placebos). Symbole plein : écart "
     "significatif après correction."),
    ("p", f"**Les changements de nom ne présentent aucun écart détectable.** Aucun des cinq changements de nom seul, "
          f"ni le passage de Joke à Ateyaba (classé comme persona successive), ne dépasse ses placebos. Avec une marge de "
          f"0,5, seul Snoop Doggy Dogg devenu Snoop Dogg est équivalent à une absence d'effet (IC 90 % "
          f"[{_num(SNOOP.ic90_bas)} ; {_num(SNOOP.ic90_haut)}]) ; aucun cas ne l'est avec une marge de 0,25 ; avec 0,75, "
          "mgk, Viktor Vaughn et Bobby Digital le deviennent aussi. Pour les autres, l'intervalle reste trop large pour "
          "exclure un écart modéré. Le cas de Snoop Doggy Dogg illustre pourquoi le tableau 2 sépare les décisions : "
          f"sa valeur p max-T ({_num(SNOOP.p_maxT, 3)}) est petite alors que la mesure principale ne bouge pas "
          f"({_num(SNOOP.effet)}). Elle est portée par les suites de caractères ({_num(SNOOP.effet_cosine_delta_car3)}), "
          "qui suivent aussi l'orthographe des transcriptions ; après correction de Holm, elle n'est plus "
          f"significative ({_num(SNOOP.p_holm_maxT, 3)})."),
    ("p", f"**Trois écarts restent suggestifs.** Kool Keith face à Dr. Octagon (p max-T {_num(OCT.p_maxT, 3)}) et "
          f"Dr. Dooom ({_num(DOO.p_maxT, 3)}), et Snoop Lion face au Snoop Dogg revenu ({_num(RET.p_maxT, 3)}) ne "
          "survivent pas à la correction de Holm avec des blocs de 1 500 mots. Dr. Octagon devient significatif avec "
          f"des blocs de 3 000 mots ({_num(OCT_3000.p_holm_maxT, 3)}), Dr. Dooom et le retour de Snoop Dogg avec des "
          f"blocs de 750 mots ({_num(DOO_750.p_holm_maxT, 3)} et {_num(RET_750.p_holm_maxT, 3)}). Les phases d'un ou deux "
          "blocs (WZRD, Peter Punk, Delusional Thomas) ne sont pas informatives : leurs placebos dépassent 1,6 au "
          "95e centile. Ni la pondération par artiste ni l'appariement en registre ne changent ces conclusions ; "
          f"seul Dr. Octagon, à la limite, passe sous 0,05 après Holm dans le second tirage des placebos "
          f"({_num(AUD_EN.loc['Dr. Octagon', 'p_holm_maxT_poids_artiste'], 3)}), ce qui confirme son statut de cas limite."),

    ("h", "Retour à Ziak : les textes sont-ils compatibles avec ceux de web7 ?"),
    ("p", "Nous testons trois hypothèses : **H1**, une plume commune et peu transformée ; **H2**, des auteurs "
          "différents ; **H3**, une écriture collective, ou une plume commune transformée par le personnage. La "
          "stylométrie peut dire si les textes sont plus typiques de H1 ou de H2 ; H3 n'a pas de population de "
          "référence et ne peut être calibrée que par des repères. La statistique est celle de l'équation (2), entre "
          "les six blocs de web7 antérieurs à 2020 les plus proches de 2020 et six des dix-huit blocs de Ziak. Ces six "
          "blocs sont choisis régulièrement espacés dans le temps (années "
          f"{', '.join(str(int(float(v))) for v in Z_SOUS.iloc[0].blocs.split())}), selon la règle des hétéronymes "
          "simultanés ; cette règle n'a pas été préenregistrée, et le test 4 en mesure l'influence."),
    ("p", f"**Test 1 : web7 n'est pas le candidat le plus proche.** Parmi {int(Z_RANG.loc[M, 'n_candidats'])} artistes "
          f"contemporains (au moins trois blocs depuis 2015), web7 se classe {int(Z_RANG.loc[M, 'rang_web7'])}e avec la "
          f"mesure principale, et entre {int(Z_RANG.rang_web7.min())}e et {int(Z_RANG.rang_web7.max())}e avec les quatre "
          "mesures. Ce rang dépend de la liste de candidats et de la composition du corpus : c'est un indice, pas une "
          "preuve. Les premiers rangs changent d'une mesure à l'autre ; nous ne les interprétons pas comme des auteurs "
          "possibles."),
    ("p", f"**Test 2 : l'écart est un peu plus typique de deux auteurs différents.** Nous comparons l'écart web7–Ziak "
          f"({_num(Z_CAL.loc[M, 'effet_observe'])}) à deux distributions de même structure prises chez les témoins "
          f"français : {int(Z_INC['n_paires_meme_auteur'])} paires « même auteur » (deux périodes d'un des "
          f"{int(Z_INC['n_artistes_meme_auteur'])} témoins assez fournis) et 4 000 paires « auteurs différents » (la "
          f"seconde contemporaine de Ziak). Il se situe au {Z_CAL.loc[M, 'percentile_meme_auteur'] * 100:.0f}e centile des "
          f"paires même auteur ({Z_INC['percentile_meme_auteur_poids_artiste'] * 100:.0f}e si chaque témoin pèse autant) et "
          f"au {Z_CAL.loc[M, 'percentile_auteurs_differents'] * 100:.0f}e des paires d'auteurs différents (figure 4). Le "
          f"rapport de vraisemblance, estimé par densités à noyau, vaut {_num(LR[M])} ; en tirant des artistes plutôt "
          f"que des paires (bootstrap par artiste), sa médiane est de {_num(Z_INC['lr_boot_artistes_mediane'])} et son "
          f"intervalle à 90 % "
          f"[{_num(Z_INC['lr_boot_artistes_q05'])} ; {_num(Z_INC['lr_boot_artistes_q95'])}], et il vaut "
          f"{_num(Z_INC['lr_chaque_artiste_pese_1'])} si chaque témoin pèse autant. Les quatre mesures donnent "
          f"{_num(LR.min())} à {_num(LR.max())}. Un rapport de 0,6 signifie que l'observation est environ 1,7 fois plus "
          "probable sous H2 que sous H1 : c'est une preuve faible. Ce n'est pas la probabilité que web7 soit l'auteur."),
    ("fig", "figure_4_ziak_web7.png",
     "Figure 4. Écart entre web7 (2016-2019) et Ziak (2020-2025), face aux paires « même auteur » et « auteurs "
     "différents » de même structure prises chez les témoins français. Triangles : changements de nom français "
     "connus, calculés dans le même espace et avec la même structure (repères pour H3)."),
    ("p", f"**Test 3 : la méthode est validée sur des artistes qu'elle n'a pas vus.** Nous coupons {len(Z_VAL)} fois "
          "les témoins en deux moitiés d'artistes disjointes ; la dérive, l'échelle et les densités sont estimées sur la "
          "première, et les paires évaluées ne contiennent que des artistes de la seconde. L'AUC moyenne est de "
          f"{_num(Z_VAL.auc_test.mean())} (de {_num(Z_VAL.auc_test.min())} à {_num(Z_VAL.auc_test.max())}) ; le rapport "
          f"dépasse 1 pour {_pct(Z_VAL.meme_auteur_LR_sup_1.mean())} des paires même auteur et "
          f"{_pct(Z_VAL.auteurs_diff_LR_sup_1.mean())} des paires d'auteurs différents. Le rapport de web7 y varie de "
          f"{_num(Z_VAL.LR_web7.min())} à {_num(Z_VAL.LR_web7.max())} (médiane {_num(Z_VAL.LR_web7.median())}). Ces témoins "
          "ont toutefois servi à mettre au point le protocole : la validation est séparée par artiste, mais pas "
          "indépendante des choix de méthode."),
    ("p", f"**Test 4 : le choix des blocs de Ziak compte.** Sur {len(Z_SOUS_TIR)} sous-ensembles de six blocs tirés au "
          f"hasard parmi les dix-huit, l'écart varie de {_num(Z_SOUS_TIR.effet_web7.quantile(.05))} à "
          f"{_num(Z_SOUS_TIR.effet_web7.quantile(.95))} (90 % des tirages), le rang de web7 de "
          f"{int(Z_SOUS_TIR.rang_web7.quantile(.05))} à {int(Z_SOUS_TIR.rang_web7.quantile(.95))}, et le rapport de "
          f"vraisemblance de {_num(Z_SOUS_TIR.LR.quantile(.05))} à {_num(Z_SOUS_TIR.LR.quantile(.95))} : il dépasse 1 "
          f"dans {_pct((Z_SOUS_TIR.LR > 1).mean())} des tirages. web7 n'entre jamais dans les cinq premiers. Avec les "
          f"dix-huit blocs, l'écart vaut {_num(float(Z_18.effet_web7))} et web7 se classe {int(Z_18.rang_web7)}e. Période "
          f"par période, l'écart se situe entre le {PER_M.percentile_meme_auteur.min() * 100:.0f}e et le "
          f"{PER_M.percentile_meme_auteur.max() * 100:.0f}e centile des paires même auteur. Seule exception : avec les "
          f"suites de caractères, la dernière période (Essonne History X) est plus proche ({_num(EHX_CAR.effet)}, "
          f"{EHX_CAR.percentile_meme_auteur * 100:.0f}e centile), période où Genius annote web7 parmi les auteurs de "
          "plusieurs titres ; la coïncidence ne repose que sur une mesure."),
    ("p", f"**Test 5 : repères pour H3.** Les changements de nom français connus, calculés dans le même espace, donnent "
          + " ; ".join(f"{x.changement} {_num(x.effet)} (rapport {_num(x.LR)})" for x in Z_H3.itertuples()
                      if not x.changement.startswith("web7")) +
          f". Trois sont nettement du côté « même auteur ». Celui de Dinos, d'un même auteur par définition, donne un "
          f"écart de {_num(DINOS.effet)}, presque identique à celui de web7 et Ziak, et un rapport inférieur à 1 : il "
          "serait classé du mauvais côté. Ce ne sont pas des validations indépendantes (quatre cas, examinés pendant "
          "la mise au point), mais ils montrent qu'un auteur connu peut produire l'écart observé."),
    ("p", "**Que peut-on conclure ?** Les textes de Ziak ne présentent pas la proximité attendue d'une plume commune "
          "peu transformée avec web7 : H1 est faiblement défavorisée, sans être exclue, et cette conclusion dépend "
          "des blocs retenus. H3 reste ouverte : un auteur qui change de nom, comme Dinos, peut s'éloigner autant de "
          "son écriture antérieure. La stylométrie évalue la compatibilité d'une hypothèse d'écriture ; elle "
          "n'établit l'identité de personne."),

    ("h", "Discussion"),
    ("p", "**Ce qui est établi.** Dans ces corpus et avec ce protocole : une chanson seule désigne rarement son auteur ; "
          "aucun des changements de nom étudiés ne présente d'écart d'écriture détectable, et un seul est équivalent à "
          "une absence d'écart ; l'écriture de Deltron 3030 s'écarte de celle de Del, de façon stable sur deux albums "
          "et robuste aux variantes testées ; les textes de Ziak sont un peu plus typiques de deux auteurs différents "
          "que d'une plume commune avec web7, mais faiblement, et pas pour tous les choix de blocs."),
    ("p", "**Ce qui reste une hypothèse.** Que l'écart de Deltron vienne de l'autonomie du personnage plutôt que de son "
          "univers de science-fiction : les découpages thématiques de témoins atteignent rarement cet écart, mais "
          "n'imitent pas un projet conceptuel complet. Que les cas suggestifs (Dr. Octagon, Dr. Dooom, le retour de "
          "Snoop Dogg) traduisent de vrais écarts. Que la proximité des suites de caractères sur la dernière période "
          "de Ziak reflète une contribution de web7."),
    ("p", "**Ce qui serait une extrapolation.** Conclure que les hétéronymes en général transforment l'écriture (un seul "
          "cas établi), que les changements de nom ne la changent jamais (des écarts modérés restent possibles), ou "
          "que web7 n'écrit pas pour Ziak (H3 reste ouverte, et un auteur connu, Dinos, produit le même écart)."),
    ("p", "La principale leçon est méthodologique. Une comparaison naïve faisait apparaître six écarts forts ; une "
          "comparaison appariée et corrigée n'en confirme qu'un. Pour juger d'un changement d'écriture, ou d'une plume "
          "commune, il faut des références qui reproduisent la structure des données, une correction des tests "
          "multiples, une calibration sur des auteurs connus, une incertitude au niveau des artistes et assez de "
          "texte. Une première version, non appariée, signalait ainsi de forts écarts pour WZRD, Snoop Lion, Dr. Octagon "
          "et Peter Punk. Les crédits (tableau A2) rappellent enfin qu'une persona peut changer d'auteurs : Snoop Lion "
          "et mgk mobilisent d'autres plumes, et Delusional Thomas déforme volontairement l'écriture de Mac Miller."),
    ("p", "**Limites.** Les cas sont peu nombreux et plusieurs phases sont trop courtes. La mesure principale a été "
          "choisie après exploration, et la validation séparée par artiste réutilise les témoins qui ont servi à mettre "
          "au point le protocole : seule une validation sur des données neuves permettrait de parler d'analyse "
          "confirmatoire. Les marges d'équivalence sont des conventions. La validité des valeurs p repose sur "
          "l'échangeabilité entre cas et témoins de même structure ; les placebos sont appariés sur la structure "
          "temporelle, la variabilité et le registre, mais pas sur le sous-genre, les producteurs ou les "
          "collaborations, faute d'étiquettes pour les témoins. Les featurings ne sont pas exclus du corpus américain. "
          "Les crédits viennent de Wikipédia. Pour Ziak, la vérité de référence est inconnue, la référence de web7 ne "
          "compte que dix blocs, et H3 n'est calibrée que par des repères."),
    ("p", "**Reproductibilité.** Le code, les tableaux de résultats, les placebos et les distributions de calibration "
          "sont dans le dossier Heteronymes/ du dépôt du projet : pilote.py et noyau.py (blocs, distances), "
          "robustesse.py (analyse principale, graine 20261203), revue3.py (audit, pseudo-hétéronymie, Deltron ; "
          "graine 20261205), ziak_web7.py et ziak_validation.py (graines 20261204 et 20261206), parametres_echelle.py, "
          "attribution_chanson.py, separation_genre.py, puis figures_article.py et generer_latex.py. Les paroles ne sont "
          "pas redistribuées. Le corpus américain se reconstruit à partir du jeu de données public : "
          "collecte_anglophone.py télécharge les dix fichiers et vérifie leur empreinte SHA-256, consignée dans "
          "provenance.json, puis applique les filtres décrits plus haut. Le corpus français dépend des archives LRFAF "
          "et de Genius. Environnement : Python 3.9, NumPy 1.26.4, pandas 2.3.3, scikit-learn 1.3.0, SciPy 1.13.1. "
          "Les comptes par bloc (suites de caractères, mots fréquents, mots outils) sont publiés dans "
          "caracteristiques/ : ils redonnent les résultats des analyses principales et du test Ziak / web7 à §10^{-13}§ près, "
          "sans les paroles (mode d'emploi : README.md). Une archive pérenne avec un identifiant DOI reste à créer."),

    ("h", "Conclusion"),
    ("p", "Une chanson ne suffit pas à reconnaître son auteur, et le temps brouille la piste. Les changements de nom "
          "étudiés ne laissent pas d'écart d'écriture détectable, sans qu'on puisse exclure des écarts modérés ; un "
          "seul projet-persona, Deltron 3030, déplace nettement l'écriture de son auteur. Appliquée à Ziak, la méthode "
          "ne trouve pas chez web7 la proximité attendue d'une plume commune, mais la preuve est faible et elle ne peut "
          "pas exclure une plume transformée ou partagée. Derrière un masque, les textes donnent des indices, jamais une identité."),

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
        "Westfall, P. H. et Young, S. S. (1993). Resampling-Based Multiple Testing: Examples and Methods for p-Value "
        "Adjustment. New York, Wiley.",
    ]),

    ("annexe", "Annexe"),
    ("table", ["Comparaison", "Blocs", "Effet", "IC 95 %", "IC 90 %", "Seuil", "p max-T", "p Holm", "Écart", "Équiv."],
     TABLEAU_COMPLET,
     "Tableau A1. Résultats détaillés (mesure principale, blocs de 1 500 mots, option 1). Seuil : 95e centile des "
     "placebos appariés (mesure principale), qui indique la sensibilité de la comparaison. p max-T : test de « au "
     "moins une des quatre mesures s'écarte » ; il peut être petit quand la mesure principale ne bouge pas (voir "
     "le texte pour Snoop Doggy Dogg). Écart, Équiv. : décisions du tableau 2. Classement par type : nom seul, "
     "persona successive, hétéronyme simultané.",
     "@{}>{\\raggedright\\arraybackslash}p{3.3cm}ccccccccc@{}"),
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
