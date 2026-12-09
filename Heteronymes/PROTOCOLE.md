# Pseudonymes et hétéronymes : un changement de nom change-t-il le style ?

Lancement du projet le 2 décembre 2026. Ce dossier est indépendant de l'enquête Ziak.
Il réutilise le corpus strict sans featurings, et le nettoyage de la validation
d'alias : notices Genius retirées, invités exclus, noms d'artiste neutralisés.

## Question

Quand un artiste change de pseudonyme, son style textuel change-t-il davantage
que ce que produit le simple passage du temps ? Si oui, de combien, sur une échelle
allant de « même artiste » à « autre artiste » ?

Hypothèse : l'effet croît avec la profondeur du changement d'identité.
1. Changement cosmétique du nom (Maître Gims → Gims).
2. Nouvelle persona successive (Disiz la Peste → Disiz Peter Punk → Disiz).
3. Hétéronyme simultané, à la Pessoa (MF DOOM / Viktor Vaughn).

Référence : Skorinkin & Orekhov (2023), *Digital Scholarship in the Humanities*
38(3). Selon eux, chez Pessoa, les hétéronymes sont aussi éloignés entre eux sous
Delta que des auteurs distincts, alors que de simples pseudonymes ne le sont pas.

## Cas recensés

| Artiste | Phases | Type | Statut |
|---|---|---|---|
| Gims | Maître Gims (2005–2018) → Gims (2019–) | 1 | retenu |
| Dinos | Dinos Punchlinovic (2011–2016) → Dinos (2018–) | 1 | retenu ; date non sourcée, 2017 écartée |
| Ateyaba | Joke (2009–2017) → Ateyaba (2018–) | 2 | retenu |
| Disiz | Disiz la Peste (–2009) → Peter Punk (album 2010) → Disiz (2012–) | 2 | retenu ; Peter Punk = 1 seul bloc |
| Black M | Black Mesrimes → Black M | 1 | exclu : presque rien avant, en solo |
| Gazo | Bramsou → Gazo | 1 | exclu : 2 titres avant 2020 |
| Stavo (13 Block) | DeTess → Deusté → Stavo | 1 | exclu : groupe, pas de corpus solo |
| Fuzati | Klub des Loosers / Fuzati | 3 | exclu : aucun titre solo dans le corpus strict |
| Sofiane / Fianso | deux noms utilisés en parallèle | – | exclu : pas une rupture datée |
| Fatal Bazooka (M. Youn) | persona comique | 3 | exclu : pas de corpus sous le vrai nom |
| Lorenzo / Mister V | deux personnes distinctes (cousins) | – | écarté |

Sources de vérification : CNews (2024), intrld.com, Wikipedia (Disiz, Dinos), Wikimonde, BnF (Fianso).
Le détail des phases est dans `cas.csv`.

**Le corpus français ne fournit que 4 cas exploitables.** C'est suffisant pour
le pilote, pas pour une conclusion. Pour atteindre 15 à 25 cas, il faut un
corpus anglophone (voir la suite).

## Méthode (`pilote.py`)

1. **Blocs** : chaque phase est découpée en blocs chronologiques de chansons entières
   d'au moins 1 500 tokens. Un bloc ne traverse jamais un changement de nom.
2. **Deux méthodes classiques** : Cosine Delta sur 2 000 trigrammes de caractères,
   et Delta de Burrows sur les 300 mots les plus fréquents.
3. **Dérive temporelle** : pente « distance en fonction de l'écart en années »,
   estimée sur 305 artistes témoins (effets fixes par artiste).
4. **Effet du pseudonyme** : distance moyenne des paires de blocs qui traversent le
   changement, moins la distance attendue pour cet artiste au même écart temporel.
   Résultat ramené sur une échelle : 0 = deux blocs du même artiste à la même
   époque ; 1 = deux artistes différents contemporains (± 2 ans).
5. **Placebo** : même calcul chez chaque témoin, avec une coupure arbitraire au milieu de
   sa carrière. Le résultat donne la distribution de l'effet sans changement de nom.
6. **Attribution classique** : on vérifie si les blocs postérieurs au changement
   retrouvent l'artiste parmi 306 candidats. La comparaison se fait (a) avec des
   témoins au même écart temporel, (b) avec le même artiste sans traverser le changement.

## Résultats du pilote français (`resultats/fr/`, `figures/fr/01_effet_pseudonyme.png`)

- **Aucun changement de nom ne se distingue des coupures arbitraires.** Sur
  l'échelle 0–1, les effets vont de −0,26 à +0,36. Toutes les valeurs p placebo
  sont ≥ 0,15. Gims, Dinos et Ateyaba sont proches de 0 avec les deux méthodes.
- **Peter Punk est le seul signal orienté dans le sens attendu.** Il est plus
  éloigné de ses deux voisins qu'eux ne le sont entre eux, une fois le temps
  pris en compte (Burrows : +0,24 et +0,36 ; caractères : +0,09). Mais il repose
  sur un seul bloc, et la persona est confondue avec le passage au rock.
- **Les méthodes classiques perdent souvent l'artiste après le changement.** Rang
  médian 13 à 34 en caractères, contre 5 à 7 pour les témoins au même écart. Mais
  elles le perdent aussi *sans* changement de nom chez Gims et Disiz (rang 16 à
  41 dans une même phase). La difficulté tient donc à la variabilité de ces
  artistes, pas au pseudonyme. C'est précisément le biais qu'une étude naïve
  « avant / après » attribuerait à tort au changement de nom.

Conclusion provisoire : un changement de nom cosmétique ou successif ne laisse
pas, dans ce corpus, de trace stylométrique séparable de la dérive temporelle.
Seul un vrai changement de persona et de genre (Peter Punk) pointe dans ce sens.

## Limites (corpus français)

- 4 cas, dont un avec une phase d'un seul bloc ; aucune valeur p n'est confirmatoire.
- Dates de rupture parfois approximatives (Dinos).
- Persona, genre musical, producteurs et éventuelles plumes extérieures ne sont pas séparables.
- Paramètres du pilote (1 500 tokens, 2 000 / 300 traits) fixés sans recherche de sensibilité.

## Cas anglophones (`cas_anglophones.csv`)

16 cas recensés le 2 décembre 2026 : 7 hétéronymes simultanés (type 3), 3 personas
successives, 6 changements de nom. Le type 3, absent du corpus français, est le
mieux couvert : MF DOOM / Viktor Vaughn, Kool Keith / Dr. Octagon / Dr. Dooom /
Black Elvis, RZA / Bobby Digital, Mac Miller / Delusional Thomas. Snoop Lion et
WZRD (Kid Cudi) reproduisent le schéma de Peter Punk : persona et virage de
genre. Puff Daddy est exclu, car l'écriture par des tiers est documentée.

### Données

Source retenue le 2 décembre 2026 : [theelderemo/genius-lyrics-cleaned](https://huggingface.co/datasets/theelderemo/genius-lyrics-cleaned)
(Hugging Face, licence MIT, 2,56 Go). C'est un dérivé anglais, nettoyé, du jeu Kaggle de carlosgdcj.
`collecte_anglophone.py` télécharge les 10 fichiers un par un et ne garde que le
rap et les pages des cas. Il les enregistre dans `cache/anglophone/` (non versionné),
avec leurs empreintes SHA-256 dans `provenance.json`.

**Limite propre à cette version** : la liste des invités a été supprimée, et
les balises de section ont perdu le nom des interprètes. Contrairement au corpus
français, les featurings ne sont donc pas exclus. Des couplets d'invités diluent
le style de chaque artiste, ce qui tire les distances vers le haut, de la même
façon pour les cas et pour les témoins.

Phases (`cas_en.csv`) : une persona = sa propre page Genius. Exceptions : Bobby
Digital (années des albums sur la page RZA), K.Dot (≤ 2008, 2009 écartée), Common
Sense (≤ 1994), Snoop Doggy Dogg (≤ 1997), mgk (≥ 2020). Absents du jeu ou non
séparables : Black Elvis, Mos Def / Yasiin Bey ; Kanye / Ye exclu. Témoins :
les 150 pages rap solo les plus fournies (≥ 60 titres, ≥ 6 ans de carrière),
hors groupes et hors personas connues. 15 367 blocs en tout.

### Résultats du pilote anglophone (`resultats/en/`, `figures/en/`)

Effet sur l'échelle 0 (même artiste, même époque) à 1 (autre artiste), au-delà
de la dérive temporelle ; p = rang parmi 150 coupures arbitraires de témoins.

| Cas | Type | Caractères | Burrows (mots) | Blocs de la persona |
|---|---|---|---|---|
| Snoop Doggy Dogg → Snoop Dogg | 1 | −0,20 | −0,35 | 96 |
| K.Dot → Kendrick Lamar | 1 | 0,02 | −0,21 | 61 |
| Common Sense → Common | 1 | 0,23 | −0,50 | 58 |
| Machine Gun Kelly → mgk (pop-punk) | 1–2 | 0,33 (p = 0,08) | 0,27 | 9 |
| Snoop Dogg → Snoop Lion (reggae) | 2 | 0,35 (p = 0,07) | **1,80 (p = 0,007)** | 3 |
| Snoop Lion → Snoop Dogg (retour) | 2 | −0,03 | **1,29 (p = 0,007)** | 3 |
| Kid Cudi → WZRD (rock) | 2 | −0,16 | **1,70 (p = 0,007)** | 1 |
| MF DOOM / Viktor Vaughn | 3 | 0,20 | −0,14 | 7 |
| RZA / Bobby Digital | 3 | −0,02 | 0,13 | 18 |
| Kool Keith / Dr. Octagon | 3 | −0,03 | **0,77 (p = 0,013)** | 11 |
| Kool Keith / Dr. Dooom | 3 | −0,25 | 0,13 | 9 |
| Dr. Octagon / Dr. Dooom | 3 | **0,50 (p = 0,033)** | 0,30 | 9 / 11 |
| Del / Deltron 3030 | 3 | 0,14 | **1,40 (p = 0,007)** | 9 |
| Mac Miller / Delusional Thomas | 3 | 0,37 (p = 0,07) | −0,19 | 2 |

Placebos (coupures arbitraires) : médiane 0,06 (caractères) et 0,05 (Burrows) ;
95ᵉ centile 0,38 et 0,34.

Lecture :
- **Un changement de nom seul ne change rien** (type 1, trois cas, les deux
  méthodes) : on retrouve le résultat français sur Gims, Dinos et Ateyaba.
- **Les effets forts apparaissent quand le projet change de genre musical** :
  Snoop Lion (reggae), WZRD (rock), et dans une moindre mesure mgk (pop-punk)
  et Peter Punk en français. Ils se voient surtout avec Burrows. La section
  suivante vérifie si c'est le genre lui-même qui les produit : en bonne partie, non.
- **Les hétéronymes simultanés sont partagés** : deux cas ne s'éloignent pas
  (MF DOOM / Viktor Vaughn, RZA / Bobby Digital), deux le font avec Burrows
  (Dr. Octagon, Deltron 3030). Rien n'est stable d'une méthode à l'autre.
- **L'attribution classique retrouve presque toujours l'auteur derrière un hétéronyme.**
  Rang médian de l'artiste parmi 151 candidats (caractères / Burrows) : Viktor
  Vaughn → MF DOOM 1 / 2 ; Dr. Dooom → Kool Keith 1 / 1 ; Dr. Octagon 3 / 1 ;
  Bobby Digital → RZA 2,5 / 4 ; Deltron 3030 → Del 8 / 5. L'auteur est perdu
  dans trois cas : Delusional Thomas (35,5 / 30, voix et écriture volontairement
  déformées), Snoop Lion (61 / 21) et mgk (25 / 42). Les deux derniers
  correspondent à un changement de genre. Pour les simples changements de nom,
  le rang se dégrade surtout avec l'écart temporel. K.Dot → Kendrick (20 / 13) et
  Common Sense → Common (30,5 / 9) sont plus difficiles que les témoins au même
  écart en caractères (4 et 3), mais pas avec Burrows (10 et 9).
- **Prudence statistique** : 34 comparaisons et une résolution de 1/151. Aucun
  effet ne survit à une correction de Bonferroni (seuil 0,0015). Les phases à 1
  ou 3 blocs (WZRD, Snoop Lion, Delusional Thomas) sont fragiles.

## Persona ou genre ? (`separation_genre.py`, 2 décembre 2026)

Deux explications « techniques » pourraient produire les effets de Snoop Lion,
WZRD, mgk, Deltron ou Peter Punk sans que la persona y soit pour rien : le
passage du rap au chant, et le vocabulaire thématique d'un projet (jah, peace,
etc.). Chacune est testée séparément.

**1. Le registre chanté.** Pour chaque chanson, deux mesures tirées des paroles
brutes : la part des lignes répétées (refrains) et le nombre de mots par ligne.
Score = z(répétition) − z(mots par ligne). Les étiquettes Genius ne servent pas,
car la page Snoop Lion est étiquetée « rap ». Les personas chantées répètent
bien davantage leurs lignes : WZRD 0,58, mgk 0,39, Snoop Lion 0,36, Peter Punk
0,40, contre 0,21 à 0,37 sous le nom habituel. Chez chaque témoin, on coupe
ensuite la carrière en une moitié plus chantée et une moitié plus rappée, puis
on mesure l'effet entre ces deux moitiés.

**Résultat : chanter davantage ne déplace pas le style d'un artiste ordinaire.**
La pente « effet ~ écart de registre » est quasi nulle (R² ≤ 0,05, quelles que
soient la méthode et la langue). Pourtant, les écarts de registre des témoins
(médiane 1,7 à 2,0) dépassent ceux des cas (au plus 1,15). Le registre n'explique
donc ni Snoop Lion, ni WZRD, ni Deltron, ni Dr. Octagon. L'effet attendu du seul
registre y reste inférieur à 0,1 (`07_effet_net_registre.csv`,
`figures/*/02_persona_ou_registre.png`).

**2. Le thème.** On refait le calcul avec un Delta de Burrows limité à une liste
fermée de mots outils (pronoms, déterminants, prépositions, auxiliaires,
négation ; listée dans `pilote.py`). Les mots qui portent le thème n'entrent
plus en compte.

| Comparaison | Type | Mots outils | sans pronoms | p placebo (sans pronoms) | Remarque |
|---|---|---|---|---|---|
| Snoop Doggy Dogg → Snoop Dogg · K.Dot → Kendrick · Common Sense → Common | 1 | 0,06 · −0,07 · −0,53 | 0,08 · −0,10 · −0,39 | ≥ 0,4 | nul |
| Gims · Dinos · Ateyaba (fr) | 1–2 | −0,50 · −0,49 · −0,09 | −0,48 · −0,72 · −0,01 | ≥ 0,7 | nul |
| Kid Cudi → WZRD | 2 | **1,43** | **1,78** | 0,007 | 1 bloc |
| Snoop Dogg → Snoop Lion | 2 | **1,13** | **1,11** | 0,007 | 3 blocs |
| Snoop Lion → Snoop Dogg (retour) | 2 | **0,77** | **0,54** | 0,020 | le retour efface l'écart |
| Machine Gun Kelly → mgk | 1–2 | **0,64** | **0,39** | 0,020 | moitié due aux pronoms |
| Peter Punk → Disiz (fr) | 2 | **1,33** | **1,35** | 0,010 | 1 bloc |
| Del → Deltron 3030 | 3 | **1,28** | **1,70** | 0,007 | |
| Kool Keith → Dr. Octagon | 3 | **0,91** | **1,38** | 0,007 | |
| Kool Keith → Dr. Dooom | 3 | −0,25 | 0,03 | 0,59 | |
| MF DOOM → Viktor Vaughn | 3 | −0,29 | −0,46 | 1,00 | |
| RZA → Bobby Digital | 3 | 0,00 | 0,01 | 0,67 | |
| Mac Miller → Delusional Thomas | 3 | −0,35 | −0,65 | 1,00 | perdu en attribution |

**Sans les pronoms** (pronoms personnels et possessifs retirés de la liste,
quatrième méthode `burrows_outils_sans_pronoms`) :
- les effets des projets-personas **restent ou augmentent** : WZRD 1,78, Deltron
  1,70, Dr. Octagon 1,38, Peter Punk 1,35, Snoop Lion 1,11 face au Snoop Dogg
  des années 1998–2011. Ils ne tiennent donc pas à qui l'on s'adresse dans la chanson ;
- deux effets baissent : mgk (0,64 → 0,39) et Snoop Lion face à Snoop Doggy
  Dogg (0,85 → 0,48). Une partie de ces écarts venait des pronoms, mais il en
  reste au-delà du seuil des placebos (0,32) ;
- les changements de nom seuls et les personnages restent nuls ;
- le registre chanté n'explique toujours rien chez les témoins (R² ≤ 0,06).

**Lecture.**
- Les effets forts **survivent** au retrait du thème et ne s'expliquent pas par
  le registre. Ils touchent la façon d'écrire elle-même : la répartition des
  pronoms, des articles, de la négation.
- La frontière ne passe donc pas entre « nom » et « hétéronyme », mais entre
  deux sortes de personas. Les **projets-personas** ont leur propre son et leur
  univers (Snoop Lion, WZRD, Deltron 3030, Dr. Octagon, Peter Punk, mgk) et
  déplacent l'écriture de 0,6 à 1,4, soit à peu près la distance entre deux
  artistes. Les **personas-personnages** sont incarnées par le même rappeur dans son
  propre univers (Viktor Vaughn, Bobby Digital, Dr. Dooom) et ne la déplacent pas.
- Delusional Thomas est un cas à part. Aucun effet n'apparaît sur les mots
  outils, mais l'attribution perd Mac Miller. Le déguisement est lexical, pas grammatical.
- Le retour de Snoop Dogg à son nom (2014 et après) le ramène près de son style
  antérieur : la persona était réversible.

**Ce qui n'est pas exclu.**
- Les pronoms : contrôlés. Retirés, ils n'expliquent qu'une partie de mgk et de
  Snoop Lion face à Snoop Doggy Dogg (voir ci-dessus).
- Les co-auteurs : relevés ci-dessous. Ils séparent les projets-personas en deux
  groupes. Les featurings ne sont toujours pas exclus du corpus anglophone.
- Phases d'un à trois blocs (WZRD, Peter Punk, Snoop Lion, Delusional Thomas).
- 17 comparaisons × 4 méthodes, résolution de 1/151 : aucun résultat isolé
  n'est confirmatoire. La convergence est plus solide que chaque valeur p prise
  à part. Avec les mots outils, les cinq projets-personas anglophones dépassent
  le 95ᵉ centile des placebos (0,33). Peter Punk ne le dépasse que face au
  Disiz d'après (1,33 > 0,70), pas face à Disiz la Peste (0,43). Aucun
  changement de nom seul ne le dépasse. Il en va de même sans les pronoms
  (seuils de 0,32 en anglais et de 0,69 en français).

## Co-auteurs crédités (`credits_albums.csv`, 2 décembre 2026)

Les crédits « Writer(s) » ont été relevés sur Wikipédia pour chaque album de
persona, et pour un album de référence sous le nom habituel. Un crédit d'auteur
ne sépare pas paroles et musique : un producteur y figure souvent pour la
seule composition. Ce qui compte, c'est la présence d'**autrices et auteurs
qui ne sont pas producteurs**.

| Persona | Crédits | Lecture |
|---|---|---|
| Deltron 3030 (2000, 2013) | Del + Dan the Automator (producteur), Kid Koala en 2013 ; Del crédité « lyricist » | paroles de Del |
| Dr. Octagon (1996, 2018) | Kool Keith + Dan the Automator (producteur) | paroles de Kool Keith |
| WZRD (2012) | « WZRD » = Kid Cudi + Dot da Genius, son producteur habituel | même équipe que sous le nom Kid Cudi |
| Snoop Lion, *Reincarnated* (2013) | 5 à 14 auteurs par titre : Diplo, Rechtshaid, Angela Hunte (8 titres), Bain, Henry, Hershey ; un titre écrit par Diane Warren seule | **écriture collective** |
| mgk, *Tickets to My Downfall* (2020) | Nick Long et Travis Barker sur presque tous les titres | **nouvelle équipe d'écriture**. *Hotel Diablo* (2019) était déjà co-écrit, mais avec une autre équipe (B. Allen, S. Basil) |
| Peter Punk, *Dans le ventre du crocodile* (2010) | aucun crédit sur Wikipédia | inconnu |
| Viktor Vaughn (sans effet) | MF DOOM + ses producteurs | même schéma que Deltron et Dr. Octagon, mais sans effet |

**Conséquences.**
- **Snoop Lion n'est plus un cas de persona.** Son écart de style peut venir
  simplement d'autres plumes. Le retour vers le style antérieur après 2014
  s'explique aussi bien par le retour à son écriture habituelle.
- **mgk** est dans le même cas : l'écart (0,39 sans pronoms) coïncide avec un
  changement d'équipe d'écriture.
- **Deltron 3030 et Dr. Octagon résistent.** L'auteur des paroles reste le même,
  et le seul co-auteur crédité est le producteur. Viktor Vaughn a la même
  structure de crédits sans aucun effet : le crédit du producteur n'explique donc
  rien à lui seul. Il reste une coïncidence à noter : les deux personas qui
  s'éloignent ont le même producteur, Dan the Automator, qui conçoit ces
  projets comme des univers (science-fiction, médecin extraterrestre).
- **WZRD** résiste aussi, mais repose sur un seul bloc de texte.
- **Peter Punk** reste à documenter (livret de l'album, SACEM).

## Option 2 des featurings (corpus français, 3 décembre 2026)

Option 1 (référence) : tout titre avec un invité identifié est retiré.
Option 2 (`--corpus fr2`, `resultats/fr2/`) : on part de `corpus_sans_invites.csv`, on garde
ces titres et on n'en retire que les couplets des invités (`texte_selon_option(..., "parties")`).
Le nettoyage est le même, et les artistes sont restreints à ceux de l'option 1, pour que seule
la règle des featurings change. Résultat : 6 434 blocs au lieu de 5 300, et 308 témoins.

| Comparaison | Mots outils sans pronoms, option 1 | option 2 | p placebo (option 2) |
|---|---|---|---|
| Maître Gims → Gims | −0,48 | −0,13 | 0,88 |
| Dinos Punchlinovic → Dinos | −0,71 | −0,75 | 0,99 |
| Joke → Ateyaba | −0,01 | 0,23 | 0,30 |
| Disiz la Peste → Peter Punk | 0,50 | **0,75** | 0,04 |
| Peter Punk → Disiz | **1,35** | **1,12** | 0,01 |

95ᵉ centile des placebos (option 2) : 0,63 ; caractères inchangés (0,46).
- Les conclusions ne changent pas. Les changements de nom restent nuls, et Peter Punk se
  renforce : il dépasse maintenant le seuil dans les deux sens. Son album, sans invités, reste
  un seul bloc.
- Le registre n'explique toujours rien chez les témoins (R² = 0,00 avec les quatre mesures).
- Attribution par chanson (305 candidats) : quasi identique à l'option 1 (période suivante :
  17 % pour 1 chanson, 54 % pour 8). Gims devient encore moins reconnaissable dans sa
  propre période (rang 112 au lieu de 39).

## Analyse de robustesse après relecture (`robustesse.py`, 3 décembre 2026)

La relecture du manuscrit a relevé cinq problèmes. Vérification faite dans le code :
1. **Multiplicité** : fondé. 92 tests et un p minimal de 1/151 ; rien ne survivait à une correction.
2. **Placebos non appariés** : fondé, et c'est le point décisif. Les placebos coupaient chaque
   témoin en deux moitiés de carrière (des dizaines de blocs), alors que WZRD et Peter Punk n'ont
   qu'un bloc. La statistique d'une petite phase est bien plus variable : la significativité était gonflée.
3. **Dépendance des paires** : en partie seulement. L'inférence se faisait déjà par artiste, mais
   sans intervalle d'incertitude.
4. **Dérive** : fondé. La dérive était linéaire, avec une pente commune et un intercept par artiste.
5. **Absence de preuve ≠ preuve d'absence** : fondé.

Réponse (`resultats/*/09_robustesse.csv`, placebos dans `09_placebos_apparies.csv.gz`) :
- **comparaison locale** : au plus 6 blocs de chaque côté, au plus près de la transition ;
- **placebos appariés** : jusqu'à 4 000 fenêtres de même structure chez les témoins (contiguës et
  d'écart voisin pour un changement successif ; répartition aléatoire dans une fenêtre pour un
  hétéronyme simultané) ;
- **multiplicité** : max-T sur les 4 mesures, puis Holm sur les comparaisons de chaque corpus ;
- **incertitude** : IC à 95 % par bootstrap des blocs dans chaque phase (seulement si les deux phases
  ont au moins 3 blocs) ;
- **équivalence** : IC à 90 % contenu dans [−0,5 ; 0,5] ;
- **dérive** : variantes logarithmique, pente propre à l'artiste, sans correction.

Résultats :
- **Un seul écart survit : Deltron 3030** (1,54, IC [0,59 ; 2,84], p Holm = 0,003). Les 4 mesures
  et les 4 dérives concordent (1,45 à 1,60).
- **Suggestifs, non significatifs après correction** : Dr. Octagon (p max-T 0,006 → Holm 0,07),
  Dr. Dooom (0,009 → 0,10), Snoop Lion → Snoop Dogg revenu (0,009 → 0,10).
- **Changements de nom** : aucun écart détecté. Un seul est équivalent à zéro (Snoop Doggy Dogg →
  Snoop Dogg) ; les autres sont indéterminés, avec des IC jusqu'à 1,46.
- **Non informatifs** (phase de moins de 3 blocs) : WZRD, Peter Punk (dans les deux sens), Delusional
  Thomas. Pour eux, le 95ᵉ centile des placebos vaut 1,6 à 2,4.
- L'option 2 du corpus français ne change rien.

Les résultats « globaux » des sections précédentes (WZRD 1,78, Dr. Octagon 1,38, Peter Punk 1,35…)
sont donc à lire comme exploratoires. L'analyse appariée ne les confirme pas.

## Conclusion provisoire (révisée le 3 décembre 2026)

Une chanson ne suffit pas à reconnaître son auteur. Les changements de nom étudiés ne présentent pas
d'écart détectable, sans qu'on puisse exclure des écarts modérés (sauf Snoop Doggy Dogg, équivalent à
zéro). Un seul projet-persona, Deltron 3030, déplace nettement l'écriture, et son parolier est le
même. La conclusion des sections précédentes sur « l'autonomie du projet » ne repose que sur ce seul cas.

## Seconde relecture (4 décembre 2026)

Vérifications :
- **Équivalence (Snoop Doggy Dogg)** : correcte. IC 90 % [−0,42 ; 0,43] ⊂ [−0,5 ; 0,5]. Les IC 90 %
  et les tests d'équivalence (TOST) pour les marges 0,25 / 0,5 / 0,75 sont maintenant publiés.
- **Fuite dans l'attribution** : aucune, car référence et requêtes sont disjointes. Le protocole est
  maintenant explicite ; 100 tirages ; IC par bootstrap des artistes (`08_attribution_par_chanson.csv`).

Ajouts :
- `noyau.py` : distances calculées à la demande (pour des blocs plus courts et des paires inter-artistes).
- `robustesse.py --tmin 750 | 3000` : Deltron 3030 reste significatif aux trois tailles (Holm 0,006 /
  0,003 / 0,003). Dr. Octagon ne l'est qu'à 3 000 mots, Dr. Dooom et le retour de Snoop Dogg qu'à 750.
- **Placebos appariés aussi sur la variabilité** interne de l'artiste : aucune conclusion ne change.
- `ziak_web7.py` (`resultats/ziak_web7/`) : rang dans une galerie contemporaine, calibration
  même auteur / auteurs différents, rapport de vraisemblance, AUC, contrôles positifs, périodes de Ziak.
  - web7 (2016-2019) se classe de 83e à 159e sur 245 artistes contemporains, jamais dans les 5 premiers.
  - L'écart web7–Ziak (0,52) est au 94e centile des paires même auteur ; RV de 0,05 à 0,59 selon la
    mesure : penche modérément vers des auteurs différents.
  - AUC de 0,96 à 0,98 ; contrôles positifs reconnus dans 3 cas sur 4 (Dinos manqué).
  - Seule exception : les caractères, sur la période Essonne History X (0,24).
  - Conclusion : pas la proximité attendue d'une plume commune peu transformée. Une plume
    transformée ou partagée (H3) n'est pas exclue.
- Source de la rumeur : Génération, 4 avril 2023 (les liens Interlude cités en relecture sont introuvables).
- Article restructuré autour de Ziak (9 pages) : schéma du protocole, encadré de lecture, tableau de
  synthèse, figure en panneaux, figure Ziak/web7, annexe détaillée.

## Suite proposée

1. **Plus de projets-univers dont l'auteur est documenté** : seuls deux cas nets
   (Deltron 3030, Dr. Octagon) portent la conclusion. Chercher d'autres projets
   conçus avec un producteur (par exemple d'autres albums de Dan the Automator)
   et documenter Peter Punk (livret, SACEM).
2. **Expérience contrôlée « même artiste, texte modifié »** : réécrire des
   textes connus (substitutions lexicales, réécriture « dans le style de » par
   un LLM), puis mesurer à partir de quel degré de modification les méthodes
   perdent l'auteur. C'est l'étalonnage avant les cas réels.
3. **Sensibilité** : blocs de 1 000 et 3 000 tokens, n-grammes de mots, petites phases (Peter Punk, WZRD, Snoop Lion) en blocs plus courts.
4. Passage en notebook, comme l'étude Ziak, une fois le protocole stabilisé.

## Troisième relecture (décembre 2026)

Scripts : `revue3.py` (graine 20261205), `ziak_validation.py` (graine 20261206), `parametres_echelle.py`.

- **p max-T de Snoop Doggy Dogg (0,028 pour un effet de −0,02)** : pas une erreur. La statistique max-T teste « au moins une des quatre mesures » ; elle est portée par les trigrammes de caractères (effet 0,56). Après Holm : 0,26. Sorties : `resultats/{fr,en}/10_audit_inference.csv`.
- **Fenêtres placebo qui se recouvrent** : avec un poids égal par témoin, et avec des placebos appariés aussi sur l'écart de registre, les conclusions ne changent pas. Deltron 3030 reste à p de Holm < 0,01. Dr. Octagon oscille autour de 0,05 selon le tirage (0,040 à 0,072).
- **Corrélations entre mesures** (Spearman, placebos) : 0,24 à 0,91 ; `10_correlations_mesures.csv`.
- **Pseudo-hétéronymie** (`resultats/en/11_pseudo_heteronymes.csv`) : 2 découpages thématiques sur 149 (Logic, XXXTENTACION) et 0 découpage de registre sur 150 atteignent Deltron (1,53 dans le même espace).
- **Deltron en détail** (`12_deltron_*.csv`) : Deltron 2000 → 2013 −0,44 ; Del ~2000 → Deltron 2000 1,04 ; Del ~2013 → Deltron 2013 1,58 ; rang de Del parmi 151 candidats : médiane 12 (4 à 44).
- **Ziak / web7** (`resultats/ziak_web7/08`–`11`) :
  - validation séparée par artiste : AUC 0,96 sur 20 découpages ;
  - rapport de vraisemblance de web7 : bootstrap par artiste 0,59 [0,42 ; 0,81] ;
  - sous-ensembles de 6 blocs sur 18 : rapport > 1 dans 23 % des tirages ; avec les 18 blocs, rang 121 ;
  - le changement de nom de Dinos donne 0,53, comme web7–Ziak (0,52).
- **Échelle s** : la distance entre artistes ne dépasse que de 9 à 10 % la distance intra-artiste (`resultats/parametres_effet.csv`).
