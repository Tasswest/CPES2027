# Retrouver un ancien pseudonyme : protocole du 18 novembre 2026

Cette expérience complète l'étude de Ziak. Elle conserve la distinction entre
**classement d'un candidat**, **décision de rapprochement** et **identité civile**.
Elle ne transforme pas un crédit d'interprète en preuve d'identité d'auteur.

## Hypothèse et décision principale

La question est : des textes ultérieurs permettent-ils de retrouver les textes
antérieurs d'un artiste, parmi une galerie de rappeurs, malgré une période et des
albums distincts ? Une seconde expérience retire complètement le bon artiste
de cette galerie : une attribution acceptée devient alors un faux positif.

La décision principale est fixée **avant l'examen des résultats** : caractères +
Cosine Delta, références d'au moins 3 000 tokens, trois requêtes de chansons
entières d'au moins 3 000 tokens chacune. Un candidat doit être premier dans
les trois blocs, qui ne partagent aucune chanson. Son score est la plus faible
similarité obtenue dans ces trois blocs. Sans trois blocs concordants, on s'abstient.

Sur les artistes de calibration dont le bon auteur a été retiré, on estime une
valeur de dépassement : `(1 + nombre de scores négatifs >= score observé) / (n+1)`.
Les cas sans concordance ont un score de moins l'infini. Le seuil est 0,05 et
les égalités sont traitées conservativement. Avec moins de 19 contrôles négatifs,
la résolution ne permet pas d'accepter un cas à ce seuil. Cette valeur n'est
ni une probabilité d'identité, ni une garantie de transfert au cas Ziak.

LUAR, CISR, les autres volumes et les albums complets sont des **analyses de
sensibilité**. Leurs seuils sont évalués séparément ; on ne choisit pas après
coup la combinaison qui rapproche le plus un candidat de Ziak. Les décisions
exploratoires à 5 % ne contrôlent pas un risque global sur tous les modèles,
volumes et candidats examinés. La colonne `decision_primaire` identifie le test
prévu pour la conclusion principale.

## Données et vérités de référence

Les paroles viennent exclusivement des sources locales déjà collectées : corpus
strict sans featurings, archives Genius et transcriptions existantes. Le nettoyage
normalisé réutilise les fonctions actuelles du notebook. Les titres de moins
de 100 tokens, doublons exacts, textes communs à plusieurs artistes, remixes et
lives identifiés sont exclus. La galerie d'anciens corpus n'inclut que des
chansons antérieures à 2020. Les groupes répertoriés et plusieurs groupes
supplémentaires explicitement nommés dans le code sont écartés.

Un contrôle supplémentaire a identifié des notices éditoriales Genius parfois
conservées avant les paroles, y compris dans le corpus historique. Cette
expérience repart uniformément des archives balisées et retire le contenu
précédant le marqueur de paroles ou l'interface « Read More », avant tout
calcul. Les intros chantées sans marqueur éditorial sont préservées. Les
différences et exclusions sont exportées dans `nettoyage_notices_genius.csv`.
Les anciens résultats ne doivent pas être assimilés à ceux de ce nettoyage.

Les mentions textuelles du propre nom de l'artiste et de ses alias explicitement
répertoriés sont aussi neutralisées, pour tous les systèmes. Un contrôle sans
renommage ne doit pas être artificiellement reconnu parce qu'il répète son nom
dans ses anciennes et nouvelles chansons. Cette neutralisation ne prétend pas
recenser tous les surnoms informels ; ses effets sont également audités.

Une révision documentée du parsing distingue aussi les crédits « Produit par… »,
les en-têtes « Parole de… », les samples explicités et les noms d'intervenants.
Les crédits ne sont pas des featurings ; les sections de sample sont retirées
sans exclure le titre entier. Les cas encore non résolus sont écartés par
précaution, sans les déclarer tous comme des featurings confirmés. Un premier
passage antérieur à cette correction est conservé dans les sauvegardes locales ;
la règle de décision, les volumes, la partition et le seuil n'ont pas été ajustés
pour améliorer un rapprochement avec Ziak.

Pour les contrôles ordinaires, on présélectionne 120 artistes d'après le volume
disponible des deux côtés d'une coupure, sans utiliser les distances. La coupure
est choisie au plus tard en 2020, en maximisant le plus petit des deux volumes.
Cette présélection initiale sur les volumes historiques est figée dans
`controles_avant_catalogue.csv` ; elle n'est pas renouvelée après les corrections
du texte ou l'examen d'un résultat. Les volumes finaux sont recalculés.
Les albums sont ensuite vérifiés par le catalogue public Apple/iTunes. Les
chansons non appariées ne sont pas présentées comme des contrôles d'album vérifiés.

L'appariement demande artiste et titre normalisés, année compatible à un an près,
et au moins trois titres concordants pour un identifiant de catalogue. Il n'utilise
aucune recherche floue. Les éditions sont regroupées par les annotations
d'édition et les préfixes longs de titres d'albums d'un même artiste. Une attribution
à plusieurs familles d'albums reste exclue. Toute famille d'album ou titre commun
aux deux périodes est retiré des deux côtés. Les requêtes sont strictement
postérieures aux références. Ce catalogue est limité à 200 résultats par appel
et ne constitue pas une discographie exhaustive.

Les vérités disponibles sont les corpus d'**artistes crédités** : tous les auteurs
réels des paroles ne sont pas établis titre par titre. Une co-écriture inconnue
ou un changement de transcripteur peut donc influencer la mesure.

Les cas documentés sont réservés à l'évaluation descriptive, jamais à la
calibration :

- **Joke → Ateyaba en 2018** : références avant 2018, requêtes après 2018 ;
  l'année de transition est écartée. L'ancien notebook utilisait 2016 : son
  résultat ne constitue pas une validation de ce changement de nom.
- **Maître Gims → Gims en 2019** : avant 2019 contre après 2019, sans l'année
  de transition ni les familles d'albums communes.
- **Disiz la Peste → Disiz Peter Punk en 2010** : chansons antérieures à 2010
  contre le projet de 2010, pour éprouver un changement de genre documenté.
  Ce cas n'est pas assimilé à un simple renommage en 2012.

Les sources documentaires et leurs limites sont consignées dans
`CORROBORATION_PUBLIQUE.md` et `sources_documentaires.csv`.

## Séparation et volumes

Les artistes ordinaires retenus sont distribués par une permutation déterministe
en environ 25 % de fond, 37,5 % de calibration et le reste d'évaluation. Aucun
artiste interrogé pour l'évaluation n'est utilisé pour apprendre le vocabulaire,
les paramètres de standardisation ou les densités de paires.

La galerie de références est commune : les artistes d'évaluation y ont une
référence ancienne lorsqu'ils sont présents. Il s'agit d'une galerie d'enrôlement
connue, pas d'un apprentissage des paramètres sur leurs textes de requête.
Les négatifs du calcul des densités de paires proviennent seulement de la même
partition que la requête. La calibration du rejet utilise la recherche du meilleur
voisin dans la galerie entière, après retrait du bon artiste : elle prend donc
en compte la sélection du meilleur parmi de nombreux concurrents.

Volumes examinés : une chanson complète, puis au moins 1 500, 3 000, 6 000 et
12 000 tokens. Les chansons ne sont pas coupées pour atteindre un compte exact :
les volumes réellement obtenus sont exportés. Le contrôle « une chanson » utilise
une référence d'au moins 6 000 tokens. Pour 12 000 tokens, une requête est évaluée ;
les autres volumes permettent jusqu'à trois blocs disjoints. Les effectifs varient
avec le volume et sont indiqués : un corpus insuffisant n'est jamais rempli
par répétition ou chevauchement de chansons.

Les mêmes chansons peuvent servir à plusieurs volumes exploratoires. Ces volumes
ne sont pas des réplications indépendantes. L'unité pour le taux de fausses
attributions est **l'artiste**, pas le nombre de tirages, de fenêtres ou de paires.

## Trois méthodes et rapports de vraisemblance

- Caractères + Cosine Delta : 3 000 4-grammes appris sur le fond ; fréquences
  relatives et standardisation calculée sur les références du fond au volume étudié.
- LUAR et CISR : modèles gelés déjà téléchargés et figés. Chaque chanson est
  parcourue en fenêtres de 510 tokens plus marqueurs, avec recouvrement de 32 tokens.
  Aucune fin de chanson n'est perdue. Les fenêtres sont pondérées par leur nombre
  de tokens nouveaux ; les chansons sont ensuite pondérées par leur longueur
  lexicale dans un profil. Il s'agit d'une adaptation explicite aux textes longs.

Les classements utilisent la distance cosinus. Pour chaque méthode et volume,
les densités « même artiste / artistes différents » sont apprises sur les paires
de calibration avec le noyau gaussien et la règle de Silverman utilisés dans le
code de Longjohn et al. Les AUC, EER et Cllr sont mesurés sur les autres artistes.
Les LR ne sont **jamais multipliés entre blocs**, fenêtres ou chansons corrélés.
Les LR de candidats sélectionnés sont exploratoires ; le rejet principal suit
la calibration du meilleur voisin absent, pas le seul seuil LR = 1.

## Ziak et corroboration

Les chansons de Ziak utilisées vont jusqu'en 2025, à partir des archives locales,
avec le même filtre strict. Aucun titre annoncé pour 2027 n'est ajouté. Les
trois albums sont aussi interrogés séparément et entièrement, pour vérifier
si le voisinage dépend d'une seule période. Cette sensibilité sur albums complets
n'hérite pas automatiquement d'un seuil calibré sur des blocs de 3 000 tokens.

web7 entre dans la galerie ancienne avec ses seules chansons datées au plus tard
en 2019. Mikeysem est comparé séparément aux volumes disponibles : ses textes
datés sont principalement postérieurs à l'émergence de Ziak, et ne peuvent donc
pas être présentés comme la preuve d'une carrière antérieure. Les crédits
communautaires sont distingués des crédits de distribution et des déclarations
directes. Un crédit d'écriture, de composition ou de sample n'établit pas que
deux noms d'interprète désignent la même personne.

## Mesures, incertitude et reproduction

On exporte le rang du vrai artiste lorsqu'il est présent, le taux d'attributions
correctes acceptées et le taux de faux positifs lorsqu'il est absent. Les
intervalles binomiaux à 95 % sont calculés à l'échelle des artistes. Ils décrivent
l'incertitude d'échantillonnage sous les hypothèses du modèle binomial ; des
références communes, genres proches et collaborations inconnues limitent une
interprétation en garantie indépendante. Zéro erreur sur un petit effectif ne
démontre pas un taux réel nul ou inférieur à 5 %.

La littérature justifie la distinction entre attribution et vérification
([Tyo et al., 2023](https://aclanthology.org/2023.ijcnlp-main.43/)) et entre
rapport de vraisemblance et probabilité d'identité
([Longjohn et al., 2026](https://doi.org/10.1093/jrsssa/qnag115)).

Environnement : `requirements-comparaison.txt`, Python 3.11, fichiers locaux et
GPU MPS ou CPU. Commandes, dans l'environnement séparé :

```sh
python validation_alias_donnees.py
python validation_alias_donnees.py --enrichir
python validation_alias.py --preparer
python validation_alias.py --executer
python validation_alias.py --verifier
```

Les deux premières commandes accèdent au catalogue public, avec temporisation
et archivage. Les suivantes n'envoient aucun texte sur le réseau. Les matrices
et textes locaux sont dans le cache ignoré par Git ; les sorties partageables
ne contiennent pas les paroles. Les empreintes du code, des données, catalogues,
matrices et sorties empêchent la réutilisation silencieuse de résultats périmés.
