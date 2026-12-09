# Enquête sur les chansons de Ziak

Le dossier de travail principal est désormais **[Ziak_recherche](Ziak_recherche/)**.

- **[Notebook principal](Ziak_recherche/Enquete_Ziak.ipynb)** : corpus strict, contrôles temporels, recherche dans la galerie, formulations rares, constructions, rimes, séquences et vérification documentaire.
- **[Article PDF](Ziak_recherche/Article_Ziak.pdf)** et **[version Word](Ziak_recherche/Article_Ziak.docx)** : manuscrit français issu des résultats de l'enquête.
- **[Mode d'emploi](Ziak_recherche/LIRE_MOI.txt)** : exécution, fichiers et limites.

L'objectif est de tester les théories d'un ancien pseudonyme ou d'une contribution à l'écriture, en séparant les ressemblances textuelles des preuves documentaires. Un voisin dans un classement n'est pas automatiquement une identité.

## Exécuter

Depuis cette racine, avec l'environnement scientifique indiqué dans le dossier :

```sh
python3 Ziak_recherche/executer.py
python3 -m unittest discover -s tests -v
```

Les paroles locales restent dans `donnees/`. Le notebook ne télécharge rien implicitement. Les résultats actuels sont exploratoires ; aucune préinscription ni identification certaine n'est revendiquée.

## Organisation

| Emplacement | Rôle |
|---|---|
| `Ziak_recherche/` | Entrée principale, manuscrit, résultats et figures de la nouvelle enquête |
| `donnees/` | Sources locales et caches, dont les paroles intégrales |
| `tests/` | Vérifications du traitement, de la séparation des données et des résultats |
| `ziak_stylometrie.ipynb`, scripts et rapports de racine | Études historiques conservées pour la traçabilité |
| `article/` | Ancien article ; utiliser le nouveau manuscrit pour cette enquête |
| `sauvegardes/` | Sauvegardes locales avant réorganisation |

L'ancien README et le notebook historique ont été sauvegardés avant cette réorganisation. Les anciennes études LUAR/CISR, alias et discrimination supervisée restent distinctes ; leurs métriques sont reprises avec leur provenance, sans les assimiler aux nouveaux contrôles.
