"""Compléments demandés par la troisième relecture (3 décembre 2026).

    python3 Heteronymes/revue3.py --corpus en      (et fr)

1. Audit de l'inférence (toutes les comparaisons du corpus) :
   - quelle mesure porte la statistique max-T (la valeur p max-T teste « au moins une
     des quatre mesures s'écarte », pas la seule mesure principale) ;
   - valeurs p où chaque artiste témoin pèse autant, quel que soit le nombre de
     fenêtres (chevauchantes) qu'il fournit ;
   - placebos appariés aussi sur le changement de registre (part de lignes répétées,
     mots par ligne) entre les deux côtés ;
   - corrélations entre les quatre mesures sur les fenêtres placebo.
2. Pseudo-hétéronymie (corpus anglophone) : on coupe artificiellement la carrière
   de chaque témoin en deux « personas » qui n'existent pas : selon le thème
   (deux groupes de chansons par k-moyennes sur les mots pleins) ou selon le
   registre (moitié chantée / moitié rappée). Même statistique que pour les cas
   simultanés. Question : un effet de l'ordre de Deltron 3030 est-il fréquent
   quand on sépare simplement des projets très différents d'un même auteur ?
3. Deltron 3030 en détail : premier album (2000) contre second (2013), Del avant
   et après, et attribution de chaque bloc de Deltron parmi tous les artistes.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
import pilote as P  # noqa: E402
import noyau as N  # noqa: E402
import robustesse as R  # noqa: E402
from separation_genre import registre  # noqa: E402

GRAINE = 20261205
PRINCIPALE = R.PRINCIPALE
N_THEMES = 2


def charger(corpus):
    P.LANGUE = "en" if corpus == "en" else "fr"
    if P.MODE_COMPTES:                       # caractéristiques publiées : blocs avec leur registre
        P.CAS = pd.read_csv(ICI / ("cas_en.csv" if corpus == "en" else "cas.csv"), comment="#")
        return P.lire_comptes(corpus)
    if corpus == "en":
        P.CAS = pd.read_csv(ICI / "cas_en.csv", comment="#")
        d = P.preparer_en(P.charger_en())
        brut = d.lyrics
    else:
        P.CAS = pd.read_csv(ICI / "cas.csv", comment="#")
        d = P.preparer(P.charger_fr(corpus))
        source = "corpus_sans_invites.csv" if corpus == "fr2" else "corpus_sans_feats.csv"
        src = pd.read_csv(P.ROOT / "donnees" / source, usecols=["url", "lyrics"]).drop_duplicates("url")
        brut = d.url.map(src.set_index("url").lyrics)
    r = [registre(t) for t in brut]
    d["rep"] = [x[0] for x in r]
    d["mots_ligne"] = [x[1] for x in r]
    return d


def blocs_avec_registre(d):
    """P.blocs, plus le registre moyen de chaque bloc (pondéré par les mots)."""
    if P.est_table_de_blocs(d):
        return d
    b = P.blocs(d)
    reg = []
    for (_, _), g in d.sort_values(["artist", "year", "title"]).groupby(["artist", "phase"], sort=False):
        acc, n = [], 0
        for r in g.itertuples():
            acc.append((r.rep, r.mots_ligne, r.n_tokens)); n += r.n_tokens
            if n >= P.T_MIN:
                a = np.array(acc, float); ok = np.isfinite(a[:, 0])
                w = a[ok, 2]
                reg.append((np.average(a[ok, 0], weights=w), np.average(a[ok, 1], weights=w)) if ok.any()
                           else (np.nan, np.nan))
                acc, n = [], 0
    assert len(reg) == len(b)
    reg = np.array(reg)
    z = lambda x: (x - np.nanmean(x)) / np.nanstd(x)
    b["registre"] = z(reg[:, 0]) - z(reg[:, 1])
    return b


def fenetres(temoins, y, na, nb, mode, ecart, rng):
    """Comme robustesse.fenetres_nulles, avec l'artiste d'origine de chaque fenêtre."""
    out = []
    for k, idx in enumerate(temoins):
        for s0 in range(0, len(idx) - na - nb + 1):
            w = idx[s0:s0 + na + nb]
            if mode == "successif":
                A, B = w[:na], w[na:]
                if abs(np.abs(y[A][:, None] - y[B][None, :]).mean() - ecart) <= max(1.5, 0.5 * ecart):
                    out.append((A, B, k))
            else:
                for _ in range(R.TIRAGES_SIMULTANE):
                    p = rng.permutation(w)
                    out.append((np.sort(p[nb:]), np.sort(p[:nb]), k))
    if len(out) > R.MAX_NUL:
        out = [out[i] for i in rng.choice(len(out), R.MAX_NUL, replace=False)]
    return out


def audit(corpus, b, reps, para, y, rng):
    methodes = list(reps)
    temoins = [np.array(sorted(g.index, key=lambda i: y[i])) for _, g in b[~b.cas].groupby("artist")]
    reg = b.registre.values
    lignes, cors = [], []
    for (art, pa, pb, mode, typ) in R.COMPARAISONS[corpus]:
        ia = b.index[(b.artist == art) & (b.phase == pa)].values
        ib = b.index[(b.artist == art) & (b.phase == pb)].values
        if len(ia) == 0 or len(ib) == 0:
            continue
        A, B = map(np.array, R.choisir_local(ia, ib, y, mode))
        ecart = np.abs(y[A][:, None] - y[B][None, :]).mean()
        nuls = fenetres(temoins, y, len(A), len(B), mode, ecart, rng)
        obs = {m: N.effet_ab(reps[m], y, A, B, para[m]["lin"], N.lin, para[m]["s"]) for m in methodes}
        nul = {m: np.array([N.effet_ab(reps[m], y, a, bb, para[m]["lin"], N.lin, para[m]["s"]) for a, bb, _ in nuls])
               for m in methodes}
        art_n = np.array([k for _, _, k in nuls])
        dreg_n = np.array([abs(np.nanmean(reg[a]) - np.nanmean(reg[bb])) for a, bb, _ in nuls])
        ok = np.all([np.isfinite(nul[m]) for m in methodes], axis=0) & np.isfinite(dreg_n)
        nul = {m: v[ok] for m, v in nul.items()}; art_n = art_n[ok]; dreg_n = dreg_n[ok]
        dreg = abs(np.nanmean(reg[A]) - np.nanmean(reg[B]))
        mu = {m: nul[m].mean() for m in methodes}; sd = {m: nul[m].std() for m in methodes}
        zo = {m: (obs[m] - mu[m]) / sd[m] for m in methodes}
        zn = np.max([(nul[m] - mu[m]) / sd[m] for m in methodes], axis=0)
        zmax = max(zo.values())
        # chaque artiste témoin pèse 1 au total
        w = 1.0 / pd.Series(art_n).map(pd.Series(art_n).value_counts()).values
        p_w = lambda exc: (w * exc).sum() / w.sum()
        proche = np.abs(dreg_n - dreg) <= np.quantile(np.abs(dreg_n - dreg), 0.5)
        lignes.append({
            "corpus": corpus, "artiste": art, "phase_a": pa, "phase_b": pb,
            "effet": obs[PRINCIPALE], **{f"z_{m}": zo[m] for m in methodes},
            "mesure_qui_porte_maxT": max(zo, key=zo.get),
            "p_principale": (1 + (nul[PRINCIPALE] >= obs[PRINCIPALE]).sum()) / (1 + len(zn)),
            "p_maxT": (1 + (zn >= zmax).sum()) / (1 + len(zn)),
            "p_principale_poids_artiste": p_w(nul[PRINCIPALE] >= obs[PRINCIPALE]),
            "p_maxT_poids_artiste": p_w(zn >= zmax),
            "n_placebos": len(zn), "n_artistes_placebos": len(set(art_n)),
            "ecart_registre": dreg, "ecart_registre_placebos_median": float(np.median(dreg_n)),
            "p_principale_registre_apparie": (1 + (nul[PRINCIPALE][proche] >= obs[PRINCIPALE]).sum()) / (1 + proche.sum()),
            "p_maxT_registre_apparie": (1 + (zn[proche] >= zmax).sum()) / (1 + proche.sum())})
        c = pd.DataFrame(nul).corr(method="spearman")
        cors.append(c.where(np.triu(np.ones(c.shape, bool), 1)).stack().rename(f"{art}: {pa} → {pb}"))
        print(lignes[-1]["artiste"], lignes[-1]["phase_b"], {k: round(v, 3) for k, v in lignes[-1].items()
                                                              if k.startswith("p_")}, flush=True)
    r = pd.DataFrame(lignes)
    for c in ["p_maxT", "p_maxT_poids_artiste", "p_maxT_registre_apparie"]:
        r[c.replace("p_", "p_holm_", 1)] = N.holm(r[c])
    cor = pd.concat(cors, axis=1)
    cor["mediane"] = cor.median(axis=1); cor["min"] = cor.min(axis=1); cor["max"] = cor.max(axis=1)
    return r, cor


# ------------------------------------------------------------------ pseudo-hétéronymie
def themes(d, rng):
    """Deux groupes thématiques de chansons par témoin (k-moyennes sur les mots pleins, tf-idf)."""
    from sklearn.cluster import KMeans
    from sklearn.feature_extraction.text import TfidfVectorizer
    vides = set(P.MOTS_OUTILS["en"])
    out = pd.Series(index=d.index, dtype=object)
    for art, g in d[~d.cas].groupby("artist"):
        tv = TfidfVectorizer(token_pattern=r"(?u)\b[a-z][a-z']+\b", stop_words=list(vides | {"yeah", "uh", "oh", "la",
                             "na", "ya", "yo", "huh", "hey", "ay", "ooh", "nigga", "niggas"}),
                             min_df=3, max_df=0.5, sublinear_tf=True)
        try:
            X = tv.fit_transform(g.text.str.lower())
        except ValueError:
            continue
        lab = KMeans(N_THEMES, n_init=10, random_state=int(rng.integers(1e9))).fit_predict(X)
        out[g.index] = [f"thème {k}" for k in lab]
    return out


def pseudo(d, rng):
    lignes = []
    d = d.copy()
    reg_song = pd.Series(np.nan, index=d.index)
    for art, g in d[~d.cas].groupby("artist"):
        s = g.rep.rank(pct=True) - g.mots_ligne.rank(pct=True)
        reg_song[g.index] = np.where(s > s.median(), "chanté", "rappé")
    for nom, etiquette in [("thème", themes(d, rng)), ("registre", reg_song)]:
        dd = d.copy()
        t = ~dd.cas & etiquette.reindex(dd.index).notna()
        dd = dd[dd.cas | t].copy()
        dd.loc[t[t].index, "phase"] = etiquette[t[t].index]
        b = P.blocs(dd)
        y = b.annee.values.astype(float)
        reps = P.representations(b)
        para = N.parametres(reps, b)
        rp, pr = reps[PRINCIPALE], para[PRINCIPALE]
        # référence : Deltron 3030 recalculé dans le même espace
        ia = b.index[(b.artist == "Del") & (b.phase == "Del the Funky Homosapien")].values
        ib = b.index[(b.artist == "Del") & (b.phase == "Deltron 3030")].values
        A, B = map(np.array, R.choisir_local(ia, ib, y, "simultane"))
        e_del = N.effet_ab(rp, y, A, B, pr["lin"], N.lin, pr["s"])
        for art, g in b[~b.cas].groupby("artist"):
            ph = g.phase.value_counts()
            if len(ph) < 2 or ph.min() < 3:
                continue
            petit, grand = ph.index[-1], ph.index[0]
            A, B = map(np.array, R.choisir_local(g.index[g.phase == grand].values, g.index[g.phase == petit].values,
                                                 y, "simultane"))
            lignes.append({"decoupage": nom, "artiste": art, "n_blocs_a": len(A), "n_blocs_b": len(B),
                           "effet": N.effet_ab(rp, y, A, B, pr["lin"], N.lin, pr["s"]), "effet_deltron_meme_espace": e_del})
        print(nom, "Deltron dans cet espace :", round(e_del, 3), flush=True)
    r = pd.DataFrame(lignes)
    return r


# ------------------------------------------------------------------ Deltron en détail
def deltron(b, reps, para, y):
    rp, pr = reps[PRINCIPALE], para[PRINCIPALE]
    eff = lambda A, B: N.effet_ab(rp, y, np.array(A), np.array(B), pr["lin"], N.lin, pr["s"])
    del_ = b[(b.artist == "Del") & (b.phase == "Del the Funky Homosapien")]
    dtr = b[(b.artist == "Del") & (b.phase == "Deltron 3030")]
    d1 = dtr.index[dtr.annee < 2005].values; d2 = dtr.index[dtr.annee >= 2005].values
    proches = lambda idx, c: sorted(idx, key=lambda i: abs(y[i] - c))[:R.K]
    l = []
    for nom, A, B in [
        ("Deltron 2000 → Deltron 2013 (même persona, 13 ans)", d1, d2),
        ("Del autour de 2000 → Deltron 2000", proches(del_.index, 2000), d1),
        ("Del autour de 2013 → Deltron 2013", proches(del_.index, 2013), d2),
        ("Del avant 1998 → Del après 2005 (même nom)", del_.index[del_.annee < 1998], del_.index[del_.annee > 2005][:R.K]),
    ]:
        l.append({"comparaison": nom, "n_blocs_a": len(A), "n_blocs_b": len(B), "effet": eff(A, B) if len(A) and len(B) else np.nan})
    # attribution : chaque bloc de Deltron, rang de Del parmi tous les artistes (distance moyenne aux
    # blocs de l'artiste les plus proches dans le temps ; Deltron lui-même exclu de la référence)
    cand = {a: g.index.values for a, g in b[~b.cas].groupby("artist")}
    cand["Del (sous son nom)"] = del_.index.values
    att = []
    for i in dtr.index:
        sc = {}
        for a, ix in cand.items():
            ix = np.array(proches(ix, y[i]))
            sc[a] = float(P.distance(rp, [i], ix).mean() - pr["lin"] * np.abs(y[ix] - y[i]).mean())
        s = pd.Series(sc).sort_values()
        att.append({"bloc_deltron_annee": y[i], "rang_del": int((s < sc["Del (sous son nom)"]).sum()) + 1,
                    "n_candidats": len(s), "premier": s.index[0]})
    return pd.DataFrame(l), pd.DataFrame(att)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--corpus", choices=["fr", "en"], default="en")
    corpus = ap.parse_args().corpus
    rng = np.random.default_rng(GRAINE)
    d = charger(corpus)
    b = blocs_avec_registre(d)
    y = b.annee.values.astype(float)
    reps = P.representations(b)
    para = N.parametres(reps, b)
    out = ICI / "resultats" / corpus
    r, cor = audit(corpus, b, reps, para, y, rng)
    r.to_csv(out / "10_audit_inference.csv", index=False)
    cor.to_csv(out / "10_correlations_mesures.csv")
    pd.set_option("display.width", 250)
    print(r[["artiste", "phase_b", "effet", "mesure_qui_porte_maxT", "p_maxT", "p_maxT_poids_artiste",
             "p_maxT_registre_apparie", "p_holm_maxT_poids_artiste", "p_holm_maxT_registre_apparie"]].round(3).to_string())
    print(cor[["mediane", "min", "max"]].round(2))
    if corpus == "en":
        dl, att = deltron(b, reps, para, y)
        dl.to_csv(out / "12_deltron_detail.csv", index=False); att.to_csv(out / "12_deltron_attribution.csv", index=False)
        print(dl.round(3).to_string()); print(att.to_string())
        if P.MODE_COMPTES:
            print("pseudo-hétéronymie : demande les chansons séparément, non disponible en mode caractéristiques")
            return
        ps = pseudo(d, rng)
        ps.to_csv(out / "11_pseudo_heteronymes.csv", index=False)
        print(ps.groupby("decoupage").effet.describe(percentiles=[.5, .9, .95, .99]).round(3))
        for k, g in ps.groupby("decoupage"):
            print(k, "part ≥ Deltron :", (g.effet >= g.effet_deltron_meme_espace).mean().round(3), "sur", len(g))


if __name__ == "__main__":
    main()
