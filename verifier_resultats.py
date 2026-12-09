"""Contrôles des corpus réels et de la provenance après reconstruction."""
from pathlib import Path
import json
import re
import numpy as np
import pandas as pd
from ziak_integrite import (VARIANTES_ACTUELLES, REFERENCE, signature, a_jour)


def main():
    strict = pd.read_csv("donnees/corpus_sans_feats.csv")
    decisions = pd.read_csv("donnees/resultats/20_5_decisions_par_titre.csv")
    retenus = decisions[decisions.retenu_strict]
    assert set(zip(strict.artist, strict.url)) == set(zip(retenus.artist, retenus.url))
    assert strict.statut_verification.eq("verifie_sans_invite").all()
    assert not ((strict.artist == "Nekfeu") & (strict.title == "À force de vivre mal")).any()
    assert decisions.loc[decisions.etat.eq("inconnu"), "retenu_strict"].eq(False).all()
    assert strict.n_words.eq(strict.lyrics.fillna("").map(lambda s: len(re.findall(r"\w+", re.sub("['’]", " ", s).lower())))).all()
    assert strict.n_unique_words.le(strict.n_words).all()
    # Ces anciennes mesures ne doivent plus se faire passer pour celles des textes réécrits.
    assert strict.sentiment2.isna().all() and "origine_sentiment2" in strict
    for variante in VARIANTES_ACTUELLES:
        d = Path("donnees/resultats") / variante
        cache = Path("donnees/cache") / variante
        assert a_jour(cache / "meta.parquet", signature(variante, "cache")), variante
        meta = pd.read_parquet(cache / "meta.parquet")
        for f in ["counts_mfw.npz", "counts_char.npz", "counts_w2.npz", "counts_w3.npz"]:
            with np.load(cache / f) as z:
                assert z["shape"][0] == len(meta), (variante, f)
        for f in ["02_4_synthese_diagnostic.csv", "03_3_seuils_decision.csv",
                  "04_6_verdict_hypotheses.csv", "05_4_imposteurs_reference.csv",
                  "06_3_stabilite_temporelle.csv", "10_5_rangs_compares.csv",
                  "13_2_alias_reels_synthese.csv", "14_2_alias_temporel_synthese.csv",
                  "15_2_web7_synthese.csv", "16_1_test_2025_web7.csv",
                  "22_1_ngrammes_mots_synthese.csv"]:
            assert a_jour(d / f, signature(variante)), (variante, f)
        part = pd.read_csv(d / "03_6_partition_artistes.csv")
        calibration = set(part.loc[part.usage == "calibration", "artist"])
        evaluation = set(part.loc[part.usage == "evaluation", "artist"])
        assert calibration and evaluation and not calibration & evaluation
        evals = pd.read_csv(d / "03_4_evaluation_presence_absence.csv")
        assert set(evals.artist) == evaluation
        verdict = pd.read_csv(d / "04_6_verdict_hypotheses.csv")
        seuils = pd.read_csv(d / "03_3_seuils_decision.csv")
        for r in verdict.itertuples():
            s = seuils[(seuils.features == r.features) & (seuils.metric == r.metric)].iloc[0]
            ll1 = -.5*((r.sep_ziak-s.sep_H1_moy)/s.sep_H1_sd)**2-np.log(s.sep_H1_sd)
            ll0 = -.5*((r.sep_ziak-s.sep_H0_moy)/s.sep_H0_sd)**2-np.log(s.sep_H0_sd)
            assert np.isclose(ll0-ll1, r.log_rapport_vraisemblance_H0_H1)
        consensus = pd.read_csv(d / "04_5_consensus_candidats.csv")
        assert consensus.n_methodes.eq(4).all()
        assert consensus.n_apparitions.eq(120).all()
        sens = pd.read_csv(d / "16_4_sensibilite_facteurs.csv")
        for _, g in sens.groupby("variante"):
            assert len(g) == 4 and g.reference_lrfa.nunique() == 1
            assert g.p_valeur.gt(0).all() and g.p_valeur.le(1).all()
        volumes = pd.read_csv(d / "01_volumes_tirages.csv")
        candidats = volumes[volumes.cible_tokens == 12000]
        assert candidats.tokens_reels.ge(12000).all()
        print(f"{variante} : corpus, matrices, provenance, partition, verdict et sensibilité vérifiés")
    print(f"CORPUS STRICT : {len(strict)} titres ; toutes les vérifications ont réussi")


if __name__ == "__main__":
    main()
