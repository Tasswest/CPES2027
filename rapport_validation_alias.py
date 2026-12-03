"""Rédige un compte rendu Markdown à partir des sorties vérifiées, sans recalcul."""
from pathlib import Path
import json
import pandas as pd

from validation_alias import ROOT, OUT, verify
from comparaison_verification import sha, write_json


def table(df):
    def cell(x):
        if pd.isna(x):
            return "—"
        if isinstance(x,float):
            return f"{x:.6f}".rstrip('0').rstrip('.')
        if x == "caracteres_cosine_delta":
            return "Caractères + Cosine Delta"
        return str(x).replace("|", "/").replace("\n", " ")
    rows = ["| " + " | ".join(map(str,df.columns)) + " |", "| " + " | ".join(["---"]*len(df.columns)) + " |"]
    rows += ["| " + " | ".join(cell(x) for x in row) + " |" for row in df.itertuples(index=False,name=None)]
    return "\n".join(rows)


def percent(value):
    return "—" if pd.isna(value) else f"{100*value:.1f} %".replace(".",",")


def main():
    verify()
    synth = pd.read_csv(OUT / "synthese_validation.csv")
    pairs = pd.read_csv(OUT / "synthese_verification_paires.csv")
    target = pd.read_csv(OUT / "ziak_decisions.csv")
    eligibility = pd.read_csv(OUT / "eligibilite.csv")
    partition = pd.read_csv(OUT / "partition_artistes.csv")
    notices = pd.read_csv(OUT / "nettoyage_notices_genius.csv")
    aliases = pd.read_csv(OUT / "alias_documentes.csv")
    ranks = pd.concat([pd.read_csv(OUT/f"classements_{m}.csv") for m in
                      ["caracteres_cosine_delta","LUAR","CISR"]],ignore_index=True)
    primary = target[(target.methode == "caracteres_cosine_delta") & (target.volume == 3000)].iloc[0]
    target_top = ranks[(ranks.artist == "Ziak") & (ranks.usage == "Ziak") & (ranks.volume == 3000) & (ranks.rang == 1)]
    primary_summary = synth[synth.volume == 3000].copy()
    rows = []
    for r in primary_summary.itertuples():
        rows.append({"Méthode":r.methode,"Artistes testés":r.n_artistes_classement,
                     "Bon premier candidat":percent(r.top1),"Attribution correcte acceptée":percent(r.taux_attribution_correcte_stable),
                     "Faux positifs absent":f"{r.faux_positifs_absent}/{r.n_absents_stabilite}",
                     "FPR observé":percent(r.FPR_absent),"Borne haute IC95":percent(r.FPR_IC95_haut)})
    primary_table = pd.DataFrame(rows)
    ranking = synth[["methode","volume","n_artistes_classement","top1","rang_median"]].copy()
    ranking["top1"] = ranking.top1.map(percent)
    ranking["volume"] = ranking.volume.map(lambda n:"1 chanson" if n==0 else str(n))
    ranking.columns = ["Méthode","Cible tokens","Artistes testés","Top 1","Rang médian"]
    alias_table = aliases[(aliases.scenario == "present") & (aliases.volume.isin([0,1500,3000,6000,12000]))][
        ["artist","methode","volume","n_blocs","rang_vrai_premier_bloc","rang_vrai_median","statut"]]
    album_top = ranks[(ranks.usage == "Ziak_album_complet") & (ranks.rang == 1)][
        ["methode","artist","candidat","distance","tokens_requete"]]
    specific = ranks[(ranks.artist == "Ziak") & (ranks.volume == 3000) & (ranks.candidat.isin(["web7","Mikeysem"]))].groupby(
        ["methode","candidat","usage"]).agg(rang_min=("rang","min"),rang_median=("rang","median"),rang_max=("rang","max")).reset_index()
    n_controls = len(partition)
    removed = int(notices.tokens_apres.eq(0).sum())
    changed = int(notices.tokens_apres.gt(0).sum())
    conclusion = ("La règle principale accepte un rapprochement statistique, à examiner avec sa puissance, ses erreurs et les sources indépendantes."
                  if bool(primary.accepte) else
                  "La règle principale n'accepte aucun rapprochement permettant de proposer un ancien pseudonyme de Ziak.")
    if primary.statut == "calibration_insuffisante":
        conclusion += " L'effectif de calibration à ce volume ne permet pas d'atteindre le seuil fixé."
    if primary.statut == "candidats_non_concordants":
        conclusion += " Le meilleur candidat change entre les trois ensembles de chansons."
    control = primary_summary[primary_summary.methode == "caracteres_cosine_delta"].iloc[0]
    if pd.notna(control.taux_attribution_correcte_stable) and control.taux_attribution_correcte_stable < .5:
        conclusion += (f" **Cette absence de rapprochement est peu informative : la règle n'accepte correctement que "
                       f"{percent(control.taux_attribution_correcte_stable)} des contrôles positifs disposant de trois blocs. "
                       "On ne peut donc pas en déduire que le bon artiste est absent de la base.**")
    text = f'''# Validation d'un ancien pseudonyme de Ziak — résultats du 18 novembre 2026

{conclusion} **Ce résultat n'établit ni une identité civile ni l'absence de co-écriture.**

## Ce qui a réellement été testé

{n_controls} contrôles ordinaires, répartis entre {int(partition.usage.eq('fond').sum())} artistes de fond,
{int(partition.usage.eq('calibration').sum())} de calibration et {int(partition.usage.eq('evaluation').sum())} d'évaluation.
Les requêtes sont postérieures aux références et ne partagent avec elles ni chanson,
ni titre normalisé, ni famille d'album. Deux changements de nom documentés et le
changement de genre de Disiz/Peter Punk sont réservés à l'évaluation descriptive.

Le nouveau nettoyage reconstruit les textes depuis les archives : {changed} titres
ont un texte modifié non vide, et {removed} titres supplémentaires sont exclus faute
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

{table(primary_table)}

Les effectifs des taux de stabilité concernent seulement les artistes disposant
de trois blocs complets ; ceux du classement peuvent être supérieurs. Un taux
faible de faux positifs doit être lu avec son intervalle et la puissance : un
système qui s'abstient toujours a aussi zéro faux positif. Les erreurs d'attribution
acceptées lorsque le vrai artiste est présent sont exportées séparément.

Pour Ziak : statut **{primary.statut}**, valeur de dépassement **{primary.p_absence:.4f}**,
sur **{int(primary.calibration_n_artistes)} artistes négatifs de calibration**.
Cette valeur n'est pas une probabilité qu'un candidat soit ou ne soit pas Ziak.
Lorsqu'aucun candidat n'est commun aux trois blocs, la valeur 1 est la convention
d'abstention de la règle ; elle n'est pas une preuve statistique d'absence.

{table(target_top[['methode','block','candidat','distance','tokens_requete']])}

## Effet du volume sur le classement

{table(ranking)}

Les volumes sont des cibles minimales atteintes par chansons entières : les mots
réellement utilisés figurent dans les documents et classements. À 12 000 tokens,
on évalue le classement d'une requête ; on n'annonce pas une stabilité sur trois
blocs qui n'existent pas. Les LR de vérification par paires, AUC, EER et Cllr sont
dans `synthese_verification_paires.csv` ; ils ne sont pas des probabilités d'identité.
Une bonne séparation de paires tirées au hasard n'assure pas que le vrai artiste
batte chacun des centaines de concurrents de la galerie. Ce sont deux tâches distinctes.

{table(pairs[pairs.volume.isin([3000,12000])][['methode','volume','n_artistes_test','AUC_distance','EER_distance','Cllr']].round(3))}

## Les changements documentés sont-ils retrouvés ?

{table(alias_table)}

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

{table(album_top)}

## web7 et Mikeysem

{table(specific)}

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
'''
    path = ROOT / "RESULTATS_VALIDATION_ALIAS.md"
    path.write_text(text)
    write_json(path.with_suffix('.md.provenance.json'),{"rapport_sha256":sha(path),"generateur_sha256":sha(__file__),
        "calculs_sha256":sha(OUT/'provenance.json')})
    print(path)


if __name__ == '__main__':
    main()
