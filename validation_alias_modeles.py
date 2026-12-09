"""Représentations de chansons complètes, sans troncature au premier bloc.

LUAR/CISR : fenêtres de 510 tokens + BOS/EOS, recouvrement de 32 tokens.
Moyenne pondérée par le nombre de tokens nouveaux de chaque fenêtre, puis L2.
Les profils d'artiste sont ensuite pondérés par la longueur lexicale des chansons.
"""
from __future__ import annotations

import importlib.metadata
import json
import os
from pathlib import Path

from comparaison_verification import CACHE as MODEL_CACHE, MODELS, model_dir, mean_pooling_mps, digest, sha, write_json

ROOT = Path(__file__).resolve().parent
CACHE = ROOT / "donnees/cache/validation_alias/modeles"


def window_ranges(n, width=510, overlap=32):
    if n <= 0:
        raise ValueError("Texte sans tokens")
    start = 0
    while True:
        stop = min(start + width, n)
        new = stop if start == 0 else stop - (start + overlap)
        yield start, stop, new
        if stop == n:
            break
        start += width - overlap


def encode_songs(name, songs, device="auto"):
    import numpy as np
    import torch
    from transformers import AutoModel, AutoTokenizer
    from types import MethodType

    torch.set_num_threads(1)
    device = ("mps" if torch.backends.mps.is_available() else "cpu") if device == "auto" else device
    weights = json.loads((MODEL_CACHE / "modeles.json").read_text())
    for relative, expected in weights.items():
        if sha(MODEL_CACHE / relative) != expected:
            raise ValueError(f"Poids modifiés : {relative}")
    spec = {"modele": MODELS[name], "fichiers_modeles": weights, "code": sha(__file__),
            "code_compatibilite": sha(ROOT / "comparaison_verification.py"), "device": device,
            "versions": {p: importlib.metadata.version(p) for p in ["torch", "transformers", "numpy", "einops"]}}
    folder = CACHE / (name + "_" + digest(spec))
    folder.mkdir(parents=True, exist_ok=True)
    path, meta_path = folder / "chansons.npz", folder / "provenance.json"
    saved_hashes, saved_vectors, saved_lengths, saved_chunks = [], None, [], []
    if path.exists() and meta_path.exists():
        meta = json.loads(meta_path.read_text())
        if meta["sha256"] == sha(path) and meta["specification"] == json.loads(json.dumps(spec)):
            data = np.load(path)
            saved_hashes = data["hashes"].tolist()
            saved_vectors = data["vectors"]
            saved_lengths = data["lengths"].tolist()
            saved_chunks = data["chunks"].tolist()
    known = set(saved_hashes)
    unique = songs.drop_duplicates("song_hash")
    missing = unique[~unique.song_hash.isin(known)].reset_index(drop=True)
    print(f"{name} : {len(unique)-len(missing)} chansons en cache, {len(missing)} à encoder intégralement", flush=True)
    if len(missing):
        tokenizer = AutoTokenizer.from_pretrained(model_dir(name), local_files_only=True, trust_remote_code=name == "LUAR")
        model, info = AutoModel.from_pretrained(model_dir(name), local_files_only=True,
                        trust_remote_code=name == "LUAR", output_loading_info=True)
        if info.get("missing_keys") or info.get("mismatched_keys"):
            raise RuntimeError(f"Poids incomplets : {info}")
        if name == "LUAR" and device == "mps":
            test = torch.arange(2*5*model.hidden_size, dtype=torch.float32).reshape(2, 5, -1)/100
            mask = torch.tensor([[1,1,1,0,0], [1,1,0,0,0]])
            torch.testing.assert_close(model.mean_pooling(test, mask), mean_pooling_mps(model, test, mask), rtol=1e-6, atol=1e-6)
            model.mean_pooling = MethodType(mean_pooling_mps, model)
        model = model.to(device).eval()
        tokens = tokenizer(missing.text.tolist(), add_special_tokens=False, truncation=False)["input_ids"]
        chunks, owners, novelty, chunk_counts = [], [], [], []
        for owner, ids in enumerate(tokens):
            count = 0
            for start, stop, new in window_ranges(len(ids)):
                chunks.append([tokenizer.bos_token_id] + ids[start:stop] + [tokenizer.eos_token_id])
                owners.append(owner)
                novelty.append(new)
                count += 1
            chunk_counts.append(count)
        if any(sum(novelty[k] for k, o in enumerate(owners) if o == i) != len(t) for i, t in enumerate(tokens)):
            raise ValueError("La pondération ne couvre pas tous les tokens")
        dimension = 512 if name == "LUAR" else 768
        sums = np.zeros((len(missing), dimension), dtype=np.float64)
        totals = np.zeros(len(missing), dtype=np.float64)
        with torch.inference_mode():
            for first in range(0, len(chunks), 24):
                part = chunks[first:first+24]
                ids = [c + [tokenizer.pad_token_id]*(512-len(c)) for c in part]
                masks = [[1]*len(c) + [0]*(512-len(c)) for c in part]
                batch = {"input_ids": torch.tensor(ids, device=device), "attention_mask": torch.tensor(masks, device=device)}
                if name == "LUAR":
                    values = model(**{k: v.unsqueeze(1) for k, v in batch.items()})
                else:
                    hidden = model(**batch).last_hidden_state
                    mask = batch["attention_mask"].unsqueeze(-1)
                    values = (hidden*mask).sum(1)/mask.sum(1).clamp(min=1)
                values = values.cpu().numpy().astype(np.float64)
                own = np.array(owners[first:first+24])
                weight = np.array(novelty[first:first+24])
                np.add.at(sums, own, values * weight[:, None])
                np.add.at(totals, own, weight)
                if first % 480 == 0:
                    print(f"{name} : fenêtres {min(first+24,len(chunks))}/{len(chunks)}", flush=True)
        vectors = sums/totals[:, None]
        norms = np.linalg.norm(vectors, axis=1, keepdims=True)
        if not np.isfinite(vectors).all() or (norms < 1e-12).any():
            raise ValueError("Embeddings non finis ou vides")
        vectors /= norms
        all_vectors = vectors if saved_vectors is None else np.vstack([saved_vectors, vectors])
        saved_hashes += missing.song_hash.tolist()
        saved_lengths += [len(t) for t in tokens]
        saved_chunks += chunk_counts
        meta_path.unlink(missing_ok=True)
        tmp = folder / "chansons.tmp.npz"
        np.savez_compressed(tmp, hashes=np.array(saved_hashes), vectors=all_vectors,
                            lengths=np.array(saved_lengths), chunks=np.array(saved_chunks))
        tmp.replace(path)
        write_json(meta_path, {"specification": spec, "sha256": sha(path)})
        saved_vectors = all_vectors
        del model
        if device == "mps":
            torch.mps.empty_cache()
    index = {h: i for i, h in enumerate(saved_hashes)}
    order = [index[h] for h in songs.song_hash]
    audit = {"modele": name, "specification": spec, "cache": str(path.relative_to(ROOT)),
             "cache_sha256": sha(path), "chansons": len(unique),
             "tokens_modele": sum(saved_lengths[index[h]] for h in unique.song_hash),
             "fenetres": sum(saved_chunks[index[h]] for h in unique.song_hash), "troncatures": 0}
    return saved_vectors[order], audit


if __name__ == "__main__":
    from validation_alias_donnees import load_strict, norme, GROUPES, SEED
    import pandas as pd
    d = load_strict()
    d = d[(d.year <= 2019) & ~d.artist.map(norme).isin({norme(a) for a in [*GROUPES, "Ziak"]})]
    selected = []
    for artist, g in d.groupby("artist"):
        g = g.assign(order=g.song_hash.map(lambda h: digest([SEED, artist, h]))).sort_values("order")
        if g.n_tokens.sum() >= 1500:
            selected.append(g.iloc[:max(1, int((g.n_tokens.cumsum() < 12000).sum())+1)])
    songs = pd.concat(selected, ignore_index=True)
    for name in MODELS:
        encode_songs(name, songs)
