# Données et protocole de référence

Pour rechercher un ancien pseudonyme, les sorties récentes sont dans
`resultats/validation_alias/` : elles repartent des archives, retirent les notices
Genius et neutralisent les noms propres des artistes, puis vérifient périodes et
albums. Voir `../VALIDATION_ALIAS.md` et `../RESULTATS_VALIDATION_ALIAS.md`.
Le CSV et les matrices historiques décrits ci-dessous n'intègrent pas ces
corrections supplémentaires ; leurs statuts ne remplacent pas la revérification.

La référence de l'étude est **`sans_feats_normalise`** : les morceaux avec invités
identifiés et les titres au statut non vérifié sont exclus. `sans_feats` applique
exactement la même sélection sans normaliser les conventions d'écriture. C'est
une analyse de sensibilité. Aucun résultat des variantes historiques ne sert à
la rédaction actuelle.

## Sources à conserver

- `RapFr.csv` : source LRFAF locale, inchangée et non versionnée.
- `genius/` : archives locales Genius ; aucune collecte automatique au lancement.
- `transcriptions_mikeysem/` : transcriptions conservées telles qu'écrites.
- `mikeysem_lrfaf.csv` : ancien fichier lexicométrique, conservé pour traçabilité ;
  les tests actuels utilisent `charge_mikeysem()` et non ce fichier comme corpus.
- `resultats/15_3_credits_auteurs_ziak.csv` et `11_discographie_mikeysem.csv` : relevés
  historiques de crédits et de discographie, non reconstruits automatiquement.
  Les crédits Genius restent des métadonnées communautaires, non une mesure de
  l'étendue d'une contribution à l'écriture.

## Nettoyage

`corpus_sans_feats.csv` est produit par l'étape 20 depuis les pages balisées
archivées. Une page absente ou sans balises exploitables a le statut `inconnu`
et est exclue du corpus strict. Ce statut ne signifie pas qu'un invité est présent.
Les artistes solo n'ont aucun membre déduit de la fréquence d'une collaboration.
Le registre explicite `ziak_integrite.GROUPES` autorise certains membres des groupes
répertoriés ; les autres groupes n'ont aucune exception automatique. Ce registre
éditorial est conservateur et doit être révisé explicitement si nécessaire.

Les tags, samples et indications de voix non attribuées sont distingués des
interprètes invités. Leurs passages sont retirés ; une balise `[Intro : tag]`
ne suffit pas à exclure un morceau comme featuring. Le relevé complet des
inclusions et exclusions est `resultats/20_5_decisions_par_titre.csv`.

Les doublons sont identifiés sur les paroles nettoyées **complètes**. Un texte
identique attribué à plusieurs artistes est exclu des deux côtés. Plusieurs
versions au texte différent restent distinctes ; leurs ressemblances partielles
restent une limite et ne sont pas effacées par une clé de préfixe arbitraire.
Les exclusions sont enregistrées dans chaque dossier de résultats (`01_doublons_*`).

Les colonnes `origine_*` conservent les mesures initiales. `n_words`,
`n_unique_words`, `means_word_length`, `n_je` sont recalculés depuis les nouvelles
paroles ; `n_lines` conserve la définition approximative documentée dans le
notebook. Les autres variables dérivées non reproductibles sont manquantes.
Les comptes d'attribution sont toujours calculés depuis les nouvelles paroles.
La normalisation de la référence est appliquée au chargement, pour tous les artistes.

## Résultats actuels

Les fichiers actifs sont dans `resultats/sans_feats_normalise/` et
`resultats/sans_feats/`. Les figures suivent le même découpage dans `figures/`.

- `01_volumes_tirages.csv` : cibles et volumes réellement tirés. Les chansons sont
  conservées entières : 12 000 tokens est un **minimum visé**, pas un volume exact.
- `03_1` à `03_3` : validation d'attribution et calibration du verdict.
- `03_4` à `03_6` : erreurs de présence/absence sur des artistes tenus à part et
  partition déterministe des artistes entre calibration et évaluation.
- `04_*` : application à Ziak ; le consensus utilise les rangs complets et les
  quatre combinaisons de traits et de distance.
- `05_*`, `06_*` : robustesse et description.
- `10_*` : Mikeysem, avec mauvaises attributions retirées et transcriptions ajoutées.
- `13_*`, `14_*` : contrôles de recouvrement et de séparation temporelle.
- `15_*`, `16_*` : comparaison web7 et proximité collective des titres crédités.
- `16_4_sensibilite_facteurs.csv` : groupe testé, population Ziak et profil web7
  changent successivement, avec référentiel LRFAF et normalisation fixes.
  Le retrait de Zulu change aussi le nombre de titres ; les volumes sont exportés.
- `22_*` : familles de n-grammes, puissance et repères de rang sur les petits corpus.

Les distributions H1 comprennent les succès **et** les échecs. Le verdict utilise
la moyenne des répétitions par artiste, avec une moyenne et un écart-type issus
de la même distribution. Son évaluation est distincte du taux de bon classement.
Les quatre méthodes sont corrélées et les tirages ne sont pas de nouveaux artistes
indépendants. Les p-valeurs web7 sont exploratoires et ne prouvent pas une identité
ou une co-écriture. Une absence de signal significatif ne prouve pas une absence
de contribution.

## Reconstruction et provenance

Exécuter `ziak_stylometrie.ipynb` de haut en bas ou `python3 executer_etude.py` pour
les calculs scientifiques. `generer_article.py` rend ensuite les deux documents
à partir des résultats courants et vérifie leur provenance avant génération.
Le notebook réunit toujours les définitions scientifiques ; `ziak_integrite.py`
centralise le registre et les empreintes.

Chaque étape et chaque cache ont un fichier `.provenance.json` contenant les
empreintes SHA-256 des entrées, du code et la variante. Un fichier présent ne
suffit pas à réutiliser un résultat. `RECALCULER = True` force également la
reconstruction des caches de la séance, y compris les matrices auxiliaires.
Les matrices sont exclues de Git et peuvent être reconstruites.

Les versions précédentes du notebook, des résultats, des figures et des articles
sont conservées dans `sauvegardes/avant_corrections_2026-11-18/`. Les anciens
répertoires `mixte`, `mixte_normalise`, `sans_invites` et les sorties à la racine
ne constituent pas la référence actuelle ; leurs analyses sont archivées.
Le Word peut diverger du PDF après une retouche manuelle : la génération suivante
réécrit les deux depuis le texte commun.

Dans `20_1_nettoyage_resume.csv`, le champ historique `titres_recollectes`
compte les pages archivées exploitables pour la vérification (avec balises),
et non toutes les lignes de l'archive JSONL. Les pages absentes ou sans balises sont regroupées sous le statut inconnu
dans le corpus strict.
Les autres voix explicitement signalées sur un couplet sont traitées comme des
interprètes inconnus et excluent le morceau entier ; elles ne sont pas assimilées
aux tags ou aux extraits parlés retirés séparément.
