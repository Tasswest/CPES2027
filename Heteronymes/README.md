# Changer de nom, changer de plume ? — reproduire l'étude

Ce dossier contient le code, les résultats et l'article de l'étude sur les pseudonymes du rap et le cas Ziak.
Le journal détaillé des choix et des résultats est dans [PROTOCOLE.md](PROTOCOLE.md). L'article est dans
[article/latex/article_heteronymes.pdf](article/latex/article_heteronymes.pdf).

Les paroles ne sont pas redistribuées. Il existe donc trois niveaux de reproduction, du plus simple au plus complet.

| Niveau | Ce qu'il faut | Ce qu'on refait |
|---|---|---|
| 1. Article | ce dépôt | figures, tableaux et PDF, à partir des résultats enregistrés |
| 2. Caractéristiques | ce dépôt | toutes les analyses principales, à partir des comptes par bloc publiés dans `caracteristiques/` |
| 3. Paroles | LRFAF, collectes Genius, jeu anglophone public | tout, y compris l'export des caractéristiques |

## Installation

Python 3.9 ou plus récent. Depuis la racine du dépôt :

```bash
python3 -m venv .venv
```

```bash
source .venv/bin/activate
```

```bash
pip install -r requirements.txt scikit-learn==1.3.0
```

Pour compiler l'article : un moteur LaTeX (`tectonic`, `latexmk` ou `pdflatex`), par exemple `brew install tectonic`.

Versions utilisées : Python 3.9, NumPy 1.26.4, pandas 2.3.3, scikit-learn 1.3.0, SciPy 1.13.1, pyarrow 21.0.0,
matplotlib 3.7.0. Toutes les commandes se lancent depuis la racine du dépôt.

## Niveau 1 : régénérer l'article

```bash
python3 Heteronymes/article/figures_article.py
```

```bash
python3 Heteronymes/article/generer_latex.py --compiler
```

```bash
python3 Heteronymes/article/generer_article.py
```

Tous les chiffres du texte sont lus dans `resultats/` au moment de la génération (`article/texte_article.py`).

## Niveau 2 : refaire les analyses à partir des caractéristiques publiées

Le dossier `caracteristiques/` contient, pour chaque bloc de chansons (au moins 1 500 mots, environ trois
chansons), ses métadonnées et ses comptes : 2 000 suites de trois caractères, 300 mots les plus fréquents,
liste fermée de mots outils. Ce sont des fréquences agrégées : elles ne permettent pas de reconstituer les
paroles, mais elles suffisent à recalculer exactement les quatre distances de l'étude. Refaites ainsi,
l'analyse principale (français et anglais) et le test Ziak/web7 redonnent les résultats enregistrés à 10⁻¹³
près (arrondis de calcul).

| Fichier | Contenu | Blocs |
|---|---|---|
| `blocs_fr_T{750,1500,3000}.parquet` | corpus français, option 1 (titres avec invités exclus) | 9 054 / 5 262 / 2 803 |
| `blocs_fr2_T{750,1500,3000}.parquet` | corpus français, option 2 (couplets d'invités retirés) | 11 062 / 6 382 / 3 402 |
| `blocs_en_T1500.parquet` | corpus américain | 15 087 |
| `blocs_ziak_T1500.parquet` | corpus français + Ziak (2020-2025) + web7 | 5 298 |
| `metadonnees.json` | empreintes SHA-256, tailles, paramètres | |

Colonnes : `artist`, `phase`, `cas` (artiste étudié ou témoin), `annee` (moyenne pondérée par les mots),
`n_chansons`, `n_tokens`, `ordre`, `n_mots`, `registre` (fichiers fr et en en T1500), puis `c3:…`, `mf:…` et
`mo:…` pour les comptes. Les blocs de 750 et 3 000 mots du corpus américain ne sont pas inclus : ils se
reconstruisent depuis le jeu de données public (niveau 3).

On active ce mode avec la variable `HETERONYMES_COMPTES=1` :

```bash
HETERONYMES_COMPTES=1 python3 Heteronymes/robustesse.py --corpus fr
```

| Analyse | Commande (préfixée par `HETERONYMES_COMPTES=1`) | Sorties |
|---|---|---|
| Changements de nom, analyse principale | `python3 Heteronymes/robustesse.py --corpus fr` (puis `fr2`, `en`) | `resultats/{fr,fr2,en}/09_*` |
| Sensibilité à la taille des blocs | `python3 Heteronymes/robustesse.py --corpus fr --tmin 750` (et 3000 ; `fr`, `fr2`) | `09_*_T750`, `09_*_T3000` |
| Audit de l'inférence, détail de Deltron 3030 | `python3 Heteronymes/revue3.py --corpus en` (et `fr`) | `10_*`, `12_*` |
| Paramètres de l'effet (b, s) | `python3 Heteronymes/parametres_echelle.py` | `resultats/parametres_effet.csv` |
| Ziak / web7 | `python3 Heteronymes/ziak_web7.py` | `resultats/ziak_web7/01`–`07` |
| Ziak / web7, validations | `python3 Heteronymes/ziak_validation.py` | `resultats/ziak_web7/08`–`11` |
| Mots qui font l'écart de Deltron 3030 | `python3 Heteronymes/deltron_mots.py` | `resultats/en/13_*` |

Les graines aléatoires sont fixées dans chaque script : 20261203 (`robustesse.py`), 20261204 (`ziak_web7.py`),
20261205 (`revue3.py`), 20261206 (`ziak_validation.py`). Le corpus anglais est le plus long à traiter.

Ce qui demande les chansons une à une, et n'est donc pas disponible à ce niveau :
- l'expérience d'attribution d'une chanson (`attribution_chanson.py`) ;
- la pseudo-hétéronymie de `revue3.py` (regroupement des chansons par thème ou par registre) ;
- l'analyse exploratoire du registre (`separation_genre.py`) et le pilote (`pilote.py`).

Pour le corpus américain, ces analyses se refont au niveau 3, à partir des données publiques.

## Niveau 3 : à partir des paroles

### Corpus américain (données publiques)

```bash
python3 Heteronymes/collecte_anglophone.py
```

Le script télécharge les dix fichiers du jeu `theelderemo/genius-lyrics-cleaned` (Hugging Face, 2,6 Go, licence
MIT), compare leur empreinte SHA-256 à celle des fichiers de l'étude (`provenance_anglophone.json`) et signale
toute différence, puis garde le rap et les pages des cas. Toutes les analyses anglophones se lancent ensuite sans `HETERONYMES_COMPTES`, par exemple :

```bash
python3 Heteronymes/robustesse.py --corpus en
```

```bash
python3 Heteronymes/attribution_chanson.py --corpus en
```

### Corpus français et Ziak / web7

Le corpus français demande deux sources qui ne sont pas dans le dépôt :
1. le corpus LRFAF (https://huggingface.co/datasets/regicid/LRFAF), à partir duquel le notebook
   `ziak_stylometrie.ipynb` (racine du dépôt) reconstruit `donnees/corpus_sans_feats.csv` et
   `donnees/corpus_sans_invites.csv` ;
2. les paroles balisées de Genius (`donnees/genius/corpus_balises.jsonl`, `ziak_raw.json`, `web7_raw.json`),
   collectées par le notebook (sections 3.3 et 5.1). Ces pages évoluent : une nouvelle collecte peut différer
   légèrement de celle de l'étude (novembre 2026). Les empreintes des corpus utilisés sont dans
   `donnees/*.provenance.json`.

Une fois ces fichiers en place, les scripts se lancent sans `HETERONYMES_COMPTES`. Le corpus nettoyé est mis en
cache dans `Heteronymes/cache/` (ignoré par Git).

Pour régénérer les caractéristiques publiées :

```bash
python3 Heteronymes/exporter_caracteristiques.py
```

## Pessoa et Gary / Ajar

| Étude | Commandes | Sorties |
|---|---|---|
| Pessoa (Wikisource, domaine public) | `python3 Heteronymes/pessoa/collecte_pessoa.py`, puis `python3 Heteronymes/pessoa/analyse_pessoa.py` (`--tmin 750 --k 4` pour la sensibilité) | `resultats/pessoa/` |
| Gary / Ajar | `python3 Heteronymes/ajar/preparer_ajar.py --pdf DOSSIER`, puis `python3 Heteronymes/ajar/analyse_ajar.py` (`--tmin 1000`, `4000`, `--k 6`) | `resultats/ajar/` |

Les romans de Gary, d'Ajar et des témoins sont protégés : ils ne sont pas dans le dépôt. Il faut ses propres
exemplaires numériques (PDF) des huit titres listés dans `ajar/preparer_ajar.py` ; le texte extrait va dans
`ajar/textes/`, ignoré par Git. `ajar/preparation.json` donne, pour chaque livre, le nombre de mots retenus et
l'empreinte SHA-256 du texte, pour vérifier qu'on retrouve le même texte. Graines : 20261207 (Pessoa), 20261208 (Ajar).

## Quasi-doublons

Depuis la septième version, les quasi-doublons sont retirés par défaut : au sein d'un artiste, deux textes dont les
suites de cinq mots se recouvrent à 50 % ou plus (indice de Jaccard) sont une même chanson (réédition, version
« LP » ou « clean », remaster), dont on garde la version la plus ancienne. La liste des chansons retirées est
dans `resultats/quasi_doublons_{fr,en}.csv` (`python3 Heteronymes/quasi_doublons.py`). Pour retrouver la version
antérieure de l'étude, lancer les scripts avec `HETERONYMES_QUASI_DOUBLONS=0` ; les résultats principaux de cette
version sont gardés dans `resultats/{fr,fr2,en}/09_robustesse_avec_quasi_doublons.csv`.

## Organisation du dossier

| Fichier | Rôle |
|---|---|
| `cas.csv`, `cas_en.csv` | phases des artistes étudiés (noms, années, pages Genius) |
| `credits_albums.csv` | crédits d'écriture relevés sur Wikipédia |
| `pilote.py`, `noyau.py` | chargement, blocs, distances, statistique d'effet |
| `robustesse.py` | analyse principale : placebos appariés, max-T, Holm, bootstrap, équivalence |
| `revue3.py` | audit de l'inférence, pseudo-hétéronymie, Deltron 3030 en détail |
| `ziak_web7.py`, `ziak_validation.py` | test Ziak / web7 et ses validations |
| `attribution_chanson.py` | peut-on attribuer une chanson ? |
| `separation_genre.py` | registre chanté / rappé (analyse exploratoire) |
| `parametres_echelle.py` | pente de dérive et échelle de l'effet |
| `quasi_doublons.py`, `deltron_mots.py` | quasi-doublons retirés ; mots qui font l'écart de Deltron 3030 |
| `collecte_anglophone.py`, `provenance_anglophone.json` | téléchargement du corpus américain, empreintes de référence |
| `exporter_caracteristiques.py` | export des comptes par bloc |
| `resultats/` | tous les tableaux de résultats, placebos et distributions |
| `article/` | texte (`texte_article.py`), figures, versions LaTeX, Word et PDF |
