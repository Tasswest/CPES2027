"""Analyse de robustesse demandée par la relecture du 3 décembre 2026.

    python3 Heteronymes/robustesse.py --corpus fr     (et fr2, en)

Répond à cinq critiques :
1. Multiplicité : une mesure principale (mots outils sans pronoms) ; valeur p
   corrigée pour les 4 mesures par max-T (préserve leur corrélation) ; correction
   de Holm sur les comparaisons.
2. Placebos non appariés : chaque cas est comparé à des placebos qui reproduisent
   SA structure : même nombre de blocs de part et d'autre, écart temporel voisin
   (changement successif) ou répartition aléatoire dans une même fenêtre de
   carrière (hétéronyme simultané). Des milliers de fenêtres prises chez les témoins.
3. Dépendance des paires : l'unité d'inférence est la comparaison entière (une
   statistique par fenêtre) ; intervalles de confiance par bootstrap des blocs
   à l'intérieur de chaque phase.
4. Dérive : statistique locale (au plus K blocs de chaque côté, les plus proches de
   la transition), et quatre spécifications de la dérive : linéaire commune,
   logarithmique, pente propre à l'artiste, aucune correction.
5. Absence d'effet : test d'équivalence (IC à 90 % contenu dans [-0,5 ; 0,5],
   soit moins de la moitié de la distance entre deux artistes).

Statistique (pour des ensembles de blocs A et B, distance d, années y, échelle s) :
    base  = moyenne_{paires (i,j) intra-A ou intra-B} [ d_ij - b·f(|y_i - y_j|) ]
    effet = moyenne_{i∈A, j∈B} [ d_ij - base - b·f(|y_i - y_j|) ] / s
où b est la pente de dérive, f(g) = g (ou log(1+g)), et s = distance entre
artistes contemporains - distance typique au sein d'un artiste (échelle 0-1).
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
import pilote as P  # noqa: E402

K = 6                     # blocs au plus de chaque côté de la transition
MAX_NUL = 4000            # fenêtres placebo par comparaison
TIRAGES_SIMULTANE = 4     # répartitions aléatoires par fenêtre (hétéronymes)
N_BOOT = 2000
DELTA = 0.5               # marge d'équivalence sur l'échelle 0-1
PRINCIPALE = "burrows_outils_sans_pronoms"
GRAINE = 20261203

# (artiste, phase_a, phase_b, mode, type)
COMPARAISONS = {
    "fr": [("Gims", "Maître Gims", "Gims", "successif", 1),
           ("Dinos", "Dinos Punchlinovic", "Dinos", "successif", 1),
           ("Ateyaba", "Joke", "Ateyaba", "successif", 2),
           ("Disiz", "Disiz la Peste", "Peter Punk", "successif", 2),
           ("Disiz", "Peter Punk", "Disiz", "successif", 2)],
    "en": [("Snoop Dogg", "Snoop Doggy Dogg", "Snoop Dogg", "successif", 1),
           ("Kendrick Lamar", "K.Dot", "Kendrick Lamar", "successif", 1),
           ("Common", "Common Sense", "Common", "successif", 1),
           ("Machine Gun Kelly", "Machine Gun Kelly", "mgk", "successif", 2),
           ("Snoop Dogg", "Snoop Dogg", "Snoop Lion", "successif", 2),
           ("Snoop Dogg", "Snoop Lion", "Snoop Dogg (retour)", "successif", 2),
           ("Kid Cudi", "Kid Cudi", "WZRD", "simultane", 2),
           ("MF DOOM", "MF DOOM", "Viktor Vaughn", "simultane", 3),
           ("RZA", "RZA", "Bobby Digital", "simultane", 3),
           ("Kool Keith", "Kool Keith", "Dr. Dooom", "simultane", 3),
           ("Kool Keith", "Kool Keith", "Dr. Octagon", "simultane", 3),
           ("Mac Miller", "Mac Miller", "Delusional Thomas", "simultane", 3),
           ("Del", "Del the Funky Homosapien", "Deltron 3030", "simultane", 3)],
}
COMPARAISONS["fr2"] = COMPARAISONS["fr"]


def effet_ab(D, y, A, B, b, f, s):
    A = np.asarray(A); B = np.asarray(B)
    intra = []
    for G in (A, B):
        if len(G) > 1:
            i, j = np.triu_indices(len(G), 1)
            gi, gj = G[i], G[j]
            ok = gi != gj                                  # doublons du bootstrap exclus
            intra.append(D[gi[ok], gj[ok]] - b * f(np.abs(y[gi[ok]] - y[gj[ok]])))
    if not intra or sum(len(x) for x in intra) == 0:
        return np.nan
    base = np.concatenate(intra).mean()
    X = D[np.ix_(A, B)] - base - b * f(np.abs(y[A][:, None] - y[B][None, :]))
    return X.mean() / s


def choisir_local(blocs_a, blocs_b, y, mode):
    """Au plus K blocs par côté, les plus proches de la transition (ou du persona)."""
    a = sorted(blocs_a, key=lambda i: y[i]); bb = sorted(blocs_b, key=lambda i: y[i])
    if mode == "successif":
        return a[-K:], bb[:K]
    if len(bb) > K:
        bb = [bb[int(round(k))] for k in np.linspace(0, len(bb) - 1, K)]
    centre = np.mean(y[bb])
    a = sorted(a, key=lambda i: (abs(y[i] - centre), i))[:K]
    return sorted(a, key=lambda i: y[i]), bb


def pente_fe(p, f):
    g = p.groupby("artist")
    x = f(p.ecart.values); xs = pd.Series(x, index=p.index)
    x = xs - xs.groupby(p.artist).transform("mean"); yv = p.d - g.d.transform("mean")
    return float((x * yv).sum() / (x * x).sum())


def fenetres_nulles(temoins, y, na, nb, mode, ecart_cas, rng):
    """Fenêtres prises chez les témoins, avec la même structure que le cas."""
    out = []
    for idx in temoins:
        n = len(idx)
        for s0 in range(0, n - na - nb + 1):
            w = idx[s0:s0 + na + nb]
            if mode == "successif":
                A, B = w[:na], w[na:]
                g = np.abs(y[A][:, None] - y[B][None, :]).mean()
                if abs(g - ecart_cas) <= max(1.5, 0.5 * ecart_cas):
                    out.append((A, B))
            else:
                for _ in range(TIRAGES_SIMULTANE):
                    perm = rng.permutation(w)
                    out.append((np.sort(perm[nb:]), np.sort(perm[:nb])))
    if len(out) > MAX_NUL:
        sel = rng.choice(len(out), MAX_NUL, replace=False)
        out = [out[i] for i in sel]
    return out


def holm(p):
    p = np.asarray(p, float); o = np.argsort(p); m = len(p)
    adj = np.empty(m); cur = 0
    for r, i in enumerate(o):
        cur = max(cur, (m - r) * p[i]); adj[i] = min(1, cur)
    return adj


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--corpus", choices=["fr", "fr2", "en"], default="fr")
    corpus = ap.parse_args().corpus
    P.LANGUE = "en" if corpus == "en" else "fr"
    if corpus == "en":
        P.CAS = pd.read_csv(ICI / "cas_en.csv", comment="#"); d = P.preparer_en(P.charger_en())
    else:
        P.CAS = pd.read_csv(ICI / "cas.csv", comment="#"); d = P.preparer(P.charger_fr(corpus))
    b = P.blocs(d)
    y = b.annee.values.astype(float)
    Ds = P.distances(b)
    methodes = list(Ds)
    rng = np.random.default_rng(GRAINE)
    temoins = [np.array(sorted(g.index, key=lambda i: y[i])) for _, g in b[~b.cas].groupby("artist")]
    lin, logf = (lambda g: g), np.log1p

    # dérive et échelle par mesure, estimées sur les témoins (toute leur carrière)
    para = {}
    for m, D in Ds.items():
        p_t = P.paires_intra(b, D, ~b.cas)
        bl = pente_fe(p_t, lin); bg = pente_fe(p_t, logf)
        s = P.reference_inter(b, D) - P.base_meme_artiste(p_t, bl)
        para[m] = {"lin": bl, "log": bg, "s": s}

    lignes, nuls_export = [], []
    for (art, pa, pb, mode, typ) in COMPARAISONS[corpus]:
        ia = b.index[(b.artist == art) & (b.phase == pa)].values
        ib = b.index[(b.artist == art) & (b.phase == pb)].values
        if len(ia) == 0 or len(ib) == 0:
            continue
        A, B = choisir_local(ia, ib, y, mode)
        A, B = np.array(A), np.array(B)
        ecart = np.abs(y[A][:, None] - y[B][None, :]).mean()
        nuls = fenetres_nulles(temoins, y, len(A), len(B), mode, ecart, rng)
        obs = {m: effet_ab(Ds[m], y, A, B, para[m]["lin"], lin, para[m]["s"]) for m in methodes}
        nul = {m: np.array([effet_ab(Ds[m], y, a_, b_, para[m]["lin"], lin, para[m]["s"]) for a_, b_ in nuls])
               for m in methodes}
        ok = np.all([np.isfinite(nul[m]) for m in methodes], axis=0)
        nul = {m: v[ok] for m, v in nul.items()}
        N = int(ok.sum())
        # max-T sur les 4 mesures : z par rapport à la distribution nulle de chaque mesure
        mu = {m: nul[m].mean() for m in methodes}; sd = {m: nul[m].std() for m in methodes}
        zmax_nul = np.max([(nul[m] - mu[m]) / sd[m] for m in methodes], axis=0)
        zmax_obs = max((obs[m] - mu[m]) / sd[m] for m in methodes)
        p_maxT = (1 + (zmax_nul >= zmax_obs).sum()) / (1 + N)
        p_prin = (1 + (nul[PRINCIPALE] >= obs[PRINCIPALE]).sum()) / (1 + N)
        # bootstrap des blocs à l'intérieur de chaque phase (mesure principale)
        D = Ds[PRINCIPALE]; pr = para[PRINCIPALE]
        boots = np.array([effet_ab(D, y, rng.choice(A, len(A)), rng.choice(B, len(B)), pr["lin"], lin, pr["s"])
                          for _ in range(N_BOOT)])
        boots = boots[np.isfinite(boots)]
        # avec moins de 3 blocs dans une phase, le bootstrap ignore l'incertitude de cette
        # phase : pas d'intervalle (la valeur p des placebos appariés reste valable)
        q = (np.quantile(boots, [0.025, 0.05, 0.95, 0.975]) if min(len(A), len(B)) >= 3
             else np.full(4, np.nan))
        # variantes de dérive
        p_art = P.paires_intra(b, D, b.artist == art)          # pente propre : paires intra-phase de l'artiste
        p_art = p_art[p_art.phase_a == p_art.phase_b]
        if len(p_art) >= 15 and p_art.ecart.std() > 0:
            p_art = p_art.assign(artist=p_art.phase_a)            # une pente, intercept par phase
            b_art = pente_fe(p_art, lin)
        else:
            b_art = pr["lin"]
        variantes = {"derive_lineaire": obs[PRINCIPALE],
                     "derive_log": effet_ab(D, y, A, B, pr["log"], logf, pr["s"]),
                     "derive_propre_artiste": effet_ab(D, y, A, B, b_art, lin, pr["s"]),
                     "sans_correction": effet_ab(D, y, A, B, 0.0, lin, pr["s"])}
        lignes.append({"corpus": corpus, "artiste": art, "phase_a": pa, "phase_b": pb, "mode": mode, "type": typ,
                       "n_blocs_a": len(A), "n_blocs_b": len(B), "ecart_annees": round(ecart, 2),
                       "n_placebos": N, "effet": obs[PRINCIPALE], "ic95_bas": q[0], "ic95_haut": q[3],
                       "ic90_bas": q[1], "ic90_haut": q[2], "p_principale": p_prin, "p_maxT": p_maxT,
                       **{f"effet_{m}": obs[m] for m in methodes if m != PRINCIPALE},
                       **variantes, "pente_artiste": b_art})
        nuls_export.append(pd.DataFrame({"comparaison": f"{art}: {pa} → {pb}", **{m: nul[m] for m in methodes}}))
        print(f"{art}: {pa} → {pb}  ({len(A)}/{len(B)} blocs, {N} placebos)  effet {obs[PRINCIPALE]:.2f} "
              f"[{q[0]:.2f} ; {q[3]:.2f}]  p = {p_prin:.4f}  p_maxT = {p_maxT:.4f}", flush=True)

    r = pd.DataFrame(lignes)
    r["p_holm_principale"] = holm(r.p_principale)
    r["p_holm_maxT"] = holm(r.p_maxT)
    un_bloc = (r.n_blocs_a < 2) | (r.n_blocs_b < 2)
    r["phase_a_un_bloc"] = un_bloc
    r["verdict"] = np.select(
        [r.p_holm_maxT < 0.05, (r.ic90_bas > -DELTA) & (r.ic90_haut < DELTA)],
        ["écart détecté (corrigé)", "équivalent (|effet| < 0,5)"], "indéterminé")
    out = ICI / "resultats" / corpus
    r.to_csv(out / "09_robustesse.csv", index=False)
    pd.concat(nuls_export).to_csv(out / "09_placebos_apparies.csv.gz", index=False)
    pd.set_option("display.width", 250)
    print(r[["artiste", "phase_b", "n_blocs_a", "n_blocs_b", "effet", "ic95_bas", "ic95_haut", "p_principale",
             "p_maxT", "p_holm_maxT", "derive_log", "derive_propre_artiste", "sans_correction", "verdict"]]
          .round(3).to_string(index=False))


if __name__ == "__main__":
    main()
