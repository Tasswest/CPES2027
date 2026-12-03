# Comparaison : caractères + Cosine Delta, LUAR et CISR

Cette extension compare notre référence à deux représentations préentraînées,
sans modifier les résultats historiques du notebook. Elle adapte la vérification
par paires de Longjohn, Nelson et Smyth (2026), plutôt que de comparer directement
des taux issus de tâches différentes.

Source : [Score-based likelihood ratios for authorship verification with authorship embeddings](https://doi.org/10.1093/jrsssa/qnag115),
publié le 4 novembre 2026 ; [code des auteurs](https://github.com/rlongjohn/av_embedding_slrs).

## Trois systèmes, une seule expérience

- **Caractères + Cosine Delta** : 3 000 4-grammes, fréquences relatives dans
  ce vocabulaire, standardisation par trait, puis distance cosinus.
- **LUAR** : `rrivera1849/LUAR-CRUD`, représentation de 512 dimensions,
  épisode d'un document comme dans le traitement court du code publié.
- **CISR** : `AnnaWegmann/Style-Embedding`, représentation de 768 dimensions,
  moyenne des états de tokens hors padding, conformément à la configuration publiée.

Les modèles sont gelés, en mode évaluation, sans adaptation au français.
Les commits exacts et les empreintes de tous les fichiers sont enregistrés.
Les poids restent locaux ; aucun texte du corpus n'est envoyé à un service.
Sur le GPU MPS du Mac, une adaptation de compatibilité remplace la conversion
`.type(...)` de la moyenne masquée LUAR par `.to(dtype=...)`. Les opérations
de moyenne restent les mêmes ; leur équivalence CPU est vérifiée avant
l'inférence. Les fichiers et poids téléchargés ne sont pas modifiés.

## Corpus et séparation

La source est `corpus_sans_feats.csv`, nettoyée avec les fonctions actuelles du
notebook et la normalisation de la référence `sans_feats_normalise`.
On applique le seuil de 100 tokens, la déduplication du texte complet et
l'exclusion des attributions identiques entre artistes avant le tirage.

Les contrôles possèdent au moins 12 000 tokens au total et six chansons
éligibles distinctes. Ziak, Mikeysem, web7 et les groupes explicitement
répertoriés dans `ziak_integrite.GROUPES` sont exclus de ces contrôles.
Les étiquettes disponibles désignent **l'artiste crédité**, pas une identité
d'auteur des paroles établie indépendamment. L'évaluation mesure donc la
discrimination entre corpus d'artistes, sous cette limite.

Chaque artiste apporte six extraits de **128 mots séparés par espaces**, issus
de six chansons différentes. Un décalage déterministe choisit l'extrait dans
chaque chanson ; les extraits exactement identiques sont éliminés. Les extraits
dépassant 512 tokens pour l'un des deux modèles sont exclus pour tous les
systèmes : aucune troncature inégale n'est permise. Le comptage de ces 128 mots
diffère du tokenizer lexical du notebook ; les deux longueurs sont documentées.

Une permutation déterministe des artistes, graine `20261118`, sépare trois
ensembles disjoints : 30 % de fond, environ 35 % de calibration, le reste pour
l'évaluation. Le vocabulaire, les moyennes et écarts-types de Cosine Delta
sont appris **uniquement sur le fond**. Les densités sont estimées uniquement
sur les artistes de calibration. Aucun résultat Ziak n'intervient dans ces choix.

Pour chaque artiste de calibration ou d'évaluation : 15 paires entre ses six
chansons et 15 paires avec d'autres artistes du même ensemble. Les paires
négatives sont uniques, tirées sans utiliser les scores. Les trois méthodes
utilisent exactement les mêmes extraits et paires, exportés avec leurs sources.

## Rapports de vraisemblance

Pour chaque méthode, on estime deux densités des distances cosinus :
`f(distance | même artiste)` et `f(distance | artistes différents)`.
Le rapport est leur quotient. Le calcul s'effectue dans le domaine logarithmique
pour éviter les débordements numériques.

On reprend le noyau gaussien et la bande passante robuste de Silverman du code
publié : `0.9 * min(std, IQR/1.34) * n**(-1/5)`. Les classes sont équilibrées.
La même calibration est aussi appliquée à Cosine Delta, pour permettre une
comparaison des rapports sur une tâche commune. Il s'agit d'une adaptation à
notre référence, pas du descripteur manuel exact testé dans l'article.

Un LR supérieur à 1 favorise l'hypothèse « même artiste » dans cette population
et ce protocole. **Ce n'est ni une probabilité d'identité, ni une preuve de
co-écriture ou d'absence de co-écriture.** Les densités sont des estimations ;
un LR très élevé dans une queue peu documentée ne reçoit pas de garantie
automatique de fiabilité.

## Mesures et interprétation

La sortie `comparaison.csv` donne les AUC et EER des distances brutes et des LR,
les vrais/faux positifs au seuil LR = 1 et le coût `Cllr`.
Une AUC plus élevée est préférable ; une EER ou un Cllr plus faible est
préférable. Le système neutre LR = 1 a un Cllr de 1 ; une valeur supérieure
signale des rapports moins utiles que ce système neutre sur cette évaluation.
La fraction des scores hors étendue de calibration est également exportée.

Les paires réutilisent des artistes et des extraits : elles ne constituent pas
autant d'observations indépendantes. Les mesures sont descriptives ; aucun test
de significativité naïf entre paires n'est annoncé. Les performances du
classement historique à environ 12 000 mots ne sont pas directement comparables
à cette vérification sur extraits courts. Les modèles issus de Reddit et d'un
contexte essentiellement anglophone doivent faire leurs preuves sur ces paroles
françaises avant toute application exploratoire au cas Ziak.

## Résultats du 18 novembre 2026

L'expérience retient **266 artistes et 1 596 extraits** : 79 artistes de fond,
93 de calibration et 94 d'évaluation. L'évaluation compte **2 820 paires**,
dont 1 410 de chaque classe. Tous les extraits ont 128 mots ; aucune troncature
n'est appliquée. Le détail reproductible figure dans `documents.csv`,
`paires.csv`, `comparaison.csv` et les trois fichiers `scores_*.csv`.

| Méthode | AUC distance brute | EER distance brute | AUC après LR | Cllr |
|---|---:|---:|---:|---:|
| Caractères + Cosine Delta | 0,614 | 42,4 % | 0,614 | 0,968 |
| LUAR | 0,606 | 42,8 % | 0,601 | 1,006 |
| CISR | 0,528 | 47,8 % | 0,520 | 1,001 |

Au seuil LR = 1, les taux de faux positifs sont de 38,8 %, 53,3 % et 67,2 %,
respectivement. Les taux de vrais positifs correspondants sont de 54,0 %,
68,7 % et 71,4 %. Ces derniers ne peuvent donc pas être présentés seuls comme
des taux de réussite.

**Ce premier benchmark ne justifie pas de remplacer la référence par LUAR ou
CISR.** Les valeurs de Cosine Delta et LUAR sont proches ; l'ordre observé
n'est pas une différence statistiquement démontrée. CISR est proche du hasard
sur cette épreuve. Les trois systèmes discriminent faiblement ; les Cllr
neuronaux, légèrement supérieurs à 1, ne montrent pas de gain sur un LR neutre.

Cette observation concerne des extraits français normalisés de 128 mots,
avec un seul tirage déterministe. Elle n'établit pas les performances sur des
chansons complètes ni sur les profils d'environ 12 000 mots de l'étude principale.
Les effets du volume, de la normalisation, de la période et des thèmes ne sont
pas isolés ici. Ce transfert de domaine ne permet donc pas de confirmer ou
réfuter une supériorité générale des modèles publiés, ni de réviser l'attribution
des textes de Ziak sur cette seule base.

## Reproduction

L'expérience utilise Python 3.11 avec Torch 2.11.0, Transformers 5.8.0,
NumPy 2.4.4, SciPy 1.17.1, pandas 3.0.3 et einops 0.8.2. Un environnement
séparé évite de modifier celui du notebook historique.

```sh
python3.11 -m venv .venv-comparaison
.venv-comparaison/bin/python -m pip install -r requirements-comparaison.txt
.venv-comparaison/bin/python comparaison_verification.py --telecharger
.venv-comparaison/bin/python comparaison_verification.py --executer
.venv-comparaison/bin/python comparaison_verification.py --verifier
```

Les téléchargements sont explicites. L'inférence utilise les fichiers locaux.
`--device cpu` permet une exécution sans GPU ; les versions, l'appareil et
les empreintes figurent dans le manifeste. La reproduction à la dernière
décimale entre appareils n'est pas garantie.

Sorties : `donnees/resultats/comparaison_verification/`. Le manifeste final
`provenance.json` n'est créé qu'après réussite des vérifications ; son absence
signale un calcul incomplet. Les paroles et les poids sont dans le cache ignoré
par Git, tandis que les documents exportés ne contiennent que les métadonnées
et empreintes des extraits.
Les empreintes des matrices de représentations sont contrôlées avant toute
réutilisation du cache et par `--verifier`, comme celles des entrées et sorties.
