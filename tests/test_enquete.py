"""Intégrité des résultats de l'enquête et absence de fuite entre ensembles."""
import hashlib,json,unittest
from pathlib import Path
import pandas as pd
R=Path(__file__).resolve().parent.parent;D=R/'Ziak_recherche';O=D/'resultats'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
class TestEnquete(unittest.TestCase):
    def test_resultats_et_sources_correspondent_au_manifeste(self):
        m=json.loads((O/'provenance.json').read_text())
        for name,h in m['sorties'].items():self.assertEqual(sha(D/name),h,name)
        for name,h in m['sources'].items():self.assertEqual(sha(R/name),h,name)
        n=json.loads((D/'Enquete_Ziak.ipynb').read_text())
        code=[''.join(c['source']) for c in n['cells'] if c['cell_type']=='code' and 'science' in c['metadata'].get('tags',[])]
        h=hashlib.sha256(json.dumps(code,sort_keys=True,ensure_ascii=False).encode()).hexdigest()
        self.assertEqual(m['code_science_sha256'],h)
    def test_pas_de_fuite_temporelle_ou_doublon(self):
        d=pd.read_csv(O/'corpus.csv');self.assertTrue(d.song_hash.is_unique);self.assertTrue(d.family.is_unique)
        a=pd.read_csv(O/'separations_temporelles.csv');self.assertTrue(a.familles_disjointes.all());self.assertTrue(a.albums_disjoints.all())
        self.assertTrue(all(json.loads((O/'verification.json').read_text()).values()))
    def test_calibration_respecte_le_volume(self):
        d=pd.read_csv(O/'classements_ziak.csv');wrong=~d.mots.between(2500,4500)
        self.assertTrue(d.loc[wrong,'p_max_galerie'].isna().all())
        self.assertTrue(d.loc[~wrong,'p_max_galerie'].between(0,1).all())
    def test_temoins_textuels_sont_anterieurs(self):
        d=pd.read_csv(O/'formulations_rares.csv');self.assertTrue((d.annee_source<d.annee_cible).all())
        self.assertFalse((d.cible==d.candidat).any());self.assertTrue((d.longueur>=5).all())
    def test_les_controles_et_ziak_sont_separes(self):
        d=pd.read_csv(O/'controles_rangs.csv');self.assertFalse(d.artist.eq('Ziak').any())
        c=pd.read_csv(O/'validation_sequences.csv');self.assertFalse(c.artist.eq('Ziak').any())
        d=pd.read_csv(O/'alertes_binaires_Ziak.csv');self.assertEqual(len(d),62)
if __name__=='__main__':unittest.main()
