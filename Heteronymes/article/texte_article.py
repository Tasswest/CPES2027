"""Texte de l'article, sous forme de blocs communs aux versions LaTeX et Word.

Révision du 3 décembre 2026, après relecture. Les chiffres viennent de
Heteronymes/resultats/{fr,fr2,en}/ (fichiers 03 à 09) et de credits_albums.csv.
Le tableau 2 est construit directement à partir de 09_robustesse.csv.
"""
from pathlib import Path

import pandas as pd

RES = Path(__file__).resolve().parent.parent / "resultats"

TITRE = "Changer de nom, changer de plume ?"
SOUS_TITRE = "Attribution d'auteur et pseudonymes dans le rap français et américain"
ENTETE = "PSEUDONYMES  •  STYLOMÉTRIE DU RAP"
DATE = "Manuscrit de recherche exploratoire  •  version révisée du 3 décembre 2026"

RESUME = (
    "Un rappeur masqué apparaît, et la rumeur lui prête aussitôt un ancien nom. Peut-on vérifier ce genre "
    "d'hypothèse à partir des textes ? Nous examinons deux présupposés. D'abord, une chanson suffit-elle à "
    "reconnaître son auteur ? Sur un corpus français strict (285 à 305 artistes candidats) et un corpus "
    "américain publié (150), une chanson seule ne désigne le bon artiste au premier rang que dans 18 à 43 % "
    "des cas ; il en faut de quatre à huit pour dépasser la moitié. Ensuite, un changement de pseudonyme "
    "change-t-il le style ? Pour dix-huit comparaisons entre les phases de quatorze artistes, nous mesurons "
    "l'écart de style près de la transition, au-delà de la dérive due au temps, et le comparons à des "
    "milliers de placebos prélevés chez des artistes témoins avec la même structure de données. Après "
    "correction pour les quatre mesures et pour les comparaisons multiples, un seul écart est détecté : "
    "celui de Deltron 3030, projet de science-fiction dont Del the Funky Homosapien écrit les paroles. "
    "Les changements de nom ne présentent aucun écart détectable, mais un seul est formellement équivalent "
    "à une absence d'effet ; les autres restent indéterminés. Les phases réduites à un ou deux blocs de "
    "texte ne sont pas informatives. Les résultats sont exploratoires."
)
MOTS_CLES = ("Mots clés : stylométrie ; attribution d'auteur ; pseudonymes ; hétéronymes ; rap ; Delta de "
             "Burrows ; tests de permutation.")


def _num(x, d=2):
    return f"{x:.{d}f}".replace(".", ",").replace("-", "−")


def _p(x):
    return "< 0,001" if x < 0.001 else _num(x, 3)


def _tableau_robustesse():
    lignes = []
    for c, suffixe in [("fr", " (fr)"), ("en", "")]:
        r = pd.read_csv(RES / c / "09_robustesse.csv")
        n = pd.read_csv(RES / c / "09_placebos_apparies.csv.gz")
        for x in r.itertuples():
            cle = f"{x.artiste}: {x.phase_a} → {x.phase_b}"
            seuil = n[n.comparaison == cle].burrows_outils_sans_pronoms.quantile(.95)
            sep = " / " if x.mode == "simultane" else " → "
            ic = f"[{_num(x.ic95_bas)} ; {_num(x.ic95_haut)}]" if pd.notna(x.ic95_bas) else "–"
            if min(x.n_blocs_a, x.n_blocs_b) < 3:
                verdict = "non informatif"
            elif x.p_holm_maxT < 0.05:
                verdict = "**écart détecté**"
            elif x.verdict.startswith("équivalent"):
                verdict = "équivalent à 0"
            else:
                verdict = "indéterminé"
            lignes.append((x.type, [f"{x.phase_a}{sep}{x.phase_b}{suffixe}", f"{x.n_blocs_a}/{x.n_blocs_b}",
                                    _num(x.effet), ic, _num(seuil), _p(x.p_maxT), _p(x.p_holm_maxT), verdict]))
    lignes.sort(key=lambda t: t[0])
    return [l for _, l in lignes]


TABLEAU_3 = _tableau_robustesse()

# Blocs : ("h", titre) · ("p", texte, ** pour le gras) · ("table", entêtes, lignes, note[, spec LaTeX])
#         · ("fig", chemin, légende) · ("refs", liste)
BLOCS = [
    ("h", "Un masque, un nom, et une rumeur"),
    ("p", "En 2020, un rappeur cagoulé, Ziak, sort de nulle part avec une écriture déjà sûre d'elle. Très vite, "
          "les forums lui cherchent un passé : ce serait un artiste connu, revenu sous un autre nom. L'hypothèse "
          "est séduisante, parce qu'elle suppose que l'écriture trahit la personne même quand le nom change. "
          "C'est aussi le principe de la stylométrie : chaque auteur aurait une signature, faite de petits mots "
          "et d'habitudes de construction qu'il ne contrôle pas."),
    ("p", "Avant de chercher qui se cache derrière un masque, il faut vérifier deux présupposés. Le premier "
          "est que l'on sait reconnaître un artiste à partir de quelques chansons. Le second est qu'un "
          "artiste qui change de nom garde la même écriture. Le rap offre un terrain rare pour tester le "
          "second : les changements de pseudonyme y sont fréquents et datés, et certains artistes mènent "
          "des personas en parallèle, à la manière des hétéronymes de Pessoa. Skorinkin et Orekhov (2023) "
          "ont montré sur Pessoa que des hétéronymes développés peuvent tromper le Delta de Burrows, alors "
          "que de simples pseudonymes ne le trompent pas. Qu'en est-il dans le rap ?"),
    ("p", "Nous distinguons trois situations : le **changement de nom seul** (Maître Gims devient Gims), la "
          "**persona successive**, qui remplace l'ancienne identité pour un temps ou pour de bon (Disiz la "
          "Peste devient Disiz Peter Punk, puis Disiz), et l'**hétéronyme simultané**, mené en parallèle "
          "du nom habituel (MF DOOM publie aussi sous le nom de Viktor Vaughn, personnage distinct, dans les "
          "mêmes années). Chaque fois, l'artiste est connu, ce qui donne une vérité de référence."),

    ("h", "Données"),
    ("p", "Le **corpus français** est le corpus strict du projet, issu des archives LRFAF et Genius. Les featurings "
          "y sont traités de deux façons : l'**option 1** retire tout titre avec un invité identifié ; l'**option 2** "
          "garde ces titres mais en retire les couplets des invités, ce qui ajoute environ 20 % de texte. Les deux "
          "options concordent ; sauf mention, les chiffres cités sont ceux de l'option 1. Les notices "
          "éditoriales de Genius et les noms des artistes sont retirés des textes. Quatre artistes y ont "
          "changé de nom avec assez de textes de part et d'autre : Gims, Dinos, Ateyaba (ex-Joke) et Disiz. "
          "Black M, Gazo, Stavo ou Fuzati ont été écartés faute de volume."),
    ("p", "Le **corpus américain** provient d'un jeu de données publié, dérivé de Genius (theelderemo/genius-"
          "lyrics-cleaned, licence MIT). Nous en gardons le rap et les pages des cas. Cette version a perdu "
          "les crédits d'invités : les featurings n'ont pas pu être exclus, ce qui ajoute du bruit aux "
          "cas comme aux témoins. Une persona y correspond à sa propre page Genius (Viktor Vaughn, Dr. Octagon, "
          "Snoop Lion…). Pour Bobby Digital, K.Dot, Common Sense, Snoop Doggy Dogg et mgk, nous la repérons "
          "par les années de sortie. Les témoins sont les pages solo les plus fournies, hors groupes et hors "
          "personas connues."),
    ("table", ["", "Français", "Américain"],
     [["Artistes témoins (sans changement de nom)", "305 (option 1) ; 308 (option 2)", "150"],
      ["Comparaisons de la partie confirmatoire", "5", "13"],
      ["Blocs de textes (≥ 1 500 mots)", "5 300 (option 1) ; 6 434 (option 2)", "15 367"],
      ["Featurings", "titres exclus (option 1) ou couplets d'invités retirés (option 2)", "non exclus"]],
     "Tableau 1. Les deux corpus."),

    ("h", "Méthode"),
    ("p", "**Blocs et distances.** Chaque carrière est découpée en blocs chronologiques d'au moins 1 500 mots, "
          "faits de chansons entières ; un bloc ne traverse jamais un changement de nom. La distance entre deux "
          "blocs est mesurée de quatre façons classiques : le Cosine Delta sur 2 000 suites de trois caractères "
          "(Smith et Aldridge, 2011 ; Evert et al., 2017), le Delta de Burrows sur les 300 mots les plus "
          "fréquents (Burrows, 2002), le même Delta restreint à une liste fermée de mots outils, et ce Delta "
          "sans les pronoms personnels et possessifs. Cette dernière mesure, qui ignore le thème et "
          "l'adresse des chansons, est la **mesure principale** ; elle a été retenue après une première "
          "exploration, ce qui justifie la correction portant sur les quatre mesures."),
    ("p", "**Statistique.** Pour deux ensembles de blocs A (avant, ou nom habituel) et B (après, ou persona), "
          "avec d la distance, y l'année d'un bloc et b la pente de dérive, nous calculons d'abord une distance "
          "de référence : base = moyenne, sur les paires de blocs d'une même phase, de d − b·|Δy|. L'effet est "
          "ensuite la moyenne, sur les paires traversant la transition, de d − base − b·|Δy|, divisée par une "
          "échelle s. L'échelle vaut la distance médiane entre artistes contemporains (± 2 ans) moins la "
          "distance typique au sein d'un même artiste : **0** correspond à deux blocs d'un même artiste à la même "
          "époque, **1** à deux artistes différents. La pente b est estimée sur les témoins (régression de la "
          "distance sur l'écart en années, avec un effet fixe par artiste)."),
    ("p", "**Comparaison locale.** Pour limiter le rôle de la dérive, chaque comparaison n'utilise qu'au plus six "
          "blocs de chaque côté : les derniers avant et les premiers après la transition (changement successif), "
          "ou, pour un hétéronyme simultané, au plus six blocs de la persona et les six blocs du nom habituel les "
          "plus proches dans le temps. L'unité d'inférence est la comparaison entière : les paires de blocs ne "
          "sont jamais traitées comme des observations indépendantes."),
    ("p", "**Placebos appariés.** Pour chaque comparaison, nous prélevons chez les témoins jusqu'à 4 000 fenêtres "
          "de même structure : même nombre de blocs de part et d'autre et écart temporel voisin (changement "
          "successif), ou répartition aléatoire des blocs d'une fenêtre contiguë de carrière entre deux groupes de "
          "mêmes tailles (hétéronyme simultané). La valeur p est la part des placebos au moins aussi extrêmes. "
          "Pour tenir compte des quatre mesures sans ignorer leur corrélation, nous utilisons une procédure max-T "
          "(Westfall et Young, 1993) : chaque mesure est centrée et réduite sur sa distribution placebo, et le "
          "maximum des quatre est comparé au même maximum calculé sur chaque placebo. Les valeurs p max-T sont "
          "enfin corrigées par la méthode de Holm (1979) sur les comparaisons de chaque corpus."),
    ("p", "**Incertitude, équivalence, dérive.** Un intervalle de confiance à 95 % est obtenu par bootstrap des "
          "blocs à l'intérieur de chaque phase (2 000 tirages), seulement quand chaque phase compte au moins trois "
          "blocs. Une absence d'effet n'est affirmée que si l'intervalle à 90 % est contenu dans [−0,5 ; 0,5], soit "
          "moins de la moitié de la distance entre deux artistes (logique du test d'équivalence ; Lakens, 2017). "
          "Enfin, l'effet est recalculé avec trois autres spécifications de la dérive : logarithmique, pente propre "
          "à l'artiste, et aucune correction."),

    ("h", "Peut-on attribuer une chanson à son artiste ?"),
    ("p", "Commençons par la tâche la plus simple : retrouver un artiste connu parmi tous les témoins, à partir "
          "de quelques chansons. Pour chaque témoin, la première moitié de carrière sert de référence. On tire "
          "ensuite 1, 2, 4 ou 8 chansons, soit dans sa seconde moitié, soit au hasard dans toute sa carrière "
          "(même période), puis on classe tous les artistes par Cosine Delta (cinq tirages par artiste)."),
    ("p", "**Non, une chanson ne suffit pas.** Avec une seule chanson (environ 500 mots), le bon artiste est "
          "premier dans 18 % des cas en français quand la chanson date de la seconde moitié de carrière, et "
          "26 % quand elle est de la même période ; 31 % et 43 % en anglais. Le rang médian est 12 sur 285 "
          "en français. Il faut huit chansons (4 000 mots) pour atteindre 54 à 94 % selon le corpus et la "
          "période. Le temps coûte à lui seul 8 à 22 points. Et ces chiffres sont optimistes : l'artiste "
          "cherché est toujours dans la liste, et son nom a été retiré des textes. Dans une vraie enquête, "
          "le bon candidat peut manquer. Avec l'option 2 (305 candidats), les taux sont quasi identiques : "
          "17 % pour une chanson de la période suivante, 54 % pour huit."),
    ("fig", "figure_1_attribution.png",
     "Figure 1. Part des requêtes où le bon artiste est classé premier, selon le nombre de chansons. Cinq "
     "tirages par artiste, Cosine Delta sur trigrammes de caractères."),
    ("p", "Certains artistes sont en outre peu reconnaissables par nature. Gims n'est retrouvé qu'au rang 39 à "
          "partir de ses propres titres de la même période (112 avec l'option 2), quand le témoin typique l'est "
          "au rang 4 à 5. Un mauvais classement peut donc refléter la variabilité d'un artiste, et non un "
          "changement d'identité."),

    ("h", "Changements de nom et personas : résultats confirmatoires"),
    ("p", "**Un seul écart est détecté après correction : Deltron 3030.** Face aux blocs contemporains de Del the "
          "Funky Homosapien, l'écriture de Deltron 3030 s'écarte de 1,54 (IC 95 % [0,59 ; 2,84]), au-delà de la "
          "distance entre deux artistes, avec une valeur p de Holm de 0,003. Les quatre mesures concordent "
          "(caractères 1,57 ; mots fréquents 1,23 ; mots outils 1,67 ; sans pronoms 1,54), et les quatre "
          "spécifications de la dérive aussi (de 1,45 à 1,60). Les crédits d'écriture désignent Del comme "
          "parolier ; son seul co-auteur crédité est le producteur, Dan the Automator."),
    ("table", ["Comparaison", "Blocs", "Effet", "IC 95 %", "Seuil placebo", "p max-T", "p Holm",
               "Conclusion"],
     TABLEAU_3,
     "Tableau 2. Effet local sur l'échelle 0 (même artiste) à 1 (autre artiste), mesure principale. Le seuil est "
     "le 95e centile des placebos appariés : il indique la sensibilité de la comparaison. Pas d'intervalle "
     "quand une phase compte moins de trois blocs. « Non informatif » : phase de moins de trois blocs. "
     "Classement par type : nom seul, persona successive, hétéronyme simultané.",
     "@{}>{\\raggedright\\arraybackslash}p{3.9cm}ccccccc@{}"),
    ("fig", "figure_2_effets.png",
     "Figure 2. Effet local de chaque changement (mesure principale), avec son intervalle de confiance à 95 % "
     "quand chaque phase compte au moins trois blocs. Bande grise : 90 % des placebos appariés de cette "
     "comparaison. Symbole plein : écart significatif après correction max-T et Holm."),
    ("p", "**Les changements de nom ne présentent aucun écart détectable, mais l'absence d'effet n'est établie que "
          "pour un cas.** Aucun des cinq changements de nom seul, ni le passage de Joke à Ateyaba, ne s'écarte "
          "significativement de ses placebos. Seul Snoop Doggy Dogg devenu Snoop Dogg est formellement équivalent "
          "à une absence d'effet. Pour les autres, l'intervalle reste trop large pour exclure un écart de "
          "l'ordre d'une demi-distance entre artistes, voire plus (jusqu'à 1,46 pour Dinos et 1,27 pour Kendrick "
          "Lamar). Dans les limites de sensibilité du protocole, ils ne présentent pas d'écart détectable au-delà "
          "de la variabilité temporelle de référence."),
    ("p", "**Les phases très courtes ne permettent pas de conclure.** Avec un seul bloc de texte, WZRD et Peter Punk "
          "ont des placebos dont le 95e centile avoisine ou dépasse 2 : seul un écart plus de deux fois supérieur à la distance "
          "entre artistes y serait détectable. Il en va de même pour Delusional Thomas (deux blocs). Leurs effets "
          "observés (0,90 pour WZRD, 0,67 et 1,17 pour Peter Punk) ne sont donc ni confirmés ni infirmés."),
    ("p", "**Trois écarts sont suggestifs sans survivre à la correction.** Kool Keith face à Dr. Octagon (p max-T "
          "0,006) et à Dr. Dooom (0,009), et Snoop Lion face au Snoop Dogg revenu (0,009) passent au-dessus de 0,05 "
          "après correction de Holm (0,07 à 0,10). Mgk, Viktor Vaughn et Bobby Digital restent proches de leurs "
          "placebos. L'option 2 du corpus français ne change aucune de ces conclusions."),

    ("h", "Analyses exploratoires"),
    ("p", "Une première version de l'étude comparait des phases entières à des coupures placebo non appariées "
          "(chaque carrière de témoin coupée en deux). Elle faisait apparaître de forts écarts pour WZRD, Snoop "
          "Lion, Dr. Octagon et Peter Punk. L'analyse appariée ne les confirme pas : avec des phases de un à trois "
          "blocs, la statistique est bien plus variable que pour des moitiés de carrière, et la dérive est plus "
          "difficile à corriger sur vingt ans de carrière. Les résultats qui suivent portent sur cette version "
          "globale et restent descriptifs."),
    ("p", "**Le chant ne déplace pas le style des artistes ordinaires.** Nous mesurons le registre de chaque chanson "
          "par la part de lignes répétées et le nombre de mots par ligne. Les personas chantées répètent bien plus "
          "leurs lignes (WZRD 0,58, Peter Punk 0,40, mgk 0,39, Snoop Lion 0,36). Pourtant, chez les témoins, la "
          "moitié la plus chantée d'une carrière ne s'éloigne pas de la moitié la plus rappée (R² ≤ 0,06 dans les "
          "deux langues et avec les deux options), alors que l'écart de registre y est plus grand que chez les cas."),
    ("p", "**Un hétéronyme cache rarement son auteur à l'attribution.** Les blocs de Viktor Vaughn désignent MF DOOM "
          "au rang médian 1 parmi 151 candidats ; ceux de Dr. Dooom et Dr. Octagon désignent Kool Keith aux rangs "
          "1 et 3, ceux de Bobby Digital RZA au rang 2,5, ceux de Deltron 3030 Del au rang 8. L'auteur est perdu "
          "pour Delusional Thomas (rang 35,5 ; voix et écriture volontairement déformées par Mac Miller ; sur le "
          "déguisement délibéré du style, voir Brennan et al., 2012), Snoop Lion (61) et mgk (25)."),
    ("p", "**Qui tient la plume ?** Un écart de style peut venir d'autres auteurs. Nous avons relevé les crédits "
          "d'écriture des albums de persona. Un crédit ne sépare pas paroles et musique, et les producteurs y "
          "figurent souvent pour la composition ; ce qui compte est la présence d'auteurs qui ne sont pas "
          "producteurs."),
    ("table", ["Persona", "Crédits d'écriture", "Lecture"],
     [["Deltron 3030 (2000, 2013)", "Del + Dan the Automator (producteur), Kid Koala en 2013 ; Del crédité « lyricist »", "paroles de Del"],
      ["Dr. Octagon (1996, 2018)", "Kool Keith + Dan the Automator (producteur)", "paroles de Kool Keith"],
      ["WZRD (2012)", "Kid Cudi + Dot da Genius, son producteur habituel", "même équipe qu'en solo"],
      ["Snoop Lion (2013)", "5 à 14 auteurs par titre, dont Diplo, A. Rechtshaid, Angela Hunte ; un titre de Diane Warren seule", "écriture collective"],
      ["mgk (2020)", "Nick Long et Travis Barker sur presque tous les titres ; équipe différente en 2019", "nouvelle équipe"],
      ["Peter Punk (2010)", "aucun crédit publié trouvé", "inconnu"],
      ["Viktor Vaughn (2003)", "MF DOOM + ses producteurs", "même schéma, sans effet"]],
     "Tableau 3. Crédits relevés sur Wikipédia (2 décembre 2026) ; détail et sources dans credits_albums.csv."),
    ("p", "Le seul écart confirmé, Deltron 3030, est donc écrit par le même parolier. Viktor Vaughn, construit sur "
          "le même schéma de crédits, ne bouge pas : le crédit du producteur n'explique rien à lui seul. Pour Snoop "
          "Lion et mgk, d'autres auteurs suffiraient à expliquer un écart, qui n'est d'ailleurs pas confirmé."),

    ("h", "Discussion"),
    ("p", "Le rap ne confirme qu'en partie la hiérarchie de Skorinkin et Orekhov. Comme chez Pessoa, un simple "
          "pseudonyme ne laisse pas d'écart détectable, et les personnages joués dans l'univers habituel de "
          "l'artiste non plus (Viktor Vaughn, Bobby Digital). Un hétéronyme peut, lui, déplacer l'écriture d'une "
          "distance comparable à celle qui sépare deux artistes. Mais notre corpus n'en établit qu'un cas, Deltron "
          "3030, un projet conçu comme un univers à part, avec son producteur et sa propre grammaire. Il ne permet "
          "donc pas d'affirmer que l'autonomie d'un projet suffit à produire cet effet."),
    ("p", "La principale leçon est méthodologique. Une comparaison naïve, entre des phases de tailles très "
          "différentes et des placebos non appariés, faisait apparaître six écarts forts ; une comparaison "
          "appariée n'en confirme qu'un. Pour juger d'un changement d'écriture, il faut des placebos qui "
          "reproduisent la structure du cas, une correction pour les mesures et les comparaisons multiples, et "
          "assez de texte de part et d'autre : avec moins de trois blocs, aucun écart réaliste n'est détectable."),
    ("p", "Revenons au masque. Si un artiste connu se cachait derrière Ziak, le retrouver supposerait que son "
          "écriture n'ait pas été déplacée par un projet de type Deltron 3030, et que l'on dispose d'assez de "
          "textes. Avec une ou deux chansons, même un artiste présent dans la liste n'est premier qu'une à deux fois "
          "sur cinq. Un voisin dans un classement reste donc un indice, jamais une identification."),
    ("p", "**Limites.** Les cas sont peu nombreux et plusieurs phases sont trop courtes pour être informatives. La "
          "mesure principale a été choisie après exploration ; la procédure max-T neutralise ce choix pour les "
          "quatre mesures, mais pas pour d'autres mesures possibles. La marge d'équivalence (0,5) est une convention "
          "que nous fixons ; un lecteur peut juger chaque intervalle avec la sienne. Les placebos d'une même "
          "carrière se recouvrent, ce qui rend leur distribution plus irrégulière sans biaiser les valeurs p. Les "
          "featurings ne sont pas exclus du corpus américain. Certaines personas sont repérées par l'année de "
          "sortie, pas par une page propre. Les crédits viennent de Wikipédia, sans accès aux livrets ni aux "
          "déclarations de droits."),
    ("p", "**Reproductibilité.** Le code, les tableaux de résultats et les placebos appariés sont dans le dossier "
          "Heteronymes/ du dépôt du projet : pilote.py (blocs, distances, analyse globale), robustesse.py "
          "(analyse confirmatoire, graine 20261203), separation_genre.py, attribution_chanson.py, puis "
          "figures_article.py et generer_article.py pour cet article. Chaque script se lance avec --corpus fr, "
          "fr2 ou en. Environnement : Python 3.9, NumPy 1.26.4, pandas 2.3.3, scikit-learn 1.3.0. Les paroles "
          "ne sont pas redistribuées ; collecte_anglophone.py reconstruit le corpus américain depuis le jeu publié "
          "et note l'empreinte SHA-256 de chaque fichier."),

    ("h", "Conclusion"),
    ("p", "Une chanson ne suffit pas à reconnaître son auteur : il en faut plusieurs, et le temps brouille la "
          "piste. Les changements de nom étudiés ne présentent pas d'écart d'écriture détectable, sans qu'on puisse "
          "pour autant exclure des écarts modérés. Un seul projet-persona, Deltron 3030, déplace nettement "
          "l'écriture de son auteur. Pour aller plus loin, il faudra davantage de cas, des phases plus longues, et "
          "toujours vérifier qui tient la plume."),

    ("refs", [
        "Brennan, M., Afroz, S. et Greenstadt, R. (2012). Adversarial stylometry: Circumventing authorship recognition "
        "to preserve privacy and anonymity. ACM Transactions on Information and System Security, 15(3).",
        "Burrows, J. (2002). 'Delta': a measure of stylistic difference and a guide to likely authorship. Literary "
        "and Linguistic Computing, 17(3), 267–287.",
        "Evert, S., Proisl, T., Jannidis, F., Reger, I., Pielström, S., Schöch, C. et Vitt, T. (2017). Understanding "
        "and explaining Delta measures for authorship attribution. Digital Scholarship in the Humanities, 32(suppl. 2), ii4–ii16.",
        "Holm, S. (1979). A simple sequentially rejective multiple test procedure. Scandinavian Journal of "
        "Statistics, 6(2), 65–70.",
        "Lakens, D. (2017). Equivalence tests: A practical primer for t tests, correlations, and meta-analyses. "
        "Social Psychological and Personality Science, 8(4), 355–362.",
        "Skorinkin, D. et Orekhov, B. (2023). Hacking stylometry with multiple voices: Imaginary writers can override "
        "authorial signal in Delta. Digital Scholarship in the Humanities, 38(3), 1247–1266.",
        "Smith, P. W. H. et Aldridge, W. (2011). Improving authorship attribution: Optimizing Burrows' Delta method. "
        "Journal of Quantitative Linguistics, 18(1), 63–88.",
        "Westfall, P. H. et Young, S. S. (1993). Resampling-Based Multiple Testing: Examples and Methods for p-Value "
        "Adjustment. New York, Wiley.",
        "Données : corpus LRFAF (regicid, Hugging Face) et archives Genius du projet ; theelderemo/genius-lyrics-cleaned "
        "(Hugging Face, licence MIT), dérivé de « Genius Song Lyrics with Language Information » (carlosgdcj, Kaggle).",
    ]),
]
