"""Ziak / web7 : validations demandées par la troisième relecture (3 décembre 2026).

    python3 Heteronymes/ziak_validation.py

Complète ziak_web7.py (mêmes données, même statistique, mesure principale) :
1. Validation séparée par artiste : les témoins sont coupés en deux moitiés
   disjointes ; la dérive et l'échelle sont réestimées sur la moitié
   d'apprentissage seulement, les densités aussi ; le rapport de vraisemblance
   est évalué sur des paires formées uniquement d'artistes de l'autre moitié.
2. Incertitude du rapport de vraisemblance de web7 : bootstrap par artiste
   (on tire des artistes, pas des paires), et version où chaque artiste pèse 1.
3. Choix des blocs de Ziak : la comparaison principale utilise 6 blocs sur 18,
   régulièrement espacés dans le temps (règle des hétéronymes simultanés de
   robustesse.py). On refait le calcul pour des sous-ensembles de 6 blocs tirés
   au hasard, et avec les 18 blocs.
4. Hypothèse H3 (plume commune transformée) : où se placent les changements de
   nom connus du même corpus, calculés dans le même espace.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import gaussian_kde

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI)); sys.path.insert(0, str(ICI.parent))
import pilote as P  # noqa: E402
import noyau as N  # noqa: E402
import ziak_web7 as Z  # noqa: E402

GRAINE = 20261206
M = "burrows_outils_sans_pronoms"
N_SPLITS = 20
N_BOOT_ART = 1000
N_SOUS = 500
OUT = Z.OUT


def lr(s_, d_, x, ws=None, wd=None):
    return float(gaussian_kde(s_, weights=ws)(x)[0] / gaussian_kde(d_, weights=wd)(x)[0])


def main():
    rng = np.random.default_rng(GRAINE)
    d, _ = Z.charger()
    b = P.blocs(d)
    y = b.annee.values.astype(float)
    reps = P.representations(b)
    para = N.parametres(reps, b)
    rp = reps[M]

    def eff(A, B, pa=None):
        pa = pa or para[M]
        return N.effet_ab(rp, y, A, B, pa["lin"], N.lin, pa["s"])

    ziak = b.index[b.artist == "Ziak"].values
    B6 = Z.etales(ziak, y)
    w_av = b.index[(b.artist == "web7") & (b.phase == "web7 avant 2020")].values
    A_w7 = Z.plus_proches(w_av, y, 2019.5)
    obs = eff(A_w7, B6)
    print("effet web7–Ziak (6 blocs) :", round(obs, 3), "blocs de Ziak retenus :", sorted(np.round(y[B6], 1)), flush=True)

    # ---------- paires de calibration, avec les artistes
    temoins = {a: g.index.values for a, g in b[~b.cas].groupby("artist") if len(g) >= 3}
    noms = list(temoins)
    ordonnes = [np.array(sorted(temoins[a], key=lambda i: y[i])) for a in noms]
    na, nb = len(A_w7), len(B6)
    ecart_obs = np.abs(y[A_w7][:, None] - y[B6][None, :]).mean()
    tol = max(1.5, 0.5 * ecart_obs)
    meme = []
    for k, idx in enumerate(ordonnes):
        for s0 in range(0, len(idx) - na - nb + 1):
            A, B = idx[s0:s0 + na], idx[s0 + na:s0 + na + nb]
            if abs(np.abs(y[A][:, None] - y[B][None, :]).mean() - ecart_obs) <= tol:
                meme.append((A, B, k, k))
    fen_a = [(k, idx[s0:s0 + na]) for k, idx in enumerate(ordonnes) for s0 in range(0, len(idx) - na + 1)]
    fen_b = [(k, idx[s0:s0 + nb]) for k, idx in enumerate(ordonnes) for s0 in range(0, len(idx) - nb + 1)
             if y[idx[s0:s0 + nb]].min() >= 2018]
    diff, essais = [], 0
    while len(diff) < Z.N_CALIB and essais < 200 * Z.N_CALIB:
        essais += 1
        ka, A = fen_a[rng.integers(len(fen_a))]; kb, B = fen_b[rng.integers(len(fen_b))]
        if ka != kb and abs(np.abs(y[A][:, None] - y[B][None, :]).mean() - ecart_obs) <= tol:
            diff.append((A, B, ka, kb))
    if len(meme) > Z.N_CALIB:
        meme = [meme[i] for i in rng.choice(len(meme), Z.N_CALIB, replace=False)]
    km = np.array([p[2] for p in meme]); kd = np.array([(p[2], p[3]) for p in diff])
    em = np.array([eff(p[0], p[1]) for p in meme]); ed = np.array([eff(p[0], p[1]) for p in diff])
    print(f"{len(meme)} paires même auteur ({len(set(km))} artistes), {len(diff)} paires auteurs différents "
          f"({len(set(kd.ravel()))} artistes)", flush=True)

    # ---------- 2. incertitude du rapport de vraisemblance (artistes tirés, pas paires)
    cm = pd.Series(km).map(pd.Series(km).value_counts()).values
    ws = 1.0 / cm
    lr_pairs = lr(em, ed, obs)
    lr_poids = lr(em, ed, obs, ws=ws)
    boots = []
    for _ in range(N_BOOT_ART):
        tir = rng.integers(len(noms), size=len(noms))
        mult = np.bincount(tir, minlength=len(noms)).astype(float)
        w_s = mult[km]; w_d = mult[kd[:, 0]] * mult[kd[:, 1]]
        if (w_s > 0).sum() < 10 or (w_d > 0).sum() < 10:
            continue
        boots.append(lr(em[w_s > 0], ed[w_d > 0], obs, ws=w_s[w_s > 0], wd=w_d[w_d > 0]))
    boots = np.array(boots)
    incert = {"lr_paires": lr_pairs, "lr_chaque_artiste_pese_1": lr_poids,
              "lr_boot_artistes_q05": float(np.quantile(boots, .05)), "lr_boot_artistes_mediane": float(np.median(boots)),
              "lr_boot_artistes_q95": float(np.quantile(boots, .95)), "part_boot_lr_inf_1": float((boots < 1).mean()),
              "n_artistes_meme_auteur": len(set(km)), "n_paires_meme_auteur": len(km),
              "percentile_meme_auteur_poids_artiste": float((ws * (em <= obs)).sum() / ws.sum())}
    pd.Series(incert).to_csv(OUT / "08_incertitude_rapport.csv")
    print(pd.Series(incert).round(3), flush=True)

    # ---------- 1. validation séparée par artiste
    lignes = []
    for s in range(N_SPLITS):
        perm = rng.permutation(len(noms)); app = set(perm[: len(noms) // 2])
        b2 = b.copy(); b2["cas"] = b.cas | ~b.artist.isin([noms[k] for k in app])
        pa = N.parametres({M: rp}, b2)[M]
        tr_m = np.array([k in app for k in km]); tr_d = np.array([(a in app) and (c in app) for a, c in kd])
        te_m = ~tr_m; te_d = np.array([(a not in app) and (c not in app) for a, c in kd])
        e_m = np.array([eff(meme[i][0], meme[i][1], pa) for i in range(len(meme))])
        e_d = np.array([eff(diff[i][0], diff[i][1], pa) if tr_d[i] or te_d[i] else np.nan for i in range(len(diff))])
        fs, fd = gaussian_kde(e_m[tr_m]), gaussian_kde(e_d[tr_d])
        r_m = fs(e_m[te_m]) / fd(e_m[te_m]); r_d = fs(e_d[te_d]) / fd(e_d[te_d])
        o = eff(A_w7, B6, pa)
        lignes.append({"decoupage": s, "n_test_meme": int(te_m.sum()), "n_test_diff": int(te_d.sum()),
                       "auc_test": float((e_m[te_m][:, None] < e_d[te_d][None, :]).mean()),
                       "meme_auteur_LR_sup_1": float((r_m > 1).mean()), "auteurs_diff_LR_sup_1": float((r_d > 1).mean()),
                       "effet_web7": o, "LR_web7": float(fs(o)[0] / fd(o)[0])})
        print(lignes[-1], flush=True)
    v = pd.DataFrame(lignes); v.to_csv(OUT / "09_validation_par_artiste.csv", index=False)
    print(v.describe().round(3), flush=True)

    # ---------- 3. choix des blocs de Ziak
    galerie = {}
    for a, ix in temoins.items():
        rec = [i for i in ix if y[i] >= Z.ANNEE_GALERIE]
        if len(rec) >= 3:
            galerie[a] = Z.plus_proches(rec, y, y[B6].mean())
    galerie["web7"] = A_w7
    sous = []
    for t in range(N_SOUS + 1):
        Bs = B6 if t == 0 else np.sort(rng.choice(ziak, 6, replace=False))
        sc = {a: eff(A, Bs) for a, A in galerie.items()}
        e = sc["web7"]
        sous.append({"tirage": t, "blocs": " ".join(f"{v:.1f}" for v in np.sort(y[Bs])), "effet_web7": e,
                     "rang_web7": 1 + sum(v < e for v in sc.values()), "n_candidats": len(sc),
                     "percentile_meme_auteur": float((em <= e).mean()), "LR": lr(em, ed, e)})
    sc = {a: eff(A, ziak) for a, A in galerie.items()}
    sous.append({"tirage": "18 blocs", "blocs": "tous", "effet_web7": sc["web7"],
                 "rang_web7": 1 + sum(v < sc["web7"] for v in sc.values()), "n_candidats": len(sc),
                 "percentile_meme_auteur": np.nan, "LR": np.nan})
    so = pd.DataFrame(sous); so.to_csv(OUT / "10_sous_ensembles_ziak.csv", index=False)
    al = so[so.tirage.apply(lambda t: isinstance(t, (int, np.integer)) and t > 0)]
    print(so.head(1).to_string(), "\n", so.tail(1).to_string(), flush=True)
    print(al[["effet_web7", "rang_web7", "percentile_meme_auteur", "LR"]].describe(percentiles=[.05, .5, .95]).round(3))
    print("part des tirages avec LR > 1 :", (al.LR > 1).mean(), " web7 dans les 5 premiers :", (al.rang_web7 <= 5).mean())

    # ---------- 4. H3 : changements de nom connus, même espace
    h3 = []
    for art, pa_, pb_ in Z.CONTROLES_POSITIFS:
        ia = b.index[(b.artist == art) & (b.phase == pa_)].values; ib = b.index[(b.artist == art) & (b.phase == pb_)].values
        A = np.array(sorted(ia, key=lambda i: y[i])[-na:]); B = np.array(sorted(ib, key=lambda i: y[i])[:nb])
        e = eff(A, B)
        h3.append({"changement": f"{pa_} → {pb_}", "effet": e, "percentile_meme_auteur": float((em <= e).mean()),
                   "LR": lr(em, ed, e), "ecart_annees": float(np.abs(y[A][:, None] - y[B][None, :]).mean())})
    h3.append({"changement": "web7 → Ziak (observé)", "effet": obs, "percentile_meme_auteur": float((em <= obs).mean()),
               "LR": lr_pairs, "ecart_annees": ecart_obs})
    h = pd.DataFrame(h3); h.to_csv(OUT / "11_reperes_H3.csv", index=False)
    print(h.round(3).to_string(), flush=True)


if __name__ == "__main__":
    main()
