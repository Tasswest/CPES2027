"""Régressions sur les erreurs de l'audit, sans collecte ni calcul de l'étude."""
import ast
import json
from pathlib import Path
import re
import sys
import tempfile
import unicodedata
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ziak_integrite import alias_artiste, annotation_non_interprete, a_jour, enregistrer

NOTEBOOK = Path(__file__).resolve().parents[1] / "ziak_stylometrie.ipynb"


class NettoyageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cells = json.loads(NOTEBOOK.read_text())["cells"]
        cls.ns = {"re": re, "unicodedata": unicodedata,
                  "annotation_non_interprete": annotation_non_interprete}
        exec("from __future__ import annotations\n" + "".join(cells[12]["source"]), cls.ns)

    def test_invite_recurrent_ne_devient_pas_membre(self):
        texte = "[Couplet 1 : Nekfeu]\ntexte principal\n[Couplet 2 : Alpha Wann]\ntexte invité"
        resultat, _ = self.ns["texte_selon_option"](texte, alias_artiste("Nekfeu"), "titres")
        self.assertIsNone(resultat)

    def test_membres_explicites_du_groupe(self):
        texte = "[Couplet : Akhenaton]\ntexte principal\n[Refrain : Shurik'n]\nrefrain"
        resultat, _ = self.ns["texte_selon_option"](texte, alias_artiste("IAM"), "titres")
        self.assertIsNotNone(resultat)

    def test_tag_ne_supprime_pas_un_morceau_solo(self):
        texte = "[Intro : tag]\nmarque sonore\n[Couplet]\ntexte principal"
        resultat, _ = self.ns["texte_selon_option"](texte, {"Ziak"}, "titres", [])
        self.assertIsNotNone(resultat)
        self.assertNotIn("marque sonore", resultat)
        self.assertIn("texte principal", resultat)

    def test_sample_non_attribue_separe_du_featuring(self):
        texte = "[Couplet]\ntexte principal\n[Outro: Voix Japonaise]\nextrait"
        resultat, _ = self.ns["texte_selon_option"](texte, {"Ziak"}, "titres", [])
        self.assertIsNotNone(resultat)
        self.assertNotIn("extrait", resultat)

    def test_couplet_dune_voix_inconnue_exclut_tout_le_morceau(self):
        texte = "[Couplet]\ntexte principal\n[Couplet : voix non identifiée]\ntexte autre voix"
        resultat, _ = self.ns["texte_selon_option"](texte, {"Mikeysem"}, "titres", [])
        self.assertIsNone(resultat)

    def test_featuring_annonce_sans_balises(self):
        resultat, _ = self.ns["texte_selon_option"]("texte", {"Ziak"}, "titres", ["Zed"])
        self.assertIsNone(resultat)

    def test_numeros_ne_sont_pas_des_interpretes(self):
        self.assertIsNone(self.ns["interpretes"]("Couplet : 1 & 2"))

    def test_variantes_conservees_et_doublons_ambigus_exclus(self):
        import pandas as pd
        cells = json.loads(NOTEBOOK.read_text())["cells"]
        code = "".join(cells[8]["source"])
        arbre = ast.parse(code)
        ns = dict(self.ns, pd=pd, NORMALISER=False)
        for node in arbre.body:
            if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id in
                    {"GENIUS_NOISE", "NON_LETTERS", "APOSTROPHES"} for t in node.targets):
                exec(compile(ast.Module(body=[node], type_ignores=[]), "test", "exec"), ns)
            if isinstance(node, ast.FunctionDef) and node.name in {"clean_lyrics", "tokenize", "load_corpus"}:
                exec(compile(ast.Module(body=[node], type_ignores=[]), "test", "exec"), ns)
        with tempfile.TemporaryDirectory() as dossier:
            d = Path(dossier)
            commun = "intro " * 120
            lignes = [("A", "version alpha", commun+"alpha"),
                      ("A", "version beta", commun+"beta"),
                      ("A", "copie alpha", commun+"alpha"),
                      ("B", "partage", "autre "*130),
                      ("C", "partage", "autre "*130)]
            df = pd.DataFrame(lignes, columns=["artist", "title", "lyrics"])
            df["year"], df["url"] = 2020, [f"url-{i}" for i in range(len(df))]
            path = d / "corpus.csv"
            df.to_csv(path, index=False)
            ns.update(corpus_csv=lambda: path, export_dir=lambda: d)
            resultat = ns["load_corpus"]()
            self.assertEqual(len(resultat), 2)
            self.assertEqual(set(resultat.artist), {"A"})
            self.assertEqual(set(resultat.lyrics_clean), {commun.strip()+" alpha", commun.strip()+" beta"})

    def test_sortie_modifiee_ou_manquante_invalide_etape(self):
        with tempfile.TemporaryDirectory() as dossier:
            p = Path(dossier) / "03_3_seuils.csv"
            q = Path(dossier) / "03_1_validation.csv"
            p.write_text("seuil\n1\n")
            q.write_text("essai\n1\n")
            provenance = {"signature": "test"}
            enregistrer(p, provenance)
            self.assertTrue(a_jour(p, provenance))
            q.write_text("essai\n2\n")
            self.assertFalse(a_jour(p, provenance))
            enregistrer(p, provenance)
            q.unlink()
            self.assertFalse(a_jour(p, provenance))


if __name__ == "__main__":
    unittest.main()
