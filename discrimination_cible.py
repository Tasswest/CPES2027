"""Deux détecteurs supervisés : web7/autres et Mikeysem/autres.

Validation imbriquée à trois plis : artistes négatifs disjoints et chansons
positives disjointes. Ziak n'entre jamais dans l'apprentissage ni la sélection.
"""
from __future__ import annotations
import argparse
import importlib.metadata
import json
from pathlib import Path
from unittest.mock import patch
import warnings
import numpy as np
import pandas as pd
from scipy.stats import beta
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.svm import LinearSVC
from sklearn.exceptions import ConvergenceWarning
import joblib

import validation_alias_donnees as data
from comparaison_verification import sha,digest,write_json

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'donnees/resultats/discrimination_cible'
CACHE=ROOT/'donnees/cache/discrimination_cible'
SEED=20261123
CS=[.1,1.,10.]


def sources():
    files=[Path(__file__),ROOT/'validation_alias_donnees.py',ROOT/'comparaison_verification.py',
           ROOT/'ziak_integrite.py',ROOT/'ziak_stylometrie.ipynb',ROOT/'donnees/corpus_sans_feats.csv',
           ROOT/'donnees/genius/corpus_balises.jsonl']
    files+=list((ROOT/'donnees/genius').glob('*_raw.json'))
    files+=list((ROOT/'donnees/transcriptions_mikeysem').glob('*.txt'))
    return {str(p.relative_to(ROOT)):sha(p) for p in sorted(files)}


def prepare():
    OUT.mkdir(parents=True,exist_ok=True);CACHE.mkdir(parents=True,exist_ok=True)
    # Le chargeur écrit son audit : isoler cette sortie de l'ancienne étude.
    with patch.object(data,'OUT',OUT):
        base=data.load_strict()
        extra=data.supplementary()
    excluded={data.norme(a) for a in ['Ziak','Mikeysem','Prochains héritiers',*data.ALIASES['web7']]}
    base=base[~base.artist.map(data.norme).isin(excluded)].copy()
    base['label']='autre'
    extra['label']=extra.artist
    frame=pd.concat([base,extra],ignore_index=True)
    ambiguous=frame.groupby('song_hash').label.transform('nunique')>1
    frame.loc[ambiguous].drop(columns='text').to_csv(OUT/'doublons_inter_corpus_exclus.csv',index=False)
    frame=frame[~ambiguous].drop_duplicates(['label','song_hash']).reset_index(drop=True)
    frame['family']=frame.artist+'::'+frame.title_key
    frame['id']=np.arange(len(frame))
    frame.drop(columns='text').to_csv(OUT/'chansons.csv',index=False)
    write_json(CACHE/'textes.json',frame.text.tolist())
    write_json(CACHE/'preparation.json',{'sources':sources(),'textes_sha256':sha(CACHE/'textes.json'),
                                       'chansons_sha256':sha(OUT/'chansons.csv')})
    print(frame.groupby('label').size().to_string(),flush=True)


def load():
    meta=json.loads((CACHE/'preparation.json').read_text())
    if meta['sources']!=sources() or sha(CACHE/'textes.json')!=meta['textes_sha256'] or sha(OUT/'chansons.csv')!=meta['chansons_sha256']:
        raise RuntimeError('Préparation périmée ou modifiée')
    f=pd.read_csv(OUT/'chansons.csv');f['text']=json.loads((CACHE/'textes.json').read_text())
    return f


def folds(frame,target):
    result=pd.Series(-1,index=frame.index,dtype=int)
    for positive in [False,True]:
        part=frame[frame.label.eq(target)==positive]
        units=part.family if positive else part.artist
        groups=sorted(units.unique(),key=lambda x:digest([SEED,x]))
        if len(groups)<3:raise ValueError('Moins de trois unités indépendantes par classe')
        assignment={g:i%3 for i,g in enumerate(groups)}
        result.loc[part.index]=units.map(assignment)
    return result


def vectorizer():
    return TfidfVectorizer(analyzer='char',ngram_range=(3,5),min_df=2,max_features=60000,
                           sublinear_tf=True,norm='l2',dtype=np.float64)


def classifier(c):
    return LinearSVC(C=c,class_weight='balanced',dual=True,tol=.001,max_iter=20000,random_state=SEED)


def confusion(y,p):
    return {'TP':int(((y==1)&p).sum()),'FN':int(((y==1)&~p).sum()),
            'FP':int(((y==0)&p).sum()),'TN':int(((y==0)&~p).sum())}


def threshold(y,score):
    # Optimiser la plus faible des deux sensibilités, pas l'exactitude dominée
    # par les milliers de négatifs. Les égalités sont traitées ensemble.
    order=np.argsort(-score,kind='stable');s=score[order];v=y[order]
    ends=np.r_[np.flatnonzero(np.diff(s)),len(s)-1]
    tp=np.r_[0,np.cumsum(v)[ends]];fp=np.r_[0,np.cumsum(1-v)[ends]]
    tpr=tp/sum(y);tnr=1-fp/sum(1-y)
    candidates=np.r_[np.nextafter(s[0],np.inf),s[ends]]
    best=max(range(len(candidates)),key=lambda i:(min(tpr[i],tnr[i]),(tpr[i]+tnr[i])/2,tnr[i]))
    return float(candidates[best]),(float(min(tpr[best],tnr[best])),float((tpr[best]+tnr[best])/2),float(tnr[best]))


def select(frame,target):
    fold=folds(frame,target);y=frame.label.eq(target).astype(int).to_numpy()
    scores={c:np.zeros(len(frame)) for c in CS}
    for k in range(3):
        tr=fold.to_numpy()!=k;va=~tr
        v=vectorizer();a=v.fit_transform(frame.loc[tr,'text']);b=v.transform(frame.loc[va,'text'])
        for c in CS:
            model=classifier(c)
            with warnings.catch_warnings():
                warnings.simplefilter('error',ConvergenceWarning)
                model.fit(a,y[tr])
            scores[c][va]=model.decision_function(b)
    choices=[]
    for c in CS:
        cut,quality=threshold(y,scores[c]);choices.append((quality,-c,c,cut))
    _,_,c,cut=max(choices)
    return c,cut


def interval(k,n):
    return [0. if k==0 else float(beta.ppf(.025,k,n-k+1)),
            1. if k==n else float(beta.ppf(.975,k+1,n-k))]


def train():
    frame=load();(OUT/'modeles_figes.json').unlink(missing_ok=True)
    metrics=[];manifest={};checks={}
    for target in ['web7','Mikeysem']:
        f=frame[frame.label.isin(['autre',target])].copy().reset_index(drop=True)
        fold=folds(f,target);y=f.label.eq(target).astype(int).to_numpy()
        prediction=np.zeros(len(f),dtype=bool);margins=np.zeros(len(f));parameters=[]
        for k in range(3):
            tr=fold.to_numpy()!=k;te=~tr
            checks[f'{target}_pli{k}_artistes_negatifs_disjoints']=set(f.loc[tr&f.label.eq('autre'),'artist']).isdisjoint(f.loc[te&f.label.eq('autre'),'artist'])
            checks[f'{target}_pli{k}_chansons_positives_disjointes']=set(f.loc[tr&f.label.eq(target),'family']).isdisjoint(f.loc[te&f.label.eq(target),'family'])
            c,cut=select(f.loc[tr].reset_index(drop=True),target)
            v=vectorizer();a=v.fit_transform(f.loc[tr,'text']);b=v.transform(f.loc[te,'text'])
            model=classifier(c);model.fit(a,y[tr]);s=model.decision_function(b)
            prediction[te]=s>=cut;margins[te]=s-cut
            parameters.append({'pli':k,'C':c,'seuil':cut})
            print(target,'pli',k,confusion(y[te],prediction[te]),flush=True)
        details=f.drop(columns='text').copy();details['pli']=fold;details['positif_reel']=y
        details['prediction_positive']=prediction;details['marge_seuil']=margins
        details.to_csv(OUT/f'validation_{target}.csv',index=False)
        q=confusion(y,prediction);n1=sum(y);n0=sum(1-y)
        q.update(cible=target,n_positifs=int(n1),n_autres=int(n0),
                 rappel=q['TP']/n1,specificite=q['TN']/n0,
                 exactitude=(q['TP']+q['TN'])/len(y),
                 exactitude_equilibree=(q['TP']/n1+q['TN']/n0)/2,
                 precision=q['TP']/max(q['TP']+q['FP'],1),
                 reference_toujours_autre=n0/len(y),
                 rappel_IC95=interval(q['TP'],n1),FPR_IC95=interval(q['FP'],n0),
                 cent_pour_cent_observe=q['FN']==0 and q['FP']==0)
        metrics.append(q)
        print('Sélection finale sans Ziak :',target,flush=True)
        c,cut=select(f,target)
        v=vectorizer();a=v.fit_transform(f.text);model=classifier(c);model.fit(a,y)
        path=CACHE/f'modele_{target}.joblib';joblib.dump({'vectorizer':v,'classifier':model,'seuil':cut},path)
        names=v.get_feature_names_out();w=model.coef_[0];inds=np.argsort(w)[-40:][::-1]
        pd.DataFrame({'ngramme':names[inds],'poids':w[inds]}).to_csv(OUT/f'traits_{target}.csv',index=False)
        manifest[target]={'C':c,'seuil':cut,'validation':parameters,'modele':str(path.relative_to(ROOT)),'sha256':sha(path)}
    checks['Ziak_absent_apprentissage']=all('Ziak' not in pd.read_csv(OUT/f'validation_{t}.csv').label.unique() for t in manifest)
    if not all(checks.values()):raise RuntimeError(checks)
    write_json(OUT/'verification.json',checks);write_json(OUT/'mesures.json',metrics)
    serial=pd.DataFrame(metrics).copy()
    serial.to_csv(OUT/'mesures.csv',index=False)
    write_json(OUT/'modeles_figes.json',{'modeles':manifest,'sources':sources(),
        'versions':{p:importlib.metadata.version(p) for p in ['scikit-learn','numpy','pandas','scipy']},
        'sorties':{p.name:sha(p) for p in OUT.iterdir() if p.is_file() and p.name!='modeles_figes.json'}})
    report=['DETECTION WEB7 / AUTRES ET MIKEYSEM / AUTRES','Validation imbriquée : 3 plis externes, 3 plis internes.','Ziak réservé ; aucune application automatique.','']
    for q in metrics:
        report += [q['cible'],f"Chansons positives : {q['n_positifs']} ; autres : {q['n_autres']}",
                   f"TP={q['TP']} FN={q['FN']} FP={q['FP']} TN={q['TN']}",
                   f"Rappel={q['rappel']:.2%} ; spécificité={q['specificite']:.2%} ; précision={q['precision']:.2%}",
                   f"Exactitude équilibrée={q['exactitude_equilibree']:.2%} ; exactitude brute={q['exactitude']:.2%}",
                   f"Référence toujours-autre={q['reference_toujours_autre']:.2%}",
                   f"100 % observé dans cette validation : {q['cent_pour_cent_observe']}",'']
    report += ['Les chansons positives sont séparées, pas nécessairement leurs albums ou transcripteurs.',
               'Mikeysem possède un corpus très petit et partiellement transcrit : le style peut être confondu avec la source.',
               'Les n-grammes pondérés sont exportés pour examiner ces artefacts.',
               'Une classification positive de Ziak serait une compatibilité avec ce détecteur, pas une preuve d’identité.']
    (OUT/'rapport.txt').write_text('\n'.join(report)+'\n')
    print('\n'.join(report),flush=True)


def apply():
    f=load();manifest=json.loads((OUT/'modeles_figes.json').read_text())
    if manifest['sources']!=sources():raise RuntimeError('Modèles périmés')
    z=f[f.label=='Ziak'].copy();output=z.drop(columns='text')
    for t,spec in manifest['modeles'].items():
        path=ROOT/spec['modele']
        if sha(path)!=spec['sha256']:raise RuntimeError('Modèle modifié')
        m=joblib.load(path);margin=m['classifier'].decision_function(m['vectorizer'].transform(z.text))-m['seuil']
        output[f'marge_{t}']=margin;output[f'detecte_{t}']=margin>=0
    output.to_csv(OUT/'application_Ziak.csv',index=False)
    write_json(OUT/'application_Ziak.provenance.json',{'modeles_figes_sha256':sha(OUT/'modeles_figes.json'),
                'sortie_sha256':sha(OUT/'application_Ziak.csv')})
    print(output[['title','detecte_web7','detecte_Mikeysem']].to_string(index=False))


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--preparer',action='store_true');p.add_argument('--entrainer',action='store_true');p.add_argument('--appliquer',action='store_true')
    a=p.parse_args()
    if a.preparer:prepare()
    if a.entrainer:train()
    if a.appliquer:apply()
    if not any(vars(a).values()):p.error('Choisir --preparer, --entrainer ou --appliquer')
