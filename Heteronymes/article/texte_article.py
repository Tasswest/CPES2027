"""Texte de l'article, sous forme de blocs communs aux versions Word et PDF.

Les chiffres viennent de Heteronymes/resultats/{fr,en}/ (fichiers 03 à 08) et de
credits_albums.csv, tels que produits le 2 décembre 2026.
"""

TITRE = "Changer de nom, changer de plume ?"
SOUS_TITRE = "Attribution d'auteur et pseudonymes dans le rap français et américain"
ENTETE = "PSEUDONYMES  •  STYLOMÉTRIE DU RAP"
DATE = "Manuscrit de recherche exploratoire  •  2 décembre 2026"

RESUME = (
    "Un rappeur masqué apparaît, et la rumeur lui prête aussitôt un ancien nom. Peut-on vérifier ce genre "
    "d'hypothèse à partir des textes ? Nous posons deux questions préalables. Une chanson suffit-elle à "
    "reconnaître son auteur ? Et un artiste qui change de pseudonyme change-t-il de style ? Sur un corpus "
    "français strict (305 artistes témoins) et un corpus américain publié (150 témoins), une chanson seule "
    "ne désigne le bon artiste au premier rang que dans 18 à 43 % des cas. Il faut de quatre à huit "
    "chansons pour dépasser la moitié. Nous mesurons ensuite l'écart de style entre les phases de quatorze "
    "artistes ayant changé de nom ou endossé une persona (vingt-trois comparaisons), après avoir retiré la dérive due "
    "au temps. Un simple changement de nom ne laisse aucune trace (Gims, Dinos, Kendrick Lamar, Common). "
    "Les personnages joués dans l'univers habituel de l'artiste non plus (Viktor Vaughn, Bobby Digital). "
    "Les écarts forts concernent des projets autonomes : WZRD, Snoop Lion, Peter Punk, Deltron 3030, "
    "Dr. Octagon. Ces écarts résistent au contrôle du chant, du vocabulaire thématique et des pronoms. "
    "Les crédits d'écriture montrent cependant que deux d'entre eux mobilisent d'autres plumes. Les seuls "
    "cas nets, avec un auteur documenté et inchangé, sont Deltron 3030 et Dr. Octagon."
)
MOTS_CLES = "Mots clés : stylométrie ; attribution d'auteur ; pseudonymes ; hétéronymes ; rap ; Delta de Burrows."

# Blocs : ("h", titre) · ("p", texte, ** pour le gras) · ("table", entêtes, lignes, note) · ("fig", chemin, légende)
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
          "du nom habituel (MF DOOM et Viktor Vaughn). Chaque fois, l'artiste est connu, ce qui donne une "
          "vérité de référence."),

    ("h", "Données"),
    ("p", "Le **corpus français** est le corpus strict du projet, issu des archives LRFAF et Genius : les featurings "
          "y sont traités de deux façons. L'**option 1** retire tout titre avec un invité identifié. L'**option 2** "
          "garde ces titres mais en retire les couplets des invités, ce qui ajoute environ 20 % de texte. Les deux "
          "options donnent les mêmes conclusions ; sauf mention, les chiffres cités sont ceux de l'option 1. Les notices "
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
     [["Artistes témoins (sans changement de nom)", "305", "150"],
      ["Cas étudiés", "4 artistes, 6 comparaisons", "10 artistes, 17 comparaisons"],
      ["Blocs de textes (≥ 1 500 mots)", "5 300", "15 367"],
      ["Featurings", "titres exclus (option 1) ou couplets d'invités retirés (option 2)", "non exclus"]],
     "Tableau 1. Les deux corpus."),

    ("h", "Méthode"),
    ("p", "Chaque carrière est découpée en **blocs chronologiques** d'au moins 1 500 mots, faits de chansons "
          "entières. Un bloc ne traverse jamais un changement de nom. La distance entre deux blocs est mesurée "
          "de quatre façons classiques : le **Cosine Delta** sur 2 000 suites de trois caractères (Smith et "
          "Aldridge, 2011 ; Evert et al., 2017), le **Delta de Burrows** sur les 300 mots les plus fréquents "
          "(Burrows, 2002), le même Delta restreint à une **liste fermée de mots outils** (pronoms, articles, "
          "prépositions, auxiliaires, négation), et ce Delta **sans les pronoms personnels**. Les deux "
          "dernières mesures ignorent le thème des chansons ; la dernière ignore aussi à qui elles s'adressent."),
    ("p", "Le style d'un artiste dérive avec le temps : deux albums séparés de dix ans s'éloignent, quel que soit "
          "le nom sur la pochette. Nous estimons cette **dérive** sur les témoins (pente de la distance selon "
          "l'écart en années, avec un effet propre à chaque artiste). L'effet d'un changement de nom est "
          "l'écart moyen des paires de blocs qui le traversent, au-delà de ce qu'expliquent la dérive et la "
          "variabilité propre de l'artiste. Nous le ramenons sur une échelle simple : **0** correspond à deux "
          "blocs d'un même artiste à la même époque, **1** à deux artistes différents de la même époque."),
    ("p", "Pour juger si un effet est notable, nous appliquons la même statistique à chaque témoin, en coupant "
          "sa carrière en deux à une date arbitraire. Ces **coupures placebo** donnent la distribution de "
          "l'effet en l'absence de tout changement de nom. Un cas est remarquable s'il dépasse 95 % d'entre "
          "elles."),

    ("h", "Peut-on attribuer une chanson à son artiste ?"),
    ("p", "Commençons par la tâche la plus simple : retrouver un artiste connu parmi tous les témoins, à partir "
          "de quelques chansons. Pour chaque témoin, la première moitié de carrière sert de référence. On tire "
          "ensuite 1, 2, 4 ou 8 chansons, soit dans sa seconde moitié, soit au hasard dans toute sa carrière "
          "(même période), puis on classe tous les artistes par Cosine Delta."),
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
    ("p", "Le corpus français est plus difficile que l'américain : il compte deux fois plus de candidats, et "
          "beaucoup d'artistes y partagent les mêmes codes. Certains artistes sont en outre intrinsèquement "
          "peu reconnaissables. Gims n'est retrouvé qu'au rang 39 à partir de ses propres titres de la même "
          "période (112 avec l'option 2), quand le témoin typique l'est au rang 4 à 5. Un mauvais classement peut donc refléter la "
          "variabilité d'un artiste, et non un changement d'identité."),

    ("h", "Un nouveau nom ne change pas l'écriture"),
    ("p", "Les cinq changements de nom seul tombent tous dans la bande placebo, ou en dessous, avec les quatre "
          "mesures : Gims, Dinos, Snoop Doggy Dogg devenu Snoop Dogg, K.Dot devenu Kendrick Lamar, Common Sense "
          "devenu Common. Le passage de Joke à Ateyaba, son vrai prénom, ne bouge pas davantage. Une fois le temps pris en compte, l'écriture d'après ressemble à celle "
          "d'avant au moins autant qu'une moitié de carrière ressemble à l'autre. Les valeurs négatives (Dinos, "
          "Common) signifient que l'artiste a moins changé que ce que prévoyait sa propre variabilité. Avec "
          "l'option 2, les trois cas français restent dans la bande (Gims −0,13 ; Dinos −0,75 ; Ateyaba 0,23)."),
    ("p", "Les hétéronymes ne trompent presque jamais l'attribution. Les blocs de Viktor Vaughn désignent MF DOOM "
          "au rang médian 1 parmi 151 candidats. Ceux de Dr. Dooom et Dr. Octagon désignent Kool Keith aux rangs "
          "1 et 3, ceux de Bobby Digital RZA au rang 2,5, ceux de Deltron 3030 Del au rang 8. Seuls trois cas "
          "perdent l'auteur : Delusional Thomas (rang 35,5, voix et écriture volontairement déformées par Mac "
          "Miller ; sur le déguisement délibéré du style, voir Brennan et al., 2012), Snoop Lion (rang 61) et mgk (rang 25)."),

    ("fig", "figure_2_effets.png",
     "Figure 2. Effet de chaque changement, au-delà de la dérive temporelle. Points pleins : mots outils "
     "sans pronoms ; cercles : caractères. Bande grise : 90 % des coupures placebo du corpus concerné "
     "(plus large en français, où les phases sont plus courtes). « 1 bloc » : la phase ne compte qu'un "
     "seul bloc de texte."),
    ("h", "Quand la persona déplace le style : trois tests"),
    ("p", "Six comparaisons dépassent nettement les coupures placebo avec les mots outils sans pronoms : WZRD "
          "(1,78), Deltron 3030 (1,70), Dr. Octagon (1,38), Peter Punk vers le Disiz d'après (1,35), Snoop Lion "
          "(1,11) et, plus modestement, mgk (0,39). Ces valeurs sont proches de, voire supérieures à, la "
          "distance entre deux artistes. Toutes ont une valeur p placebo de 0,007 à 0,020. Les caractères, eux, "
          "ne voient presque rien : seules deux comparaisons y dépassent le seuil (Snoop Doggy Dogg face à Snoop "
          "Lion, Dr. Octagon face à Dr. Dooom). "
          "Le déplacement porte donc sur la grammaire de l'écriture plus que sur son vocabulaire de surface. Avec "
          "l'option 2, Peter Punk dépasse le seuil dans les deux sens : face à Disiz la Peste (0,75, p = 0,04) "
          "comme face au Disiz d'après (1,12, p = 0,01)."),
    ("p", "Trois explications techniques pourraient produire ces écarts sans que la persona y soit pour rien."),
    ("p", "**Le chant.** Ces projets quittent souvent le rap : reggae pour Snoop Lion, rock pour WZRD et Peter "
          "Punk, pop-punk pour mgk. Nous mesurons le registre de chaque chanson par la part de lignes répétées et "
          "le nombre de mots par ligne. Les personas chantées répètent bien plus leurs lignes (WZRD 0,58, Peter "
          "Punk 0,40, mgk 0,39, Snoop Lion 0,36). Pourtant, chez les témoins, la moitié la plus chantée d'une "
          "carrière ne s'éloigne pas de la moitié la plus rappée (R² ≤ 0,06 dans les deux langues et avec les deux options), alors que "
          "l'écart de registre y est plus grand que chez les cas. Le chant n'explique donc pas les effets."),
    ("p", "**Le thème.** Un album reggae parle de paix et de Jah, un album de science-fiction de vaisseaux. Les "
          "deux mesures par mots outils excluent ce vocabulaire. Les effets y persistent."),
    ("p", "**Les pronoms.** Une chanson d'amour s'adresse à « you ». En retirant les pronoms personnels et "
          "possessifs, les effets restent ou augmentent (WZRD 1,43 → 1,78 ; Deltron 1,28 → 1,70 ; Dr. Octagon "
          "0,91 → 1,38). Seuls mgk (0,64 → 0,39) et la comparaison entre Snoop Doggy Dogg et Snoop Lion "
          "(0,85 → 0,48) baissent sans disparaître."),

    ("h", "Qui tient la plume ?"),
    ("p", "Reste l'hypothèse la plus simple : d'autres personnes écrivent. Nous avons relevé les crédits "
          "d'écriture des albums de persona, et d'un album de référence sous le nom habituel. Un crédit ne "
          "sépare pas paroles et musique, et les producteurs y figurent souvent pour la composition ; ce qui "
          "compte est la présence d'auteurs qui ne sont pas producteurs."),
    ("table", ["Persona", "Crédits d'écriture", "Lecture"],
     [["Deltron 3030 (2000, 2013)", "Del + Dan the Automator (producteur), Kid Koala en 2013 ; Del crédité « lyricist »", "paroles de Del"],
      ["Dr. Octagon (1996, 2018)", "Kool Keith + Dan the Automator (producteur)", "paroles de Kool Keith"],
      ["WZRD (2012)", "Kid Cudi + Dot da Genius, son producteur habituel", "même équipe qu'en solo"],
      ["Snoop Lion (2013)", "5 à 14 auteurs par titre, dont Diplo, A. Rechtshaid, Angela Hunte ; un titre de Diane Warren seule", "écriture collective"],
      ["mgk (2020)", "Nick Long et Travis Barker sur presque tous les titres ; équipe différente en 2019", "nouvelle équipe"],
      ["Peter Punk (2010)", "aucun crédit publié trouvé", "inconnu"],
      ["Viktor Vaughn (2003)", "MF DOOM + ses producteurs", "même schéma, sans effet"]],
     "Tableau 2. Crédits relevés sur Wikipédia (2 décembre 2026) ; détail et sources dans credits_albums.csv."),
    ("p", "Snoop Lion et mgk sortent du raisonnement : leur écart peut venir simplement d'autres auteurs. Pour "
          "Snoop Lion, le retour à son style habituel après 2014 s'explique aussi bien par le retour à son "
          "écriture que par l'abandon de la persona. Deltron 3030 et Dr. Octagon résistent : l'auteur des "
          "paroles est documenté et inchangé, et leur seul co-auteur crédité est le producteur. Viktor Vaughn, "
          "construit sur le même schéma de crédits, ne bouge pas : le crédit du producteur n'explique donc rien "
          "à lui seul. Les deux cas qui résistent partagent toutefois ce producteur, Dan the Automator, qui conçoit "
          "ces albums comme des univers à part (science-fiction, médecin extraterrestre). WZRD résiste aussi, mais "
          "sur un seul bloc de texte."),

    ("h", "Discussion"),
    ("p", "La hiérarchie proposée par Skorinkin et Orekhov se retrouve, à un détail près : son critère n'est pas le "
          "nom. Un nouveau nom ne change rien. Un personnage joué dans l'univers habituel de l'artiste non plus : "
          "Viktor Vaughn ou Bobby Digital sont des costumes, pas des voix. Ce qui déplace l'écriture, dans les "
          "deux cas où l'auteur est établi, est un projet autonome, avec son univers, son producteur et sa "
          "grammaire propre. Le déplacement atteint alors la distance entre deux artistes."),
    ("p", "Revenons au masque. Si un artiste connu se cachait derrière Ziak, il faudrait deux conditions pour le "
          "retrouver : que son écriture n'ait pas été déplacée par un projet autonome, ce qui est le cas le plus "
          "fréquent, et que l'on dispose d'assez de textes. Avec une ou deux chansons, même un artiste présent "
          "dans la liste n'est premier qu'une à deux fois sur cinq. Un voisin dans un classement reste donc un "
          "indice, jamais une identification."),
    ("p", "**Limites.** Les cas nets sont peu nombreux : deux projets-personas à l'auteur documenté, et des phases "
          "parfois réduites à un seul bloc (WZRD, Peter Punk). Les 92 tests (23 comparaisons × 4 mesures) ont une "
          "résolution de 1/151 au mieux : aucune valeur isolée ne survit à une correction de Bonferroni, et c'est la "
          "convergence des cas qui porte les conclusions. Les featurings ne sont pas exclus du corpus américain ; "
          "en français, les deux options de traitement des featurings concordent. Certaines "
          "personas sont repérées par l'année de sortie, pas par une page propre. Les crédits viennent de "
          "Wikipédia, sans accès aux livrets ni aux déclarations de droits ; ceux de Peter Punk restent introuvables."),

    ("h", "Conclusion"),
    ("p", "Une chanson ne suffit pas à reconnaître son auteur : il en faut plusieurs, et le temps brouille la "
          "piste. Changer de nom ne change pas l'écriture, et jouer un personnage dans son propre univers ne la "
          "change pas non plus. Seuls des projets autonomes, conçus comme des mondes à part, la déplacent "
          "d'une distance comparable à celle qui sépare deux artistes. Mais même alors, avant d'attribuer ce "
          "déplacement à la persona, il faut vérifier qui tient la plume."),

    ("refs", [
        "Brennan, M., Afroz, S. et Greenstadt, R. (2012). Adversarial stylometry: Circumventing authorship recognition "
        "to preserve privacy and anonymity. ACM Transactions on Information and System Security, 15(3).",
        "Burrows, J. (2002). 'Delta': a measure of stylistic difference and a guide to likely authorship. Literary "
        "and Linguistic Computing, 17(3), 267–287.",
        "Evert, S., Proisl, T., Jannidis, F., Reger, I., Pielström, S., Schöch, C. et Vitt, T. (2017). Understanding "
        "and explaining Delta measures for authorship attribution. Digital Scholarship in the Humanities, 32(suppl. 2), ii4–ii16.",
        "Skorinkin, D. et Orekhov, B. (2023). Hacking stylometry with multiple voices: Imaginary writers can override "
        "authorial signal in Delta. Digital Scholarship in the Humanities, 38(3), 1247–1266.",
        "Smith, P. W. H. et Aldridge, W. (2011). Improving authorship attribution: Optimizing Burrows' Delta method. "
        "Journal of Quantitative Linguistics, 18(1), 63–88.",
        "Données : corpus LRFAF (regicid, Hugging Face) et archives Genius du projet ; theelderemo/genius-lyrics-cleaned "
        "(Hugging Face, licence MIT), dérivé de « Genius Song Lyrics with Language Information » (carlosgdcj, Kaggle). "
        "Code et résultats : dossier Heteronymes/ du projet.",
    ]),
]
