"""Briques communes aux analyses confirmatoires (robustesse.py, ziak_web7.py).

Les distances sont calculées à la demande à partir des profils standardisés
(pilote.representations), ce qui évite les matrices complètes et permet des
blocs plus courts. Mêmes définitions que pilote.py.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

import pilote as P

ECART_EPOQUE = P.ECART_EPOQUE


def lin(g):
    return g


logf = np.log1p


def intra_artiste(reps, b, m, masque):
    """Paires intra-artiste (artiste, phase_a, phase_b, écart, d) pour les blocs du masque."""
    y = b.annee.values; ph = b.phase.values
    lignes = []
    for art, idx in b[masque].groupby("artist").groups.items():
        idx = np.array(sorted(idx))
        if len(idx) < 2:
            continue
        D = P.distance(reps[m], idx, idx)
        i, j = np.triu_indices(len(idx), 1)
        lignes.append(pd.DataFrame({"artist": art, "phase_a": ph[idx[i]], "phase_b": ph[idx[j]],
                                    "ecart": np.abs(y[idx[i]] - y[idx[j]]), "d": D[i, j]}))
    return pd.concat(lignes, ignore_index=True)


def pente_fe(p, f=lin):
    x = pd.Series(f(p.ecart.values), index=p.index)
    x = x - x.groupby(p.artist).transform("mean")
    yv = p.d - p.d.groupby(p.artist).transform("mean")
    return float((x * yv).sum() / (x * x).sum())


def distance_inter(reps, b, m, taille=2000):
    """Médiane exacte des distances entre blocs d'artistes témoins différents, contemporains (± 2 ans)."""
    t = np.where(~b.cas.values)[0]
    A = b.artist.values[t]; Y = b.annee.values[t]
    vals = []
    for s0 in range(0, len(t), taille):
        I = t[s0:s0 + taille]
        D = P.distance(reps[m], I, t)
        ok = (A[s0:s0 + taille, None] != A[None, :]) & (np.abs(Y[s0:s0 + taille, None] - Y[None, :]) <= ECART_EPOQUE)
        ok &= np.arange(s0, s0 + len(I))[:, None] < np.arange(len(t))[None, :]       # chaque paire une fois
        vals.append(D[ok].astype(np.float32))
    return float(np.median(np.concatenate(vals)))


def parametres(reps, b):
    """Pente de dérive (linéaire, log) et échelle 0-1, par mesure, estimées sur les témoins."""
    para = {}
    for m in reps:
        p = intra_artiste(reps, b, m, ~b.cas)
        bl, bg = pente_fe(p, lin), pente_fe(p, logf)
        meme = float((p.d - bl * p.ecart).groupby(p.artist).mean().median())
        para[m] = {"lin": bl, "log": bg, "s": distance_inter(reps, b, m) - meme}
    return para


def effet_ab(rep, y, A, B, b, f, s, base_aussi=False):
    """Effet sur l'échelle 0-1 (voir robustesse.py) ; base = distance intra-phase corrigée."""
    A = np.asarray(A); B = np.asarray(B)
    intra = []
    for G in (A, B):
        if len(G) > 1:
            D = P.distance(rep, G, G)
            i, j = np.triu_indices(len(G), 1)
            ok = G[i] != G[j]                                  # doublons du bootstrap exclus
            intra.append(D[i[ok], j[ok]] - b * f(np.abs(y[G[i[ok]]] - y[G[j[ok]]])))
    if not intra or sum(len(x) for x in intra) == 0:
        return (np.nan, np.nan) if base_aussi else np.nan
    base = np.concatenate(intra).mean()
    X = P.distance(rep, A, B) - base - b * f(np.abs(y[A][:, None] - y[B][None, :]))
    e = X.mean() / s
    return (e, base) if base_aussi else e


def holm(p):
    p = np.asarray(p, float); o = np.argsort(p); m = len(p)
    adj = np.empty(m); cur = 0
    for r, i in enumerate(o):
        cur = max(cur, (m - r) * p[i]); adj[i] = min(1, cur)
    return adj
