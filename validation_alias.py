"""Validation d'un ancien pseudonyme : périodes/albums séparés, rejet et stabilité.

Expérience indépendante ; protocole fixé dans VALIDATION_ALIAS.md.
--preparer fige les documents, --executer calcule, --verifier contrôle les empreintes.
"""
from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
import time

import numpy as np
import pandas as pd
from scipy.stats import beta

from comparaison_verification import digest, sha, write_json, log_density, auc_eer
from validation_alias_donnees import (ROOT, CACHE, OUT, SEED, RUPTURES, load_strict,
                                    match_albums, supplementary, norme, GROUPES)

METHODS = ["caracteres_cosine_delta", "LUAR", "CISR"]
VOLUMES = [0, 1500, 3000, 6000, 12000]  # 0 : une chanson complète
PRIMARY = 3000
ALPHA = .05
EXTRA_GROUPS = ["47ter", "Butter Bullets", "Cabadzi", "Manau", "Stupeflip", "Klub des Loosers"]


def ordered(g, artist):
    return g.assign(_order=g.song_hash.map(lambda h: digest([SEED, artist, h]))).sort_values("_order").drop(columns="_order")


def take_blocks(g, volume, maximum=3):
    """Chansons entières ; jamais réutilisées entre les blocs d'un même volume."""
    result, current, total = [], [], 0
    for r in g.itertuples():
        current.append(int(r.song_id))
        total += int(r.n_tokens)
        if volume == 0 or total >= volume:
            result.append(current)
            current, total = [], 0
            if len(result) == maximum:
                break
    return result  # le reliquat sous le seuil n'est jamais un document complet


def separate(g, cut, transition=False, punk=False):
    early = g[g.year < cut].copy()
    late = g[g.year == 2010].copy() if punk else g[g.year > cut if transition else g.year >= cut].copy()
    common_albums = set(early.album_key) & set(late.album_key)
    common_titles = set(early.title_key) & set(late.title_key)
    early = early[~early.album_key.isin(common_albums) & ~early.title_key.isin(common_titles)]
    late = late[~late.album_key.isin(common_albums) & ~late.title_key.isin(common_titles)]
    return early, late


def input_hashes():
    files = [ROOT / "donnees/corpus_sans_feats.csv", ROOT / "ziak_stylometrie.ipynb",
             ROOT / "ziak_integrite.py", ROOT / "comparaison_verification.py",
             ROOT / "validation_alias_donnees.py", ROOT / "validation_alias_modeles.py", Path(__file__).resolve(),
             ROOT / "donnees/genius/ziak_raw.json", ROOT / "donnees/genius/web7_raw.json",
             ROOT / "donnees/genius/mikeysem_raw.json"]
    files += [ROOT / "donnees/genius/corpus_balises.jsonl"]
    files += [ROOT / "donnees/resultats/15_3_credits_auteurs_ziak.csv"]
    files += list((ROOT / "donnees/transcriptions_mikeysem").glob("*.txt"))
    files += list((CACHE / "catalogue").glob("*.json"))
    files += [OUT / "controles_avant_catalogue.csv", CACHE / "artistes_catalogue.json"]
    return {str(p.relative_to(ROOT)): sha(p) for p in sorted(files) if p.exists()}


def prepare():
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "provenance.json").unlink(missing_ok=True)
    base = load_strict()
    albums = match_albums(base)
    wanted = pd.read_csv(OUT / "controles_avant_catalogue.csv")
    pairs, status = {}, []
    for r in wanted.itertuples():
        if norme(r.artist) in {norme(a) for a in EXTRA_GROUPS}:
            continue
        g = albums[albums.artist == r.artist]
        early, late = separate(g, r.cut)
        ok = early.n_tokens.sum() >= 1500 and late.n_tokens.sum() >= 1500
        status.append({"artist": r.artist, "type": "controle", "cut": r.cut,
                       "tokens_avant": int(early.n_tokens.sum()), "tokens_apres": int(late.n_tokens.sum()),
                       "albums_avant": early.album_key.nunique(), "albums_apres": late.album_key.nunique(),
                       "retenu": bool(ok)})
        if ok:
            pairs[r.artist] = (early, late, "controle")
    for artist, cut in [*RUPTURES.items(), ("Disiz", 2010)]:
        early, late = separate(albums[albums.artist == artist], cut, transition=artist in RUPTURES, punk=artist == "Disiz")
        ok = early.n_tokens.sum() >= 1500 and late.n_tokens.sum() >= 100
        status.append({"artist": artist, "type": "alias_documente" if artist != "Disiz" else "changement_genre_documente",
                       "cut": cut, "tokens_avant": int(early.n_tokens.sum()), "tokens_apres": int(late.n_tokens.sum()),
                       "albums_avant": early.album_key.nunique(), "albums_apres": late.album_key.nunique(), "retenu": bool(ok)})
        if ok:
            pairs[artist] = (early, late, status[-1]["type"])
    pd.DataFrame(status).to_csv(OUT / "eligibilite.csv", index=False)
    controls = sorted([a for a, (_, _, t) in pairs.items() if t == "controle"], key=lambda a: digest([SEED, a]))
    if len(controls) < 30:
        raise ValueError(f"Seulement {len(controls)} contrôles exploitables : compléter le catalogue")
    n = len(controls)
    usage = {a: "fond" if i < int(.25*n) else "calibration" if i < int(.625*n) else "evaluation"
             for i, a in enumerate(controls)}
    pd.DataFrame([{"artist": a, "usage": u} for a, u in usage.items()]).to_csv(OUT / "partition_artistes.csv", index=False)
    # Galerie antérieure à 2020, sans Ziak ni groupes connus.
    excluded = {norme(a) for a in [*GROUPES, *EXTRA_GROUPS, "Ziak", "web7", "7 Jaws", "Mikeysem"]}
    old = base[(base.year <= 2019) & ~base.artist.map(norme).isin(excluded)].copy()
    old = old[~old.artist.isin(pairs)]
    old["album"] = "non_documente"
    old["album_key"] = ""
    old["source"] = "LRFAF_sans_feats"
    extra = supplementary()
    old = pd.concat([old, extra[(extra.artist == "web7") & (extra.year <= 2019)]], ignore_index=True)
    early_parts = [old]
    late_parts = []
    for artist, (early, late, kind) in pairs.items():
        early = early.copy(); late = late.copy()
        early["source"] = "LRFAF_album_apparie"; late["source"] = "LRFAF_album_apparie"
        late["usage"] = usage.get(artist, kind)
        early_parts.append(early); late_parts.append(late)
    references = pd.concat(early_parts, ignore_index=True)
    queries = pd.concat(late_parts, ignore_index=True)
    ziak = extra[extra.artist == "Ziak"].copy()
    ziak["usage"] = "Ziak"
    mikey = extra[extra.artist == "Mikeysem"].copy()
    # Une seule version par titre normalisé, y compris dans les sources externes.
    references = references.drop_duplicates(["artist", "title_key"])
    queries = queries.drop_duplicates(["artist", "title_key"])
    all_songs = pd.concat([references, queries, ziak, mikey], ignore_index=True)
    all_songs = all_songs.drop_duplicates(["artist", "song_hash"])
    ambiguous = all_songs.groupby("song_hash").artist.transform("nunique") > 1
    all_songs.loc[ambiguous].drop(columns="text").to_csv(OUT / "textes_communs_exclus.csv", index=False)
    all_songs = all_songs[~ambiguous].reset_index(drop=True)
    all_songs["song_id"] = np.arange(len(all_songs))
    lookup = all_songs.set_index(["artist", "song_hash"]).song_id.to_dict()
    def ids(frame):
        frame = frame.copy()
        frame = frame[[((a,h) in lookup) for a,h in zip(frame.artist,frame.song_hash)]]
        frame["song_id"] = [lookup[a,h] for a,h in zip(frame.artist,frame.song_hash)]
        return frame
    references, queries, ziak, mikey = map(ids, [references, queries, ziak, mikey])
    docs = []
    def add(artist, role, volume, block, selected, use):
        g = all_songs.iloc[selected]
        docs.append({"doc_id": len(docs), "artist": artist, "role": role, "volume": volume,
                     "block": block, "usage": use, "song_ids": selected,
                     "tokens_reels": int(g.n_tokens.sum()), "n_chansons": len(g),
                     "annee_min": int(g.year.min()) if g.year.notna().all() else None,
                     "annee_max": int(g.year.max()) if g.year.notna().all() else None,
                     "albums": sorted(set(g.album_key.dropna()) - {""})})
    for artist, g in references.groupby("artist"):
        ordered_g = ordered(g, artist)
        for volume in VOLUMES:
            blocks = take_blocks(ordered_g, 6000 if volume == 0 else volume, 1)
            if blocks:
                add(artist, "reference", volume, 0, blocks[0], usage.get(artist, "galerie"))
    for artist, g in pd.concat([queries, ziak], ignore_index=True).groupby("artist"):
        ordered_g = ordered(g, artist)
        for volume in VOLUMES:
            for block, selected in enumerate(take_blocks(ordered_g, volume, 1 if volume == 12000 else 3)):
                add(artist, "requete", volume, block, selected, str(g.usage.iloc[0]))
    for album, g in ziak.groupby("album_key"):
        if album:
            add("Ziak", "album_complet", 3000, 0, g.song_id.tolist(), "Ziak")
    for volume in VOLUMES:
        blocks = take_blocks(ordered(mikey, "Mikeysem"), 6000 if volume == 0 else volume, 1)
        if blocks:
            add("Mikeysem", "reference_hors_anteriorite", volume, 0, blocks[0], "exploratoire")
    documents = pd.DataFrame(docs)
    used = set(i for selected in documents.song_ids for i in selected)
    # Les matrices sont indexées par song_id ; garder l'ordre explicite et
    # remapper après suppression des chansons inutilisées.
    selected_songs = all_songs[all_songs.song_id.isin(used)].copy().reset_index(drop=True)
    remap = {int(old): int(new) for new, old in enumerate(selected_songs.song_id)}
    selected_songs["song_id"] = np.arange(len(selected_songs))
    documents["song_ids"] = documents.song_ids.map(lambda ls: [remap[i] for i in ls])
    # Vérifications de séparation avant tout modèle.
    for artist in pairs:
        ref_ids = set(i for ls in documents[(documents.artist == artist) & (documents.role == "reference")].song_ids for i in ls)
        q_ids = set(i for ls in documents[(documents.artist == artist) & (documents.role == "requete")].song_ids for i in ls)
        if ref_ids & q_ids:
            raise ValueError(f"Fuite de chansons pour {artist}")
        if ref_ids and q_ids:
            r, q = selected_songs.iloc[sorted(ref_ids)], selected_songs.iloc[sorted(q_ids)]
            if set(r.album_key) & set(q.album_key) or set(r.title_key) & set(q.title_key) or r.year.max() >= q.year.min():
                raise ValueError(f"Fuite d'album, de titre ou de période pour {artist}")
    exported = documents.copy()
    for col in ["song_ids", "albums"]:
        exported[col] = exported[col].map(json.dumps)
    exported.to_csv(OUT / "documents.csv", index=False)
    selected_songs.drop(columns="text").to_csv(OUT / "chansons.csv", index=False)
    # Cache local des textes, ignoré par Git, indispensable aux seuls calculs.
    CACHE.mkdir(parents=True, exist_ok=True)
    path = CACHE / "textes.json"
    write_json(path, selected_songs.text.tolist())
    write_json(CACHE / "preparation.json", {"entrees": input_hashes(), "textes_sha256": sha(path),
        "documents_sha256": sha(OUT / "documents.csv"), "chansons_sha256": sha(OUT / "chansons.csv"),
        "checks": {"chansons_disjointes": True, "albums_disjoints": True, "periodes_disjointes": True},
        "n_controles": n, "partition": Counter(usage.values())})
    print(f"Préparation : {n} contrôles ; {len(selected_songs)} chansons ; {len(documents)} documents", flush=True)


def load_prepared():
    meta = json.loads((CACHE / "preparation.json").read_text())
    current = input_hashes()
    if meta["entrees"] != current:
        raise RuntimeError("Entrées modifiées depuis la préparation ; relancer --preparer")
    for path, expected in [(CACHE / "textes.json", meta["textes_sha256"]),
                           (OUT / "documents.csv", meta["documents_sha256"]),
                           (OUT / "chansons.csv", meta["chansons_sha256"])]:
        if sha(path) != expected:
            raise RuntimeError(f"Sortie préparée modifiée : {path}")
    songs = pd.read_csv(OUT / "chansons.csv")
    songs["text"] = json.loads((CACHE / "textes.json").read_text())
    docs = pd.read_csv(OUT / "documents.csv")
    for col in ["song_ids", "albums"]:
        docs[col] = docs[col].map(json.loads)
    return songs, docs, meta


def document_vectors(name, songs, docs):
    from validation_alias_modeles import encode_songs
    if name == "caracteres_cosine_delta":
        bg_docs = docs[(docs.role == "reference") & (docs.usage == "fond") & (docs.volume == 12000)]
        if len(bg_docs) < 3:
            bg_docs = docs[(docs.role == "reference") & (docs.usage == "fond") & (docs.volume == 3000)]
        totals = Counter()
        for i in sorted(set(i for ls in bg_docs.song_ids for i in ls)):
            t = songs.text.iloc[i]
            totals.update(t[k:k+4] for k in range(len(t)-3))
        vocab = sorted(totals, key=lambda t: (-totals[t], t))[:3000]
        index = {w:i for i,w in enumerate(vocab)}
        counts = np.zeros((len(songs),len(vocab)), dtype=np.float64)
        for r,t in enumerate(songs.text):
            c = Counter(t[k:k+4] for k in range(len(t)-3))
            for w,n in c.items():
                if w in index:
                    counts[r,index[w]] = n
        vectors = np.vstack([counts[ls].sum(axis=0) for ls in docs.song_ids])
        vectors /= np.maximum(vectors.sum(axis=1,keepdims=True),1)
        write_json(OUT / "vocabulaire_caracteres.json", vocab)
        return vectors, {"vocabulaire": len(vocab), "apprentissage": "artistes_fond_uniquement"}
    song_vectors, audit = encode_songs(name, songs)
    lengths = songs.n_tokens.to_numpy()
    vectors = np.vstack([np.average(song_vectors[ls],axis=0,weights=lengths[ls]) for ls in docs.song_ids])
    return vectors, audit


def project(name, vectors, docs, volume):
    values = vectors.copy()
    params = {}
    if name == "caracteres_cosine_delta":
        ids = docs.index[(docs.role == "reference") & (docs.usage == "fond") & (docs.volume == volume)].to_numpy()
        if len(ids) < 3:
            raise ValueError(f"Fond insuffisant pour le volume {volume}")
        mu, sd = values[ids].mean(0), values[ids].std(0)
        sd[sd < 1e-12] = 1
        values = (values-mu)/sd
        params = {"mu": mu.tolist(), "sd": sd.tolist(), "n_fond": len(ids)}
    norm = np.linalg.norm(values,axis=1,keepdims=True)
    if not np.isfinite(values).all() or (norm < 1e-12).any():
        raise ValueError("Documents vides ou non finis")
    return values/norm, params


def stable_score(distances, names):
    best = np.argmin(distances,axis=1)
    same = len(set(best.tolist())) == 1
    winner = str(names[best[0]]) if same else ""
    score = float(np.min(1-distances[:,best[0]])) if same and len(best) == 3 else None
    return winner, score


def conformal_p(score, calibration):
    if score is None:
        return 1.
    values = np.array([-np.inf if x is None or pd.isna(x) else x for x in calibration])
    return float((1+(values >= score).sum())/(1+len(values)))


def ci_binomial(k,n):
    if not n:
        return (None,None)
    return (0. if k == 0 else float(beta.ppf(.025,k,n-k+1)),
            1. if k == n else float(beta.ppf(.975,k+1,n-k)))


def evaluate_method(name, vectors, docs):
    raw_rows, rankings, pair_rows, target_rows, norms = [], [], [], [], {}
    for volume in VOLUMES:
        values, norms[str(volume)] = project(name,vectors,docs,volume)
        refs = docs[(docs.role == "reference") & (docs.volume == volume)]
        ref_ids, names = refs.doc_id.to_numpy(), refs.artist.to_numpy()
        query = docs[(docs.role == "requete") & (docs.volume == volume)]
        for artist,g in query.groupby("artist",sort=True):
            g = g.sort_values("block")
            dist = np.clip(1-values[g.doc_id] @ values[ref_ids].T,0,2)
            use = g.usage.iloc[0]
            present = artist in set(names)
            if artist != "Ziak" and not present:
                continue  # aucun faux « positif connu » sous le volume requis
            for b,row in enumerate(g.itertuples()):
                order = np.argsort(dist[b],kind="stable")
                for rank,i in enumerate(order if artist == "Ziak" else order[:10],1):
                    rankings.append({"methode":name,"volume":volume,"artist":artist,"usage":use,
                                     "block":row.block,"candidat":names[i],"rang":rank,
                                     "distance":float(dist[b,i]),"tokens_requete":row.tokens_reels,
                                     "tokens_reference":int(refs.iloc[i].tokens_reels)})
                if present:
                    ci = int(np.flatnonzero(names == artist)[0])
                    # Négatif tiré sans regarder les scores, distinct du plus proche.
                    allowed = np.flatnonzero((refs.usage.to_numpy() == use) & (names != artist)) if use in ["calibration","evaluation"] else np.flatnonzero(names != artist)
                    if not len(allowed):
                        continue
                    ni = int(allowed[int(digest([SEED,artist,volume,b])[:12],16) % len(allowed)])
                    for same,i in [(1,ci),(0,ni)]:
                        pair_rows.append({"methode":name,"volume":volume,"artist":artist,"usage":use,
                                          "candidat":names[i],"usage_candidat":refs.usage.iloc[i],
                                          "block":row.block,"meme_artiste":same,"distance":float(dist[b,i])})
            winner,score = stable_score(dist,names)
            true_ranks = [int(np.flatnonzero(np.argsort(d,kind="stable") == np.flatnonzero(names == artist)[0])[0])+1 for d in dist] if present else []
            record = {"methode":name,"volume":volume,"artist":artist,"usage":use,"n_blocs":len(g),
                      "n_candidats":len(names),"winner":winner,"score_stable":score,
                      "rang_vrai_premier_bloc":true_ranks[0] if true_ranks else None,
                      "rang_vrai_median":float(np.median(true_ranks)) if true_ranks else None,
                      "top1_premier_bloc":bool(true_ranks and true_ranks[0] == 1),
                      "mots_requete_min":int(g.tokens_reels.min()),"mots_requete_max":int(g.tokens_reels.max())}
            if present:
                record["scenario"] = "present"
                raw_rows.append(record)
                keep = names != artist
                absent_winner, absent_score = stable_score(dist[:,keep],names[keep])
                raw_rows.append({**record,"scenario":"absent","winner":absent_winner,"score_stable":absent_score,
                                 "n_candidats":int(keep.sum()),"rang_vrai_premier_bloc":None,"rang_vrai_median":None,
                                 "top1_premier_bloc":False})
            else:
                target_rows.append({**record,"scenario":"Ziak"})
        # Chaque album complet est une sensibilité, sans lui attribuer le seuil
        # calibré pour trois requêtes de 3 000 tokens.
        if volume == PRIMARY:
            for row in docs[docs.role == "album_complet"].itertuples():
                dist = np.clip(1-values[row.doc_id] @ values[ref_ids].T,0,2)
                order = np.argsort(dist,kind="stable")
                for rank,i in enumerate(order,1):
                    rankings.append({"methode":name,"volume":volume,"artist":"Ziak_album:"+";".join(row.albums),
                                     "usage":"Ziak_album_complet","block":0,"candidat":names[i],"rang":rank,
                                     "distance":float(dist[i]),"tokens_requete":row.tokens_reels,
                                     "tokens_reference":int(refs.iloc[i].tokens_reels)})
        # Mikeysem : comparaison descriptive, ses textes datés sont majoritairement
        # postérieurs à l'émergence de Ziak. Il ne rejoint pas la galerie antérieure.
        mike = docs[(docs.role == "reference_hors_anteriorite") & (docs.volume == volume)]
        z = query[query.artist == "Ziak"]
        if len(mike) and len(z):
            for b,row in enumerate(z.itertuples()):
                distance = float(np.clip(1-values[row.doc_id] @ values[int(mike.doc_id.iloc[0])],0,2))
                gallery_dist = np.clip(1-values[row.doc_id] @ values[ref_ids].T,0,2)
                rankings.append({"methode":name,"volume":volume,"artist":"Ziak","usage":"Mikeysem_hors_anteriorite",
                                 "block":row.block,"candidat":"Mikeysem","rang":int((gallery_dist < distance).sum())+1,
                                 "distance":distance,"tokens_requete":row.tokens_reels,
                                 "tokens_reference":int(mike.tokens_reels.iloc[0])})
    write_json(OUT / f"standardisation_{name}.json",norms)
    raw = pd.DataFrame(raw_rows)
    targets = pd.DataFrame(target_rows)
    allrows = pd.concat([raw,targets],ignore_index=True)
    allrows["p_absence"] = 1.
    allrows["calibration_n_artistes"] = 0
    for volume in VOLUMES:
        cal = raw[(raw.volume == volume) & (raw.usage == "calibration") & (raw.scenario == "absent") & (raw.n_blocs == 3)]
        mask = allrows.volume == volume
        allrows.loc[mask,"p_absence"] = [conformal_p(None if pd.isna(x) else x,cal.score_stable)
                                             for x in allrows.loc[mask,"score_stable"]]
        allrows.loc[mask,"calibration_n_artistes"] = len(cal)
    allrows["accepte"] = (allrows.p_absence <= ALPHA) & (allrows.n_blocs == 3)
    allrows["decision_primaire"] = (name == "caracteres_cosine_delta") & (allrows.volume == PRIMARY)
    allrows["statut"] = np.select([
        allrows.n_blocs < 3,
        allrows.calibration_n_artistes < 19,
        allrows.score_stable.isna(),
        allrows.accepte,
    ],["moins_de_trois_blocs","calibration_insuffisante","candidats_non_concordants","seuil_franchi"],
        default="seuil_non_franchi")
    allrows["attribution_correcte"] = allrows.accepte & allrows.winner.eq(allrows.artist) & allrows.scenario.eq("present")
    allrows.to_csv(OUT / f"decisions_{name}.csv",index=False)
    rank_frame = pd.DataFrame(rankings)
    # LR de vérification par paire : calibration et évaluation séparées par artiste.
    pairs = pd.DataFrame(pair_rows)
    metrics = []
    for volume,g in pairs.groupby("volume"):
        cal = g[g.usage == "calibration"]
        test = g[g.usage == "evaluation"]
        if len(cal) < 20 or len(test) < 10:
            continue
        same = cal[cal.meme_artiste == 1].distance.to_numpy()
        diff = cal[cal.meme_artiste == 0].distance.to_numpy()
        ls,bws = log_density(same,g.distance.to_numpy())
        ld,bwd = log_density(diff,g.distance.to_numpy())
        pairs.loc[g.index,"log_LR"] = ls-ld
        rm = rank_frame.volume == volume
        r_same,_ = log_density(same,rank_frame.loc[rm,"distance"].to_numpy())
        r_diff,_ = log_density(diff,rank_frame.loc[rm,"distance"].to_numpy())
        rank_frame.loc[rm,"log_LR_paire_exploratoire"] = r_same-r_diff
        mask = g.usage.to_numpy() == "evaluation"
        labels = g.loc[mask,"meme_artiste"].to_numpy()
        ll = (ls-ld)[mask]
        auc,eer = auc_eer(labels,-g.loc[mask,"distance"].to_numpy())
        cost = .5*(np.logaddexp(0,-ll[labels==1]).mean()+np.logaddexp(0,ll[labels==0]).mean())/np.log(2)
        metrics.append({"methode":name,"volume":int(volume),"n_artistes_test":test.artist.nunique(),
                        "AUC_distance":auc,"EER_distance":eer,"Cllr":float(cost),
                        "bande_meme":bws,"bande_different":bwd})
    pairs.to_csv(OUT / f"paires_{name}.csv",index=False)
    rank_frame.to_csv(OUT / f"classements_{name}.csv",index=False)
    return allrows,pd.DataFrame(metrics)


def summarise(decisions,metrics):
    rows = []
    for (method,volume),g in decisions[decisions.usage == "evaluation"].groupby(["methode","volume"]):
        present,absent = g[g.scenario == "present"],g[(g.scenario == "absent") & (g.n_blocs == 3)]
        k,n = int(absent.accepte.sum()),len(absent)
        lo,hi = ci_binomial(k,n)
        stable = present[present.n_blocs == 3]
        rows.append({"methode":method,"volume":int(volume),"n_artistes_classement":len(present),
                     "top1":float(present.top1_premier_bloc.mean()),"rang_median":float(present.rang_vrai_premier_bloc.median()),
                     "n_artistes_stabilite":len(stable),
                     "taux_attribution_correcte_stable":float(stable.attribution_correcte.mean()) if len(stable) else None,
                     "attributions_erronees_present":int((stable.accepte & ~stable.attribution_correcte).sum()),
                     "faux_positifs_absent":k,"n_absents_stabilite":n,"FPR_absent":k/n if n else None,
                     "FPR_IC95_bas":lo,"FPR_IC95_haut":hi})
    table = pd.DataFrame(rows)
    table.to_csv(OUT / "synthese_validation.csv",index=False)
    metrics.to_csv(OUT / "synthese_verification_paires.csv",index=False)
    decisions[decisions.usage.isin(["alias_documente","changement_genre_documente"])].to_csv(OUT / "alias_documentes.csv",index=False)
    decisions[decisions.usage == "Ziak"].to_csv(OUT / "ziak_decisions.csv",index=False)
    print(table.to_string(index=False),flush=True)
    print("ZIAK",decisions[decisions.usage == "Ziak"].to_string(index=False),flush=True)


def execute():
    songs,docs,prepared = load_prepared()
    (OUT / "provenance.json").unlink(missing_ok=True)
    results,metrics,audits = [],[],{}
    for name in METHODS:
        start = time.monotonic()
        vectors,audits[name] = document_vectors(name,songs,docs)
        decision,measure = evaluate_method(name,vectors,docs)
        results.append(decision); metrics.append(measure)
        print(name,"terminé en",round(time.monotonic()-start),"s",flush=True)
    summarise(pd.concat(results,ignore_index=True),pd.concat(metrics,ignore_index=True))
    checks = real_checks()
    checks["sans_troncature_neurale"] = all(audits[m]["troncatures"] == 0 for m in ["LUAR","CISR"])
    if not all(checks.values()):
        raise RuntimeError(checks)
    write_json(OUT / "verification.json",checks)
    provenance = {"entrees":input_hashes(),"preparation":prepared,"modeles":audits,
                  "parametres":{"primary":PRIMARY,"alpha":ALPHA,"volumes":VOLUMES,"seed":SEED},
                  "sorties":{p.name:sha(p) for p in sorted(OUT.iterdir()) if p.is_file() and p.name != "provenance.json"}}
    write_json(OUT / "provenance.json",provenance)
    verify()


def real_checks():
    songs,docs,_ = load_prepared()
    partition = pd.read_csv(OUT / "partition_artistes.csv")
    checks = {"partition_artist_unique":bool(partition.groupby("artist").usage.nunique().eq(1).all()),
              "textes_non_communs_entre_artistes":bool(songs.groupby("song_hash").artist.nunique().eq(1).all()),
              "references_anterieures_2020":bool(docs.loc[docs.role.eq("reference"),"annee_max"].lt(2020).all())}
    checks["volumes_reels_coherents"] = all(int(songs.iloc[r.song_ids].n_tokens.sum()) == r.tokens_reels for r in docs.itertuples())
    profiles = docs[docs.role.isin(["reference","requete","reference_hors_anteriorite"]) & docs.volume.gt(0)]
    checks["aucun_document_sous_volume"] = bool(profiles.tokens_reels.ge(profiles.volume).all())
    checks["blocs_sans_chanson_commune"] = all(
        len([i for ls in g.song_ids for i in ls]) == len(set(i for ls in g.song_ids for i in ls))
        for _,g in docs[docs.role.eq("requete")].groupby(["artist","volume"]))
    separation_ok = True
    for artist in set(docs.loc[docs.role.eq("requete"),"artist"]) & set(docs.loc[docs.role.eq("reference"),"artist"]):
        r_ids = set(i for ls in docs[(docs.role == "reference") & (docs.artist == artist)].song_ids for i in ls)
        q_ids = set(i for ls in docs[(docs.role == "requete") & (docs.artist == artist)].song_ids for i in ls)
        r,q = songs.iloc[sorted(r_ids)],songs.iloc[sorted(q_ids)]
        separation_ok &= not bool(r_ids & q_ids) and r.year.max() < q.year.min()
        separation_ok &= not bool(set(r.album_key.dropna()) & set(q.album_key.dropna()))
        separation_ok &= not bool(set(r.title_key) & set(q.title_key))
    checks["periodes_albums_titres_separes"] = bool(separation_ok)
    common_keys = None
    for method in METHODS:
        pairs = pd.read_csv(OUT / f"paires_{method}.csv")
        p = pairs[pairs.usage.isin(["calibration","evaluation"])]
        checks[f"paires_sans_fuite_{method}"] = bool(p.usage.eq(p.usage_candidat).all())
        decisions = pd.read_csv(OUT / f"decisions_{method}.csv")
        checks[f"acceptation_trois_blocs_{method}"] = bool(decisions.loc[decisions.accepte,"n_blocs"].eq(3).all())
        keys = set(map(tuple,decisions[["artist","volume","scenario","usage"]].to_numpy()))
        checks[f"memes_cas_{method}"] = common_keys is None or keys == common_keys
        common_keys = keys
    return checks


def verify():
    p = json.loads((OUT / "provenance.json").read_text())
    if p["entrees"] != input_hashes():
        raise RuntimeError("Entrées modifiées")
    for filename,expected in p["sorties"].items():
        if sha(OUT / filename) != expected:
            raise RuntimeError(f"Sortie modifiée : {filename}")
    for name in ["LUAR","CISR"]:
        a = p["modeles"][name]
        if sha(ROOT / a["cache"]) != a["cache_sha256"]:
            raise RuntimeError(f"Cache modifié : {name}")
    from comparaison_verification import CACHE as model_cache
    for relative,expected in p["modeles"]["LUAR"]["specification"]["fichiers_modeles"].items():
        if sha(model_cache / relative) != expected:
            raise RuntimeError(f"Poids modifiés : {relative}")
    load_prepared()
    checks = real_checks()
    if not all(checks.values()):
        raise RuntimeError(checks)
    print(f"Validation temporelle : provenance, sorties et {len(checks)} invariants vérifiés",flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--preparer",action="store_true")
    p.add_argument("--executer",action="store_true")
    p.add_argument("--verifier",action="store_true")
    args = p.parse_args()
    if args.preparer:
        prepare()
    if args.executer:
        execute()
    if args.verifier:
        verify()
    if not any(vars(args).values()):
        p.error("Choisir --preparer, --executer ou --verifier")
