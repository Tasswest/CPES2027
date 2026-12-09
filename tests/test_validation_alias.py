import unittest

import numpy as np
import pandas as pd

from validation_alias import take_blocks, separate, stable_score, conformal_p, ci_binomial
from validation_alias_modeles import window_ranges
from validation_alias_donnees import strip_editorial_header,mask_self_names,raw_namespace


class TestValidationAlias(unittest.TestCase):
    def test_credit_producteur_et_header_singulier_ne_sont_pas_invites(self):
        ns=raw_namespace()
        text=strip_editorial_header('Lyrics[Parole de "Titre"]\n[Produit par Jack Flaag]\n[Couplet]\nVraies paroles')
        kept,stats=ns['texte_selon_option'](text,{'Booba'},'titres')
        self.assertIsNotNone(kept)
        self.assertEqual(stats['sections_invites'],0)
        self.assertIn('Vraies paroles',kept)

    def test_scratch_est_retire_sans_exclure_chanson(self):
        ns=raw_namespace()
        text=strip_editorial_header('Lyrics[Intro - Scratch]\nUne voix reprise\n[Couplet]\nTexte principal')
        kept,stats=ns['texte_selon_option'](text,{'Artiste'},'titres')
        self.assertIsNotNone(kept)
        self.assertNotIn('Une voix reprise',kept)
        self.assertIn('Texte principal',kept)
    def test_nom_neutralise_sans_supprimer_sous_chaines(self):
        clean=lambda t:t.lower()
        self.assertEqual(mask_self_names('gims et maître gims disent grimser','Gims',clean),'et disent grimser')
    def test_notice_editoriale_exclue_et_intro_chantee_preservee(self):
        raw = '12 ContributorsFixette LyricsNotice qui décrit le rappeur Read More [Paroles de "Fixette"]\n[Intro]\nVraies paroles'
        cleaned = strip_editorial_header(raw)
        self.assertNotIn('Notice',cleaned)
        self.assertTrue(cleaned.startswith('[Intro]'))
        self.assertEqual(strip_editorial_header('LyricsIntro chantée\n[Couplet]\nSuite'), 'Intro chantée\n[Couplet]\nSuite')
    def test_fenetres_couvrent_tout_sans_surponderer_recouvrement(self):
        for n in [1, 510, 511, 512, 988, 1500, 9321]:
            windows = list(window_ranges(n))
            self.assertEqual(sum(new for _,_,new in windows), n)
            self.assertEqual(windows[0][0], 0)
            self.assertEqual(windows[-1][1], n)
            self.assertTrue(all(0 < stop-start <= 510 for start,stop,_ in windows))
            covered = set(i for start,stop,_ in windows for i in range(start,stop))
            self.assertEqual(len(covered), n)

    def test_chansons_entieres_disjointes_et_reliquat_rejete(self):
        songs = pd.DataFrame({'song_id':range(7),'n_tokens':[700,700,800,900,600,600,100]})
        blocks = take_blocks(songs,1500)
        self.assertEqual(blocks,[[0,1,2],[3,4]])
        flat = [i for block in blocks for i in block]
        self.assertEqual(len(flat),len(set(flat)))
        self.assertTrue(all(songs.iloc[b].n_tokens.sum() >= 1500 for b in blocks))

    def test_album_traversant_rupture_exclu_des_deux_cotes(self):
        songs = pd.DataFrame({'year':[2017,2017,2018,2019,2019],
                              'album_key':['ancien','reedite','transition','reedite','nouveau'],
                              'title_key':['a','b','c','d','e']})
        early,late = separate(songs,2018,transition=True)
        self.assertEqual(early.title_key.tolist(),['a'])
        self.assertEqual(late.title_key.tolist(),['e'])

    def test_concordance_trois_blocs_obligatoire(self):
        names = np.array(['A','B'])
        self.assertEqual(stable_score(np.array([[.1,.3],[.2,.4],[.3,.5]]),names),('A',.7))
        self.assertEqual(stable_score(np.array([[.1,.3],[.4,.2],[.3,.5]]),names),('',None))
        self.assertIsNone(stable_score(np.array([[.1,.3]]),names)[1])

    def test_resolution_calibration_et_ex_aequo_conservateurs(self):
        self.assertEqual(conformal_p(None,[None]*30),1.)
        self.assertEqual(conformal_p(.7,[.7]*30),1.)
        self.assertGreater(conformal_p(1.,[.1]*18),.05)
        self.assertEqual(conformal_p(1.,[.1]*19),.05)
        self.assertGreater(ci_binomial(0,30)[1],.05)


if __name__ == '__main__':
    unittest.main()
