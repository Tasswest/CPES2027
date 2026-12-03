"""Compare Cosine Delta, LUAR et CISR sur des paires de paroles françaises.

Extension indépendante de l'étude historique. Voir COMPARAISON_LUAR_CISR.md.
Les téléchargements sont explicites (--telecharger), jamais implicites au calcul.
"""
from __future__ import annotations

import argparse
import ast
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import hashlib
import importlib.metadata
import itertools
import json
import os
from pathlib import Path
import re
import time
import urllib.request

ROOT = Path(__file__).resolve().parent
CACHE = ROOT / "donnees/cache/comparaison_verification"
OUT = ROOT / "donnees/resultats/comparaison_verification"
MODELS = {
    "LUAR": ("rrivera1849/LUAR-CRUD", "8b36ce7f289ee91900a7dff0eaccf5cdca745ab1"),
    "CISR": ("AnnaWegmann/Style-Embedding", "d7d0f5ca829316a8f5695e49dfce80b86db5e76c"),
}
SEED = 20261118
WORDS = 128  # mots séparés par espaces ; aucun modèle ne doit tronquer ces extraits
DOCS = 6
os.environ.setdefault("HF_HOME", str(CACHE / "huggingface"))
os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")
os.environ.setdefault("OMP_NUM_THREADS", "1")


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n")


def model_dir(name):
    return CACHE / "modeles" / name / MODELS[name][1]


def download_models():
    """Récupère les seuls fichiers nécessaires, à des commits immuables."""
    common = ["config.json", "merges.txt", "vocab.json", "tokenizer.json",
              "tokenizer_config.json", "special_tokens_map.json", "README.md"]
    tasks = []
    for name, (repo, rev) in MODELS.items():
        files = common + (["model.safetensors", "config.py", "model.py", "backbone/config.json"]
                          if name == "LUAR" else ["pytorch_model.bin", "modules.json",
                                                 "sentence_bert_config.json", "1_Pooling/config.json"])
        for filename in files:
            path = model_dir(name) / filename
            tasks.append((f"https://huggingface.co/{repo}/resolve/{rev}/{filename}?download=true", path))

    def fetch(task):
        url, path = task
        if path.exists():
            return
        path.parent.mkdir(parents=True, exist_ok=True)
        partial = path.with_suffix(path.suffix + ".part")
        for attempt in range(3):
            try:
                with urllib.request.urlopen(url, timeout=120) as response, partial.open("wb") as f:
                    while chunk := response.read(1024 * 1024):
                        f.write(chunk)
                partial.replace(path)
                print("Téléchargé", path.relative_to(CACHE), path.stat().st_size, flush=True)
                return
            except Exception:
                partial.unlink(missing_ok=True)
                if attempt == 2:
                    raise
                time.sleep(2)

    with ThreadPoolExecutor(max_workers=4) as pool:
        list(pool.map(fetch, tasks))
    manifest = {str(p.relative_to(CACHE)): sha(p) for p in sorted((CACHE / "modeles").rglob("*"))
                if p.is_file()}
    write_json(CACHE / "modeles.json", manifest)


def cleaning_functions():
    """Réutilise exactement les fonctions de nettoyage du notebook courant."""
    nb = json.loads((ROOT / "ziak_stylometrie.ipynb").read_text())
    tree = ast.parse("".join(nb["cells"][8]["source"]))
    wanted = {"GENIUS_NOISE", "NON_LETTERS", "APOSTROPHES", "FORMES_ELIDEES",
              "NEGATION", "IL_Y_A", "J_COLLE", "normalise_ecriture", "clean_lyrics", "tokenize"}
    nodes = [n for n in tree.body if (isinstance(n, ast.FunctionDef) and n.name in wanted)
             or (isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id in wanted for t in n.targets))]
    ns = {"re": re, "NORMALISER": True}
    module = ast.Module(body=nodes, type_ignores=[])
    exec(compile(ast.fix_missing_locations(module), "nettoyage-notebook", "exec"), ns)
    return ns, ast.dump(module)


def prepare_data(tokenizers):
    import numpy as np
    import pandas as pd
    from ziak_integrite import GROUPES, norme

    funcs, cleaning_source = cleaning_functions()
    corpus = ROOT / "donnees/corpus_sans_feats.csv"
    df = pd.read_csv(corpus, usecols=["artist", "title", "lyrics", "year", "url"]).dropna(
        subset=["artist", "lyrics", "year"])
    df["text"] = df.lyrics.map(funcs["clean_lyrics"])
    df["n_tokens"] = df.text.map(lambda s: len(funcs["tokenize"](s)))
    df = df[df.n_tokens >= 100].copy()
    df["song_hash"] = df.text.map(lambda s: hashlib.sha256(s.encode()).hexdigest())
    df = df[df.groupby("song_hash").artist.transform("nunique") == 1]
    df = df.sort_values(["artist", "title", "url"], kind="stable").drop_duplicates(["artist", "song_hash"])
    excluded = {norme(x) for x in [*GROUPES, "Ziak", "Mikeysem", "web7"]}
    df = df[~df.artist.map(norme).isin(excluded)]
    totals = df.groupby("artist").n_tokens.sum()
    eligible = set(totals[totals >= 12000].index)
    df = df[df.artist.isin(eligible) & df.text.map(lambda s: len(s.split()) >= WORDS)].copy()

    # Un extrait par chanson, décalage déterministe : pas de refrains recopiés
    # entre plusieurs fragments d'une même chanson.
    rows = []
    for r in df.itertuples():
        words = r.text.split()
        offset = int(digest([SEED, r.artist, r.song_hash])[:16], 16) % (len(words) - WORDS + 1)
        text = " ".join(words[offset:offset + WORDS])
        rows.append({"artist": r.artist, "title": r.title, "url": r.url, "year": int(r.year),
                     "song_hash": r.song_hash, "offset": offset, "text": text,
                     "text_hash": hashlib.sha256(text.encode()).hexdigest()})
    windows = pd.DataFrame(rows)
    windows = windows[~windows.text_hash.duplicated(keep=False)]
    # Limite commune : aucune troncature propre à un modèle.
    for name, tokenizer in tokenizers.items():
        windows[f"tokens_{name}"] = [len(ids) for ids in tokenizer(windows.text.tolist(), truncation=False)["input_ids"]]
    n_before = len(windows)
    windows = windows[(windows.tokens_LUAR <= 512) & (windows.tokens_CISR <= 512)]
    artists = [a for a, g in windows.groupby("artist") if len(g) >= DOCS]
    artists.sort(key=lambda a: digest([SEED, a]))
    n = len(artists)
    if n < 60:
        raise RuntimeError(f"Seulement {n} artistes éligibles : contrôle insuffisant")
    splits = {a: "fond" if i < int(.3*n) else "calibration" if i < int(.65*n) else "evaluation"
              for i, a in enumerate(artists)}
    selected = []
    for artist in artists:
        g = windows[windows.artist == artist].copy()
        g["order"] = g.song_hash.map(lambda x: digest([SEED, artist, x]))
        g = g.sort_values("order").head(DOCS).drop(columns="order")
        g["usage"] = splits[artist]
        selected.append(g)
    docs = pd.concat(selected, ignore_index=True)
    docs["doc_id"] = np.arange(len(docs))
    if docs.url.isna().any() or docs.url.duplicated().any():
        raise ValueError("Chansons sans URL unique dans le benchmark")
    docs.drop(columns="text").to_csv(OUT / "documents.csv", index=False)
    return docs, {"source_sha256": sha(corpus), "nettoyage_sha256": digest(cleaning_source),
                  "registre_sha256": sha(ROOT / "ziak_integrite.py"), "seed": SEED,
                  "mots_par_extrait": WORDS, "chansons_par_artiste": DOCS,
                  "extraits_trop_longs_exclus": n_before - len(windows),
                  "artistes_par_usage": docs.groupby("usage").artist.nunique().to_dict()}


def make_pairs(docs):
    import numpy as np
    import pandas as pd

    rng = np.random.default_rng(SEED)
    rows = []
    for usage in ["calibration", "evaluation"]:
        part = docs[docs.usage == usage]
        groups = {a: g.doc_id.to_numpy() for a, g in part.groupby("artist")}
        seen = set()
        for artist, ids in groups.items():
            for i, j in itertools.combinations(ids, 2):
                rows.append((usage, artist, artist, i, j, 1))
            other_artists = [a for a in groups if a != artist]
            for _ in range(DOCS * (DOCS - 1) // 2):
                for attempt in range(10000):
                    other = str(rng.choice(other_artists))
                    i, j = int(rng.choice(ids)), int(rng.choice(groups[other]))
                    key = tuple(sorted((i, j)))
                    if key not in seen:
                        seen.add(key)
                        rows.append((usage, artist, other, i, j, 0))
                        break
                else:
                    raise RuntimeError("Impossible de construire une paire négative unique")
    pairs = pd.DataFrame(rows, columns=["usage", "artiste_ancrage", "artiste_comparaison", "i", "j", "meme_artiste"])
    pairs.to_csv(OUT / "paires.csv", index=False)
    return pairs


def unit_rows(vectors):
    import numpy as np

    norms = np.linalg.norm(vectors, axis=1, keepdims=True)
    if not np.isfinite(vectors).all() or np.any(norms <= 1e-12):
        raise ValueError("Représentations vides ou non finies")
    return vectors / norms


def character_vectors(docs):
    import numpy as np

    counts = [Counter(t[i:i+4] for i in range(len(t)-3)) for t in docs.text]
    bg = docs.usage.to_numpy() == "fond"
    total = Counter()
    for i in np.where(bg)[0]:
        total.update(counts[i])
    vocab = sorted(total, key=lambda x: (-total[x], x))[:3000]
    vectors = np.array([[c[k] for k in vocab] for c in counts], dtype=np.float64)
    # Comme make_docs du notebook : fréquences dans le vocabulaire retenu.
    totals = vectors.sum(axis=1, keepdims=True)
    if np.any(totals == 0):
        raise ValueError("Aucun 4-gramme connu dans un extrait")
    vectors /= totals
    mu, sd = vectors[bg].mean(axis=0), vectors[bg].std(axis=0)
    sd[sd < 1e-12] = 1
    write_json(OUT / "caracteres_parametres.json", {"vocab": vocab, "mu": mu.tolist(), "sd": sd.tolist()})
    return unit_rows((vectors - mu) / sd)


def mean_pooling_mps(self, token_embeddings, attention_mask):
    """Même moyenne masquée que LUAR, avec une conversion de type compatible MPS."""
    import torch

    mask = attention_mask.unsqueeze(-1).expand_as(token_embeddings).to(dtype=token_embeddings.dtype)
    return (token_embeddings * mask).sum(dim=1) / torch.clamp(mask.sum(dim=1), min=1e-9)


def neural_vectors(name, docs, tokenizer, device, provenance):
    import numpy as np
    import torch
    from transformers import AutoModel

    versions = {p: importlib.metadata.version(p) for p in ["torch", "transformers", "numpy", "einops"]}
    spec = {"documents": docs.text_hash.tolist(), "modele": MODELS[name],
            "fichiers": json.loads((CACHE / "modeles.json").read_text()), "versions": versions,
            "code": sha(__file__), "device": device, "donnees": json.loads(json.dumps(provenance))}
    key = digest(spec)
    path = CACHE / f"{name}_{key}.npz"
    meta_path = path.with_suffix(".json")
    if path.exists() and meta_path.exists():
        saved = json.loads(meta_path.read_text())
        if saved.get("specification") == json.loads(json.dumps(spec)) and saved.get("sha256") == sha(path):
            print(name, "embeddings en cache, empreinte vérifiée", flush=True)
            return np.load(path)["vectors"], {**spec, "embeddings": path.name, "embeddings_sha256": saved["sha256"]}
    # LUAR utilise le code local des auteurs, relu et figé au commit ci-dessus.
    model, info = AutoModel.from_pretrained(model_dir(name), local_files_only=True,
        trust_remote_code=(name == "LUAR"), output_loading_info=True)
    if info.get("missing_keys") or info.get("mismatched_keys"):
        raise RuntimeError(f"Poids incomplets {name} : {info}")
    if name == "LUAR" and device == "mps":
        # Le .type('torch.mps.FloatTensor') du code publié échoue sous Torch.
        # Vérifier d'abord l'équivalence CPU, puis adapter seulement la conversion.
        from types import MethodType
        test = torch.arange(2*5*model.hidden_size, dtype=torch.float32).reshape(2, 5, -1)/100
        mask = torch.tensor([[1, 1, 1, 0, 0], [1, 1, 0, 0, 0]])
        torch.testing.assert_close(model.mean_pooling(test, mask), mean_pooling_mps(model, test, mask),
                                   rtol=1e-6, atol=1e-6)
        model.mean_pooling = MethodType(mean_pooling_mps, model)
    model = model.to(device).eval()
    batches = []
    texts = docs.text.tolist()
    with torch.inference_mode():
        for start in range(0, len(texts), 16):
            batch = tokenizer(texts[start:start+16], padding="max_length", max_length=512,
                              truncation=False, return_tensors="pt")
            batch = {k: v.to(device) for k, v in batch.items() if k in ["input_ids", "attention_mask"]}
            if name == "LUAR":
                encoded = model(**{k: v.unsqueeze(1) for k, v in batch.items()})
            else:
                tokens = model(**batch).last_hidden_state
                mask = batch["attention_mask"].unsqueeze(-1)
                encoded = (tokens * mask).sum(dim=1) / mask.sum(dim=1).clamp(min=1)
            batches.append(encoded.cpu().numpy())
            if start % 160 == 0:
                print(name, min(start+16, len(texts)), "/", len(texts), flush=True)
    vectors = unit_rows(np.concatenate(batches).astype(np.float64))
    np.savez_compressed(path, vectors=vectors)
    cache_hash = sha(path)
    write_json(meta_path, {"specification": spec, "sha256": cache_hash})
    del model
    if device == "mps":
        torch.mps.empty_cache()
    return vectors, {**spec, "embeddings": path.name, "embeddings_sha256": cache_hash}


def log_density(train, scores):
    """KDE gaussienne + Silverman robuste, comme le code publié ; calcul log stable."""
    import numpy as np
    from scipy.special import logsumexp

    n = len(train)
    scale = min(np.std(train), (np.quantile(train, .75) - np.quantile(train, .25)) / 1.34)
    bandwidth = .9 * scale * n ** (-1 / 5)
    if not np.isfinite(bandwidth) or bandwidth <= 0:
        raise ValueError("Densité dégénérée : calibration impossible")
    output = []
    for chunk in np.array_split(scores, max(1, len(scores) // 256)):
        kernels = -.5 * ((chunk[:, None] - train[None, :]) / bandwidth) ** 2
        output.extend(logsumexp(kernels, axis=1) - np.log(n * bandwidth * np.sqrt(2*np.pi)))
    return np.array(output), float(bandwidth)


def auc_eer(labels, scores):
    import numpy as np
    from scipy.stats import rankdata

    positive = labels == 1
    n1, n0 = positive.sum(), (~positive).sum()
    auc = (rankdata(scores)[positive].sum() - n1*(n1+1)/2) / (n1*n0)
    order = np.argsort(-scores, kind="stable")
    s, y = scores[order], labels[order]
    ends = np.r_[np.flatnonzero(np.diff(s)), len(s)-1]
    tpr = np.r_[0, np.cumsum(y)[ends]/n1]
    fpr = np.r_[0, np.cumsum(1-y)[ends]/n0]
    diff = fpr - (1-tpr)
    k = int(np.flatnonzero(diff >= 0)[0])
    if k == 0:
        eer = float(fpr[0])
    else:
        w = -diff[k-1] / (diff[k] - diff[k-1])
        eer = float(fpr[k-1] + w*(fpr[k] - fpr[k-1]))
    return float(auc), eer


def score_method(name, vectors, pairs):
    import numpy as np

    scores = np.clip(1 - np.sum(vectors[pairs.i.to_numpy()] * vectors[pairs.j.to_numpy()], axis=1), 0, 2)
    calibration = pairs.usage.to_numpy() == "calibration"
    labels = pairs.meme_artiste.to_numpy()
    evaluation = ~calibration
    same = scores[calibration & (labels == 1)]
    different = scores[calibration & (labels == 0)]
    ln_same, bw_same = log_density(same, scores)
    ln_diff, bw_diff = log_density(different, scores)
    ln_lr = ln_same - ln_diff
    target = labels[evaluation]
    ll = ln_lr[evaluation]
    raw_auc, raw_eer = auc_eer(target, -scores[evaluation])
    lr_auc, lr_eer = auc_eer(target, ll)
    cllr = .5 * (np.logaddexp(0, -ll[target == 1]).mean() + np.logaddexp(0, ll[target == 0]).mean()) / np.log(2)
    result = {"methode": name, "artistes_evaluation": pairs.loc[evaluation, "artiste_ancrage"].nunique(),
              "paires_evaluation": int(evaluation.sum()), "AUC_distance": raw_auc,
              "EER_distance": raw_eer, "AUC_LR": lr_auc, "EER_LR": lr_eer,
              "TPR_LR1": float((ll[target == 1] > 0).mean()),
              "FPR_LR1": float((ll[target == 0] > 0).mean()), "Cllr": float(cllr),
              "bande_passante_meme": bw_same, "bande_passante_different": bw_diff,
              "fraction_hors_etendue_calibration": float(((scores[evaluation] < scores[calibration].min()) |
                                                         (scores[evaluation] > scores[calibration].max())).mean())}
    detail = pairs.copy()
    detail["distance_cosinus"] = scores
    detail["log_LR"] = ln_lr
    detail.to_csv(OUT / f"scores_{name}.csv", index=False)
    return result


def run(device):
    import numpy as np
    import pandas as pd
    import torch
    from transformers import AutoTokenizer

    OUT.mkdir(parents=True, exist_ok=True)
    # Un manifeste ancien ne peut pas valider des sorties en cours de réécriture.
    (OUT / "provenance.json").unlink(missing_ok=True)
    manifest = json.loads((CACHE / "modeles.json").read_text())
    for relative, expected in manifest.items():
        if sha(CACHE / relative) != expected:
            raise ValueError(f"Modèle modifié : {relative}")
    torch.set_num_threads(1)
    if device == "auto":
        device = "mps" if torch.backends.mps.is_available() else "cpu"
    tokenizers = {name: AutoTokenizer.from_pretrained(model_dir(name), local_files_only=True,
                  trust_remote_code=(name == "LUAR")) for name in MODELS}
    docs, provenance = prepare_data(tokenizers)
    pairs = make_pairs(docs)
    print("Échantillon", len(docs), "extraits ;", provenance["artistes_par_usage"], ";", device, flush=True)
    results = [score_method("caracteres_cosine_delta", character_vectors(docs), pairs)]
    neural_specs = {}
    for name in MODELS:
        vectors, neural_specs[name] = neural_vectors(name, docs, tokenizers[name], device, provenance)
        results.append(score_method(name, vectors, pairs))
        pd.DataFrame(results).to_csv(OUT / "comparaison.csv", index=False)
    checks = {
        "artistes_disjoints": all(set(docs[docs.usage == a].artist).isdisjoint(docs[docs.usage == b].artist)
                                  for a, b in itertools.combinations(["fond", "calibration", "evaluation"], 2)),
        "extraits_uniques": not docs.text_hash.duplicated().any(),
        "six_chansons_distinctes": bool((docs.groupby("artist").song_hash.nunique() == DOCS).all()),
        "aucune_troncature": bool(((docs.tokens_LUAR <= 512) & (docs.tokens_CISR <= 512)).all()),
        "mots_exacts": bool(docs.text.map(lambda t: len(t.split()) == WORDS).all()),
        "scores_finis": all(np.isfinite(pd.read_csv(OUT / f"scores_{m}.csv").log_LR).all()
                            for m in ["caracteres_cosine_delta", *MODELS]),
    }
    if not all(checks.values()):
        raise RuntimeError(checks)
    write_json(OUT / "verification.json", checks)
    provenance.update({"code_sha256": sha(__file__), "modeles": MODELS, "inference": neural_specs,
                       "versions": {p: importlib.metadata.version(p) for p in
                                    ["torch", "transformers", "numpy", "pandas", "scipy", "einops"]}})
    provenance["sorties_sha256"] = {p.name: sha(p) for p in sorted(OUT.iterdir()) if p.is_file()}
    write_json(OUT / "provenance.json", provenance)
    print(pd.DataFrame(results).to_string(index=False), flush=True)


def verify():
    """Refuse les sorties manquantes, modifiées ou produites par d'anciennes entrées."""
    provenance = json.loads((OUT / "provenance.json").read_text())
    _, cleaning_source = cleaning_functions()
    checks = {
        "code": provenance["code_sha256"] == sha(__file__),
        "corpus": provenance["source_sha256"] == sha(ROOT / "donnees/corpus_sans_feats.csv"),
        "nettoyage": provenance["nettoyage_sha256"] == digest(cleaning_source),
        "registre": provenance["registre_sha256"] == sha(ROOT / "ziak_integrite.py"),
    }
    for filename, expected in provenance["sorties_sha256"].items():
        path = OUT / filename
        checks[filename] = path.is_file() and sha(path) == expected
    for relative, expected in provenance["inference"]["LUAR"]["fichiers"].items():
        path = CACHE / relative
        checks[relative] = path.is_file() and sha(path) == expected
    for name, spec in provenance["inference"].items():
        path = CACHE / spec["embeddings"]
        checks[f"embeddings_{name}"] = path.is_file() and sha(path) == spec["embeddings_sha256"]
    if not all(checks.values()):
        raise RuntimeError({k: v for k, v in checks.items() if not v})
    print(f"Comparaison vérifiée : {len(checks)} contrôles de provenance réussis")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--telecharger", action="store_true")
    parser.add_argument("--executer", action="store_true")
    parser.add_argument("--verifier", action="store_true")
    parser.add_argument("--device", choices=["auto", "cpu", "mps"], default="auto")
    args = parser.parse_args()
    if not args.telecharger and not args.executer and not args.verifier:
        parser.error("Choisir --telecharger, --executer et/ou --verifier")
    if args.telecharger:
        download_models()
    if args.executer:
        run(args.device)
    if args.verifier:
        verify()
