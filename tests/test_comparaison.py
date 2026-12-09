"""Vérifie les conventions statistiques du nouveau benchmark par paires."""
import unittest

import numpy as np

from comparaison_verification import auc_eer, log_density, make_pairs


class TestVerification(unittest.TestCase):
    def test_roc_ex_aequo(self):
        auc, eer = auc_eer(np.array([1, 0, 1, 0]), np.zeros(4))
        self.assertAlmostEqual(auc, .5)
        self.assertAlmostEqual(eer, .5)

    def test_roc_parfaite_et_inverse(self):
        labels = np.array([1, 1, 0, 0])
        self.assertEqual(auc_eer(labels, np.array([4, 3, 2, 1])), (1., 0.))
        self.assertEqual(auc_eer(labels, np.array([1, 2, 3, 4])), (0., 1.))

    def test_kde_equivalence_code_publie_et_queues(self):
        # L'équivalence à la somme des noyaux exclut une confusion entre
        # bande passante absolue et facteur de covariance de scipy.gaussian_kde.
        train = np.array([.1, .2, .3, .35, .6])
        scores = np.array([.12, .3, 100.])
        actual, bandwidth = log_density(train, scores)
        expected = np.mean(np.exp(-.5*((scores[:2, None]-train)/bandwidth)**2), axis=1)
        expected /= bandwidth*np.sqrt(2*np.pi)
        np.testing.assert_allclose(actual[:2], np.log(expected), atol=1e-12)
        self.assertTrue(np.isfinite(actual[2]))
        with self.assertRaises(ValueError):
            log_density(np.ones(8), scores)

    def test_paires_sans_fuite_entre_ensembles(self):
        import tempfile
        from pathlib import Path
        from unittest.mock import patch
        import pandas as pd

        docs = pd.DataFrame([
            {"artist": f"{usage}_{a}", "usage": usage, "doc_id": k*18+a*6+i}
            for k, usage in enumerate(["calibration", "evaluation"])
            for a in range(3) for i in range(6)])
        with tempfile.TemporaryDirectory() as temp, patch("comparaison_verification.OUT", Path(temp)):
            pairs = make_pairs(docs)
        self.assertEqual(len(pairs), 180)
        self.assertTrue((pairs.groupby(["usage", "meme_artiste"]).size() == 45).all())
        lookup = docs.set_index("doc_id")
        self.assertTrue((lookup.loc[pairs.i, "usage"].to_numpy() == pairs.usage.to_numpy()).all())
        self.assertTrue((lookup.loc[pairs.j, "usage"].to_numpy() == pairs.usage.to_numpy()).all())
        negative = pairs[pairs.meme_artiste == 0]
        keys = [tuple(sorted((i, j))) for i, j in zip(negative.i, negative.j)]
        self.assertEqual(len(keys), len(set(keys)))


if __name__ == "__main__":
    unittest.main()
