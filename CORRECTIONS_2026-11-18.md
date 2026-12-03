# Corrections du projet Ziak du 18 novembre 2026

Les neuf points de l'audit ont été traités dans le code, les données dérivées,
les résultats actifs et la rédaction. Les sources LRFAF, archives Genius et
transcriptions ont été conservées. La sauvegarde de l'état précédent se trouve
sous `sauvegardes/avant_corrections_2026-11-18/`, hors Git.

## A Traitement des données

1. **Invités récurrents.** Suppression de l'inférence de membres par fréquence.
   Les groupes bénéficient seulement du registre explicite `GROUPES` dans
   `ziak_integrite.py`. « À force de vivre mal » de Nekfeu est bien exclu.
2. **Titres inconnus.** Exclusion des pages absentes ou sans balises exploitables
   de la variante stricte. Le journal `20_5_decisions_par_titre.csv` conserve
   chaque statut et décision. 5 198 titres sont exclus pour ce motif.
3. **Balises.** Séparation des noms d'interprètes, tags et indications de voix.
   Un tag n'entraîne pas une exclusion de morceau. Les passages de samples ou
   de voix parlées non attribuées sont retirés. Un couplet explicitement
   attribué à une autre voix inconnue entraîne l'exclusion du morceau entier.
   Les deux titres de Ziak 2025 auparavant exclus pour tag/voix japonaise sont
   conservés après retrait de ces passages.
4. **Doublons et colonnes dérivées.** Empreinte du texte nettoyé complet ; versions
   au texte différent conservées ; textes identiques attribués à plusieurs
   artistes exclus des deux côtés. Mesures reproductibles recalculées ; autres
   mesures lexicométriques laissées manquantes, valeurs initiales `origine_*`.

## B Méthode et exécution

5. **Mikeysem.** Les tests lisent le chargeur corrigé et ses transcriptions.
   Les anciennes analyses sont déplacées dans la sauvegarde et ne sont plus
   relues par l'article. La référence actuelle comporte dix titres, 6 415 tokens.
6. **Caches et résultats.** Chaque cache et chaque étape scientifique porte une
   provenance du code et des entrées, ainsi que les empreintes de ses sorties.
   Une sortie modifiée ou manquante invalide l'étape. `RECALCULER = True`
   reconstruit aussi les matrices de la séance et les matrices auxiliaires.
   Les figures sont toujours régénérées pour éviter les anciennes légendes.
7. **Volumes.** Le choix de chansons entières est conservé et annoncé comme un
   contrôle approximatif. Les volumes réels sont exportés. Les jumeaux des
   validations qui ne peuvent plus atteindre le seuil après séparation de la
   requête sont ignorés. Pour la cible de 12 000 tokens, les tirages enregistrés
   vont de 12 000 à 18 647 tokens ; aucun ne reste sous le seuil.
8. **Présence ou absence.** H1 inclut réussites et échecs ; moyenne et écart-type
   décrivent la même distribution de moyennes par artiste. La calibration et
   l'évaluation sont séparées par artiste. Les erreurs du verdict sont publiées
   séparément du rappel de classement. Le consensus utilise les rangs complets
   et compte les quatre combinaisons, sans moyenne conditionnée au top 25.
9. **web7 et Zulu.** Retrait de l'explication non démontrée par Zulu seul. Le
   fichier `16_4_sensibilite_facteurs.csv` modifie successivement le groupe
   testé, la population de Ziak et le profil web7, avec le même référentiel
   LRFAF et la même normalisation. Le nombre de titres et de mots est conservé.
   Le retrait de Zulu modifie aussi la taille du groupe : ce n'est pas une
   preuve causale portant sur un morceau.

## C Rédaction et restitution

Le notebook, le README et l'article utilisent une seule référence :
`sans_feats_normalise`. `sans_feats` est la sensibilité sans normalisation.
Les deux écartent les morceaux avec invités identifiés et les statuts inconnus.
Les verdicts catégoriques sur l'identité et l'écriture ont été remplacés par
une interprétation limitée aux textes et contrôles disponibles. Les crédits
Genius sont présentés comme des métadonnées de source.

Le Word et le PDF partagent le même texte et les mêmes tableaux actuels.
Les graphiques de publication sont préparés à taille d'impression. Les deux
rendus de trois pages sont vérifiés visuellement ; les retouches manuelles ultérieures du Word
peuvent le faire diverger du PDF. Le rendu Word utilise le LibreOffice fourni
avec le runtime documentaire, sans validation dans Microsoft Word lui-même.

## Résultats de référence après reconstruction

- Fichier strict avant les filtres de longueur et de doublons : 21 912 titres.
- Cache de référence : 20 392 chansons, 378 artistes,
  278 candidats hors Ziak au seuil de 12 000 tokens.
- Rappel au premier rang, caractères et Cosine Delta : 94.9 %.
- Évaluation du verdict sur 33 artistes tenus à part : H1 correctement reconnu
  dans 87.9 % des cas et H0 dans 90.9 %.
- Les quatre combinaisons favorisent H0 sur la référence ; cela ne prouve pas
  que Ziak n'est aucun des artistes du corpus.
- Mikeysem, classement principal de l'étape 10 : rang médian 65.0
  sur 334 candidats. Le tableau de perspective utilise d'autres
  tirages et peut donner une médiane différente.
- web7, titres de 2025 crédités dans la référence stricte : sept titres comparés
  à une population de dix-huit. p = 0.0692 à 0.1212 selon le retrait des ad-libs.
  Aucun de ces deux tests n'atteint le seuil exploratoire de 5 %.

## Vérifications

- Neuf tests de régression passent (`tests/test_integrite.py`).
- `verifier_resultats.py` vérifie sur les fichiers réels les exclusions strictes,
  les comptes de mots, les valeurs lexicométriques invalidées, les dimensions
  des matrices, la provenance et les empreintes des sorties, les partitions
  disjointes, le calcul du verdict, les rangs complets et les volumes minimums.
- Les deux variantes scientifiques ont été exécutées ; les deux formats de
  l'article ont été générés avec le runtime documentaire et leurs rendus inspectés.
- Les valeurs de p sont des diagnostics exploratoires, sans preuve d'identité
  ni d'absence de contribution. L'annotation des pages et le registre explicite
  des groupes restent des limites du protocole, documentées dans l'article.
