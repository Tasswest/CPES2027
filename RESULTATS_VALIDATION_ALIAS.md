# Validation d'un ancien pseudonyme de Ziak — résultats du 18 novembre 2026

La règle principale n'accepte aucun rapprochement permettant de proposer un ancien pseudonyme de Ziak. Le meilleur candidat change entre les trois ensembles de chansons. **Cette absence de rapprochement est peu informative : la règle n'accepte correctement que 0,0 % des contrôles positifs disposant de trois blocs. On ne peut donc pas en déduire que le bon artiste est absent de la base.** **Ce résultat n'établit ni une identité civile ni l'absence de co-écriture.**

## Ce qui a réellement été testé

110 contrôles ordinaires, répartis entre 27 artistes de fond,
41 de calibration et 42 d'évaluation.
Les requêtes sont postérieures aux références et ne partagent avec elles ni chanson,
ni titre normalisé, ni famille d'album. Deux changements de nom documentés et le
changement de genre de Disiz/Peter Punk sont réservés à l'évaluation descriptive.

Le nouveau nettoyage reconstruit les textes depuis les archives : 6973 titres
ont un texte modifié non vide, et 168 titres supplémentaires sont exclus faute
de sections utiles vérifiables ou en présence d'un invité. L'audit détaillé est dans
`nettoyage_notices_genius.csv`. Les anciennes performances ne décrivent donc pas
exactement ce corpus. Les trois modèles voient les mêmes chansons ; les réseaux
parcourent l'intégralité des textes, sans troncature de la fin.

## Décision principale et erreurs mesurées

La décision fixée avant l'examen des résultats utilise caractères + Cosine Delta, trois requêtes de
chansons disjointes d'au moins 3 000 tokens et une référence d'au moins 3 000 tokens.
Le même candidat doit être premier trois fois ; son plus faible score doit franchir
le seuil calibré sur les cas où le bon artiste a été retiré. LUAR et CISR ci-dessous
sont des sensibilités, pas des occasions supplémentaires de choisir un gagnant.

| Méthode | Artistes testés | Bon premier candidat | Attribution correcte acceptée | Faux positifs absent | FPR observé | Borne haute IC95 |
| --- | --- | --- | --- | --- | --- | --- |
| CISR | 40 | 2,5 % | 0,0 % | 0/25 | 0,0 % | 13,7 % |
| LUAR | 40 | 2,5 % | 0,0 % | 0/25 | 0,0 % | 13,7 % |
| Caractères + Cosine Delta | 40 | 17,5 % | 0,0 % | 0/25 | 0,0 % | 13,7 % |

Les effectifs des taux de stabilité concernent seulement les artistes disposant
de trois blocs complets ; ceux du classement peuvent être supérieurs. Un taux
faible de faux positifs doit être lu avec son intervalle et la puissance : un
système qui s'abstient toujours a aussi zéro faux positif. Les erreurs d'attribution
acceptées lorsque le vrai artiste est présent sont exportées séparément.

Pour Ziak : statut **candidats_non_concordants**, valeur de dépassement **1.0000**,
sur **28 artistes négatifs de calibration**.
Cette valeur n'est pas une probabilité qu'un candidat soit ou ne soit pas Ziak.
Lorsqu'aucun candidat n'est commun aux trois blocs, la valeur 1 est la convention
d'abstention de la règle ; elle n'est pas une preuve statistique d'absence.

| methode | block | candidat | distance | tokens_requete |
| --- | --- | --- | --- | --- |
| Caractères + Cosine Delta | 0 | 100 Blaze | 0.818784 | 3400 |
| Caractères + Cosine Delta | 1 | Vegedream | 0.865849 | 3716 |
| Caractères + Cosine Delta | 2 | TLF | 0.87066 | 3218 |
| LUAR | 0 | GLK | 0.005367 | 3400 |
| LUAR | 1 | Yaro | 0.004652 | 3716 |
| LUAR | 2 | Denzo | 0.005597 | 3218 |
| CISR | 0 | Grems | 0.00031 | 3400 |
| CISR | 1 | Elh Kmer | 0.000332 | 3716 |
| CISR | 2 | Lorenzo | 0.000262 | 3218 |

## Effet du volume sur le classement

| Méthode | Cible tokens | Artistes testés | Top 1 | Rang médian |
| --- | --- | --- | --- | --- |
| CISR | 1 chanson | 33 | 0,0 % | 102 |
| CISR | 1500 | 42 | 0,0 % | 107.5 |
| CISR | 3000 | 40 | 2,5 % | 84 |
| CISR | 6000 | 30 | 0,0 % | 53 |
| CISR | 12000 | 13 | 7,7 % | 22 |
| LUAR | 1 chanson | 33 | 3,0 % | 44 |
| LUAR | 1500 | 42 | 4,8 % | 62 |
| LUAR | 3000 | 40 | 2,5 % | 45 |
| LUAR | 6000 | 30 | 13,3 % | 14.5 |
| LUAR | 12000 | 13 | 30,8 % | 4 |
| Caractères + Cosine Delta | 1 chanson | 33 | 3,0 % | 50 |
| Caractères + Cosine Delta | 1500 | 42 | 2,4 % | 25.5 |
| Caractères + Cosine Delta | 3000 | 40 | 17,5 % | 9.5 |
| Caractères + Cosine Delta | 6000 | 30 | 46,7 % | 3 |
| Caractères + Cosine Delta | 12000 | 13 | 61,5 % | 1 |

Les volumes sont des cibles minimales atteintes par chansons entières : les mots
réellement utilisés figurent dans les documents et classements. À 12 000 tokens,
on évalue le classement d'une requête ; on n'annonce pas une stabilité sur trois
blocs qui n'existent pas. Les LR de vérification par paires, AUC, EER et Cllr sont
dans `synthese_verification_paires.csv` ; ils ne sont pas des probabilités d'identité.
Une bonne séparation de paires tirées au hasard n'assure pas que le vrai artiste
batte chacun des centaines de concurrents de la galerie. Ce sont deux tâches distinctes.

| methode | volume | n_artistes_test | AUC_distance | EER_distance | Cllr |
| --- | --- | --- | --- | --- | --- |
| Caractères + Cosine Delta | 3000 | 40 | 0.91 | 0.188 | 0.577 |
| Caractères + Cosine Delta | 12000 | 13 | 0.953 | 0.077 | 0.433 |
| LUAR | 3000 | 40 | 0.754 | 0.307 | 0.921 |
| LUAR | 12000 | 13 | 0.893 | 0.231 | 0.827 |
| CISR | 3000 | 40 | 0.661 | 0.406 | 0.986 |
| CISR | 12000 | 13 | 0.645 | 0.385 | 1.438 |

## Les changements documentés sont-ils retrouvés ?

| artist | methode | volume | n_blocs | rang_vrai_premier_bloc | rang_vrai_median | statut |
| --- | --- | --- | --- | --- | --- | --- |
| Ateyaba | Caractères + Cosine Delta | 0 | 3 | 39 | 3 | candidats_non_concordants |
| Disiz | Caractères + Cosine Delta | 0 | 3 | 209 | 155 | candidats_non_concordants |
| Gims | Caractères + Cosine Delta | 0 | 3 | 88 | 32 | candidats_non_concordants |
| Ateyaba | Caractères + Cosine Delta | 1500 | 3 | 16 | 20 | candidats_non_concordants |
| Disiz | Caractères + Cosine Delta | 1500 | 1 | 82 | 82 | moins_de_trois_blocs |
| Gims | Caractères + Cosine Delta | 1500 | 3 | 219 | 190 | candidats_non_concordants |
| Ateyaba | Caractères + Cosine Delta | 3000 | 1 | 5 | 5 | moins_de_trois_blocs |
| Disiz | Caractères + Cosine Delta | 3000 | 1 | 89 | 89 | moins_de_trois_blocs |
| Gims | Caractères + Cosine Delta | 3000 | 1 | 56 | 56 | moins_de_trois_blocs |
| Ateyaba | LUAR | 0 | 3 | 77 | 77 | candidats_non_concordants |
| Disiz | LUAR | 0 | 3 | 131 | 131 | candidats_non_concordants |
| Gims | LUAR | 0 | 3 | 11 | 11 | candidats_non_concordants |
| Ateyaba | LUAR | 1500 | 3 | 229 | 229 | candidats_non_concordants |
| Disiz | LUAR | 1500 | 1 | 282 | 282 | moins_de_trois_blocs |
| Gims | LUAR | 1500 | 3 | 76 | 57 | candidats_non_concordants |
| Ateyaba | LUAR | 3000 | 1 | 113 | 113 | moins_de_trois_blocs |
| Disiz | LUAR | 3000 | 1 | 234 | 234 | moins_de_trois_blocs |
| Gims | LUAR | 3000 | 1 | 18 | 18 | moins_de_trois_blocs |
| Ateyaba | CISR | 0 | 3 | 202 | 36 | candidats_non_concordants |
| Disiz | CISR | 0 | 3 | 146 | 138 | candidats_non_concordants |
| Gims | CISR | 0 | 3 | 81 | 151 | candidats_non_concordants |
| Ateyaba | CISR | 1500 | 3 | 248 | 79 | candidats_non_concordants |
| Disiz | CISR | 1500 | 1 | 209 | 209 | moins_de_trois_blocs |
| Gims | CISR | 1500 | 3 | 22 | 133 | candidats_non_concordants |
| Ateyaba | CISR | 3000 | 1 | 31 | 31 | moins_de_trois_blocs |
| Disiz | CISR | 3000 | 1 | 114 | 114 | moins_de_trois_blocs |
| Gims | CISR | 3000 | 1 | 182 | 182 | moins_de_trois_blocs |

Les corpus courts ne sont pas artificiellement grossis. « Moins de trois blocs »
permet un classement descriptif, pas la décision de stabilité. Ces quelques cas
réels ne suffisent pas à quantifier une capacité universelle à détecter un alias.
À 12 000 tokens, les cas ordinaires testables ne représentent pas des changements
de nom documentés : aucun des trois cas réels n'a assez de texte des deux côtés
pour ce volume. Leur taux de succès ne doit pas être présenté comme la puissance
sur de véritables changements de pseudonyme.

## Stabilité entre les albums de Ziak

Chaque album complet est comparé à la même galerie ancienne au volume de
référence de 3 000 tokens. Ces requêtes plus longues restent descriptives et
n'héritent pas du seuil calibré pour trois blocs de taille contrôlée.

| methode | artist | candidat | distance | tokens_requete |
| --- | --- | --- | --- | --- |
| Caractères + Cosine Delta | Ziak_album:akimbo | S.Pri Noir | 0.830878 | 8639 |
| Caractères + Cosine Delta | Ziak_album:chrome | Nakk Mendosa | 0.860567 | 9127 |
| Caractères + Cosine Delta | Ziak_album:essonnehistoryx | Guy2Bezbar | 0.862683 | 9546 |
| LUAR | Ziak_album:akimbo | BFG | 0.004328 | 8639 |
| LUAR | Ziak_album:chrome | BFG | 0.003623 | 9127 |
| LUAR | Ziak_album:essonnehistoryx | Jack Uzi | 0.003371 | 9546 |
| CISR | Ziak_album:akimbo | Niska | 0.000306 | 8639 |
| CISR | Ziak_album:chrome | Kodes | 0.000241 | 9127 |
| CISR | Ziak_album:essonnehistoryx | Senamo | 0.000232 | 9546 |

## web7 et Mikeysem

| methode | candidat | usage | rang_min | rang_median | rang_max |
| --- | --- | --- | --- | --- | --- |
| CISR | Mikeysem | Mikeysem_hors_anteriorite | 162 | 265 | 266 |
| CISR | web7 | Ziak | 182 | 216 | 237 |
| LUAR | Mikeysem | Mikeysem_hors_anteriorite | 26 | 37 | 184 |
| LUAR | web7 | Ziak | 22 | 24 | 187 |
| Caractères + Cosine Delta | Mikeysem | Mikeysem_hors_anteriorite | 1 | 66 | 190 |
| Caractères + Cosine Delta | web7 | Ziak | 65 | 97 | 165 |

Les références web7 du test principal sont antérieures à 2020. Mikeysem est une
comparaison séparée sans condition d'antériorité : les textes disponibles sont
principalement postérieurs à l'émergence de Ziak. Son rang exploratoire ne peut
donc pas servir à établir une ancienne carrière. Un rang est une proximité
relative, pas une attribution de paroles ou une preuve d'identité.

## Corroboration documentaire et portée

Les changements Joke/Ateyaba, Maître Gims/Gims et Disiz/Peter Punk sont documentés
par des biographies et entretiens publics. Pour Ziak, les crédits de distribution
et les mentions communautaires de Genius ne concordent pas toujours ; le rôle
exact de web7 dans les ajouts de 2025 n'a pas été confirmé ici par une source
primaire complète et univoque. Les déclarations publiques examinées ne confirment
pas que web7 ou Mikeysem soit l'interprète Ziak.

La [corroboration et les liens](CORROBORATION_PUBLIQUE.md) précisent ce qui est
documenté, incertain ou non établi. Le [protocole](VALIDATION_ALIAS.md) précise
les hypothèses, limites, versions et commandes. La conclusion doit rester
conditionnelle au corpus, à ses étiquettes d'artistes et à la puissance observée.

Les sorties scientifiques sont dans `donnees/resultats/validation_alias/` ;
leur code, entrées, matrices et fichiers ont une provenance vérifiable.
