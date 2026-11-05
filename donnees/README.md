# donnees/ — ce que contient chaque élément

Tout ce que lit ou écrit `ziak_stylometrie.ipynb` est rangé ici. Les numéros de section
(§) renvoient au notebook. Les numéros en tête des fichiers de résultats sont ceux des
étapes qui les produisent.

Légende : **régénérable** = le notebook le reconstruit ; **à conserver** = rien ne le
reconstruit à l'identique ; *non versionné* = exclu de git par `.gitignore` (trop volumineux
ou régénérable).

## Les corpus

| Fichier | Utilité | Produit par | Statut |
|---|---|---|---|
| `RapFr.csv` | Corpus LRFAF publié : 37 307 chansons de rap français, 596 artistes. Paroles, année, URL Genius et variables lexicométriques. Base de toute l'étude. | téléchargé depuis Hugging Face (§ 3.1) ; `corpus.csv` est accepté sous l'autre nom | régénérable, *non versionné* |
| `corpus_sans_invites.csv` | Variante « option 2 » : les strophes chantées par des invités sont retirées, le reste du titre est gardé. | étape 20 (§ 5.2) | régénérable, *non versionné* |
| `corpus_sans_feats.csv` | Variante « option 1 » : tout titre comportant un invité est écarté. | étape 20 (§ 5.2) | régénérable, *non versionné* |
| `mikeysem_lrfaf.csv` | Les 7 titres de Mikeysem, absent de LRFAF, mis au même format que le corpus pour pouvoir le tester. | étape 08 (§ 3.4) | **à conserver** : calculé avec des lexiques qui ne sont plus disponibles ; l'étape 08 ne l'écrase jamais |

## `genius/` — collectes Genius brutes (*non versionné*)

Aucune collecte existante n'est refaite : les pages Genius peuvent disparaître, ces fichiers
sont donc **à conserver**.

| Fichier | Utilité | Produit par |
|---|---|---|
| `mikeysem_raw.json` | Titres de Mikeysem, paroles avec balises de section. Source de `mikeysem_lrfaf.csv`. | § 3.3 |
| `web7_raw.json` | Titres de web7 (ex-7 Jaws), suspecté d'écrire les textes de Ziak. Lu par les étapes 15, 16 et 22. | § 3.3 |
| `ziak_raw.json` | Titres de Ziak avec balises : permet de retirer les couplets d'invités (étapes 16 et 18). | § 3.3 |
| `corpus_balises.jsonl` | Les pages Genius du corpus re-téléchargées avec leurs balises de section (~6 h de collecte). Indispensable pour reconstruire les deux corpus sans featurings. | étape 19 (§ 5.1) |
| `corpus_balises_echecs.jsonl` | Pages disparues de Genius (404) pendant cette collecte. Elle s'en sert pour ne pas les redemander. | étape 19 (§ 5.1) |

## `cache/` — comptes par chanson (régénérable, *non versionné*)

Un sous-dossier par corpus : `brut/` (corpus publié), `sans_invites/`, `sans_feats/`. Ces
fichiers évitent de recompter les traits à chaque analyse : un document d'artiste de
n'importe quelle taille se recompose par simple addition. Pour les reconstruire, il suffit
de les supprimer.

| Fichier | Utilité |
|---|---|
| `meta.parquet` | Une ligne par chanson retenue : artiste, titre, année, nombre de mots. Donne l'ordre des lignes de toutes les matrices. |
| `counts_mfw.npz` | Comptes des 500 mots les plus fréquents (Delta de Burrows, Cosine Delta). |
| `counts_char.npz` | Comptes des 3 000 4-grammes de caractères les plus fréquents. |
| `counts_word_ext.npz` | Vocabulaire élargi (6 000 mots), pour les marqueurs lexicaux de l'étape 06. |
| `vocab.npz` | Les trois vocabulaires correspondants. |
| `counts_char_sans_parentheses.npz`, `n_tokens_sans_parentheses.npy` | Mêmes comptes, ad-libs entre parenthèses retirés (étape 15). |
| `counts_w2.npz`, `counts_w3.npz`, `vocab_w2.npy`, `vocab_w3.npy` | Comptes des 1 000 bigrammes et trigrammes de mots les plus fréquents (étape 22, corpus publié seulement). |

## `resultats/` — tables produites par les étapes

Les fichiers à la racine concernent le corpus publié. `sans_invites/` et `sans_feats/`
contiennent les mêmes tables (étapes 02 à 16), recalculées sur chaque variante (§ 5.3).
L'article relit ses chiffres dans ces fichiers.

**Description du corpus (§ 3.2)**
- `annual_summary_quantitative_variables.csv` : moyenne, médiane et écart-type par année
  des variables quantitatives de LRFAF.

**Étape 02 — le biais de taille**
- `02_1_classement_naif_vs_controle.csv` : rang de chaque artiste, en comparaison naïve
  puis à taille contrôlée.
- `02_2_rangs_par_variante.csv` : rangs bruts de chaque tirage (*non versionné*).
- `02_3_puissance_par_variante.csv` : taux de bonnes attributions de chaque approche.
- `02_4_synthese_diagnostic.csv` : chiffres clés du diagnostic.

**Étape 03 — validation du protocole**
- `03_1_validation_brute.csv` : chaque essai de validation, où un artiste connu doit
  retrouver son « jumeau ».
- `03_2_puissance_methode.csv` : puissance de chaque combinaison de traits et de distance.
- `03_3_seuils_decision.csv` : séparations attendues quand l'auteur est présent (H1) ou
  absent (H0). Ce sont les seuils du verdict.

**Étape 04 — le cas Ziak**
- `04_1_classements_bruts_ziak.csv` : classements complets de chaque tirage (*non versionné*).
- `04_2_separation_ziak.csv` : premier candidat et sa séparation, par tirage.
- `04_3_controle_positif_ziak.csv` : une moitié de Ziak retrouve-t-elle l'autre ?
- `04_4_stabilite_top5.csv` : fréquence de chaque artiste dans le top 5.
- `04_5_consensus_candidats.csv` : candidats classés tous critères confondus.
- `04_6_verdict_hypotheses.csv` : le verdict H0/H1 pour chaque méthode.

**Étape 05 — robustesse**
- `05_1_puissance_par_generation.csv` : puissance selon la génération des artistes.
- `05_2_sensibilite_seuil.csv` : stabilité du verdict selon la taille des candidats.
- `05_3_test_imposteurs.csv` : score des principaux candidats au test des imposteurs.
- `05_4_imposteurs_reference.csv` : scores obtenus par de vrais jumeaux, pour étalonner.

**Étape 06 — portrait de Ziak**
- `06_1_excentricite.csv` : distance de chaque artiste à tous les autres. Ziak est-il atypique ?
- `06_2_marqueurs_lexicaux.csv` : mots sur- et sous-employés par Ziak.
- `06_3_stabilite_temporelle.csv` : évolution du style de Ziak entre 2020-2021 et 2022-2024.
- `06_4_voisinage_ziak.csv` : ses voisins stylistiques (*non versionné*).
- `06_5_controle_elision.csv` : vérifie que les élisions (« j' », « t' ») ne sont pas un
  artefact de transcription.

**Étapes 08 et 09 — Mikeysem au format LRFAF**
- `08_mikeysem_collecte.csv` : métadonnées Genius des titres de Mikeysem.
- `08_mikeysem_estimations.csv` : variables lexicométriques estimées (lexiques reconstitués).
- `09_1_controle_arithmetique.csv` : relations internes de LRFAF, que le pipeline
  reconstitué reproduit.
- `09_3_controle_interne.csv` : écarts entre le pipeline reconstitué et LRFAF (*non versionné*).
  `09_2_controle_archive.csv` n'est plus produit : l'archive source renvoie une erreur 404.

**Étape 10 — Ziak et Mikeysem**
- `10_1_validation_petite_taille.csv` : puissance de la méthode à la taille de Mikeysem
  (3 745 mots).
- `10_2_rang_mikeysem.csv` : rang de Mikeysem vu depuis Ziak, par tirage.
- `10_3_seuils_petite_taille.csv` : seuils H1/H0 recalculés à cette taille (*non versionné*).
- `10_4_imposteurs.csv` : test des imposteurs, Mikeysem contre de vrais jumeaux.
- `10_5_rangs_compares.csv` : rang de Mikeysem comparé à celui des autres candidats.
- `11_discographie_mikeysem.csv` : discographie de Mikeysem (21 titres), relevée sur
  Genius. Aucune étape ne la régénère : **à conserver**.

**Étapes 13 et 14 — liens d'auteur réels, servant de repères**
- `13_1_alias_reels_bruts.csv`, `13_2_alias_reels_synthese.csv` : un rappeur solo
  retrouve-t-il son groupe ?
- `13_3_effet_dilution.csv` : comment la détection baisse avec le nombre de rappeurs du groupe.
- `14_1_alias_temporel_bruts.csv`, `14_2_alias_temporel_synthese.csv` : un artiste qui
  change de nom reste-t-il détectable ?

**Étapes 15 et 16 — web7**
- `15_1_web7_bruts.csv`, `15_2_web7_synthese.csv` : rang de web7 vu depuis Ziak (textes
  complets, sans ad-libs, période contemporaine), et le test inverse.
- `15_3_credits_auteurs_ziak.csv` : auteurs crédités par Genius pour chaque titre de Ziak.
  Lu par l'étape 16 et par l'article ; aucune étape ne le régénère : **à conserver**.
- `16_1_test_2025_web7.csv` : les titres de 2025 crédités à web7 ressemblent-ils davantage
  à web7 ? (test de permutation)
- `16_2_permutation_2025.csv` : distribution de la distance sous le hasard.
- `16_3_controles_puissance.csv` : ce que le test aurait détecté (100 % web7, moitié-moitié).

**Étape 18 — les featurings**
- `18_1_requetes_bruts.csv`, `18_2_requetes_synthese.csv` : verdict avec la requête Ziak
  reconstruite depuis Genius, invités retirés ou non.
- `18_3_rangs_par_requete.csv` : rangs des principaux candidats, selon la requête.
- `18_4_effet_collaborateurs.csv` : les artistes invités par Ziak sont-ils avantagés ?
- `18_5_couplets_de_ziak.csv` : effet du retrait des couplets de Ziak chez les candidats.
- `18_6_simulation_contamination.csv` : à partir de quelle part de texte étranger la
  méthode échoue.

**Étape 20 — nettoyage des featurings**
- `20_1_nettoyage_resume.csv` : bilan global (titres re-collectés, mots retirés, seuils).
- `20_2_membres_detectes.csv` : intervenants reconnus comme membres d'un groupe, donc gardés.
- `20_3_nettoyage_par_artiste.csv` : mots gardés et retirés par artiste (option 2).
- `20_4_option1_par_artiste.csv` : titres écartés par artiste, et artistes qui sortent du
  test (option 1).

**Étape 22 — n-grammes de mots, sur les petits corpus**
- `22_1_ngrammes_mots_synthese.csv` : pour Mikeysem et web7, puissance et rang avec les
  quatre familles de traits (mots fréquents, 4-grammes de caractères, bigrammes et
  trigrammes de mots).
- `22_2_puissance_ngrammes_mots.csv` : chaque essai de validation (rang du jumeau).
- `22_3_rangs_ngrammes_mots.csv` : rang de Mikeysem et de web7, par tirage.

## `figures/` — graphiques (régénérables, étape 07 et étape 21)

Même découpage que `resultats/` : racine pour le corpus publié, puis `sans_invites/` et
`sans_feats/`. Le préfixe de chaque figure est celui de l'étape dont elle illustre les
résultats.

| Figure | Ce qu'elle montre |
|---|---|
| `02_1_biais_de_taille.png` | L'approche naïve classe les artistes selon leur volume de texte (dans l'article). |
| `03_1_validation.png` | Puissance du protocole sur vérité-terrain. |
| `04_1_verdict_H0_H1.png` | La séparation de Ziak face aux repères H0 et H1 (dans l'article). |
| `05_1_candidats_imposteurs.png` | Test des imposteurs sur les principaux candidats. |
| `06_1_profil_ziak.png` | Marqueurs lexicaux et excentricité de Ziak. |
| `10_1_test_mikeysem.png` | Le test Ziak / Mikeysem. |
| `13_1_alias_reels.png` | Repères : rappeurs solo et leur groupe. |
| `14_1_alias_temporel.png` | Repères : changements d'identité (dans l'article). |
| `16_1_web7.png` | Le test web7 (dans l'article). |
| `18_1_featurings.png` | Effet des featurings (corpus publié seulement). |
| `21_1_pipeline.png` | Schéma de la chaîne de traitement (étape 21). |

Dans `sans_feats/`, `16_1_web7.png` manque : sans ses titres avec invités, Rimkus n'a plus
assez de texte pour cette figure.
