import unittest
import numpy as np
import pandas as pd
from discrimination_cible import folds,threshold,confusion


class DiscriminationTests(unittest.TestCase):
    def test_une_chanson_et_un_artiste_negatif_ne_traversent_pas_les_plis(self):
        f=pd.DataFrame([{'artist':f'neg{a}','label':'autre','family':f'neg{a}::{s}'} for a in range(6) for s in range(2)]
                       +[{'artist':'web7','label':'web7','family':f'web7::{s}'} for s in range(6) for _ in range(2)])
        f['fold']=folds(f,'web7')
        self.assertTrue(f[f.label=='autre'].groupby('artist').fold.nunique().eq(1).all())
        self.assertTrue(f[f.label=='web7'].groupby('family').fold.nunique().eq(1).all())
        self.assertEqual(set(f.fold),{0,1,2})

    def test_seuil_ne_confond_pas_majorite_negative_et_detection_parfaite(self):
        y=np.array([0]*1000+[1,1])
        score=np.zeros(len(y));cut,_=threshold(y,score)
        c=confusion(y,score>=cut)
        self.assertGreater(c['FP']+c['FN'],0)

    def test_separation_parfaite_et_ex_aequo(self):
        y=np.array([0,0,1,1]);s=np.array([-.4,-.2,.1,.3])
        cut,_=threshold(y,s)
        self.assertEqual(confusion(y,s>=cut),{'TP':2,'FN':0,'FP':0,'TN':2})
        cut,_=threshold(y,np.ones(4))
        c=confusion(y,np.ones(4)>=cut)
        self.assertEqual(c['FP']+c['FN'],2)
