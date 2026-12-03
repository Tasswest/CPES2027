"""Exécute le notebook localement et enregistre ses sorties textuelles.

Usage : OPENBLAS_NUM_THREADS=1 python3 executer_etude.py
La génération Word/PDF peut être effectuée séparément avec le runtime documentaire.
"""
from __future__ import annotations
import contextlib
import io
import json
import os
from pathlib import Path
import sys
import traceback

os.environ.setdefault("MPLBACKEND", "Agg")
os.environ.setdefault("MPLCONFIGDIR", "/tmp/ziak-matplotlib")


def main():
    os.chdir(Path(__file__).resolve().parent)
    path = Path("ziak_stylometrie.ipynb")
    nb = json.loads(path.read_text())
    ns = {"__name__": "__main__"}
    n = 0

    class Tee(io.StringIO):
        def write(self, s):
            sys.__stdout__.write(s)
            sys.__stdout__.flush()
            return super().write(s)

    for i, cell in enumerate(nb["cells"]):
        if cell["cell_type"] != "code":
            continue
        print(f"\nCELLULE {i}", flush=True)
        n += 1
        output = Tee()
        try:
            # Les fichiers Office sont générés avec le runtime documentaire dédié.
            if i in (136, 137):
                continue
            with contextlib.redirect_stdout(output):
                exec(compile("from __future__ import annotations\n" + "".join(cell["source"]),
                             f"{path}:cellule-{i}", "exec"), ns)
            cell["execution_count"] = n
            cell["outputs"] = [{"output_type": "stream", "name": "stdout", "text": output.getvalue().splitlines(True)}]
        except Exception:
            cell["outputs"] = [{"output_type": "stream", "name": "stderr", "text": traceback.format_exc().splitlines(True)}]
            path.write_text(json.dumps(nb, ensure_ascii=False, indent=1) + "\n")
            raise
    ns["choisir_variante"](ns["REFERENCE"])
    ns["build_cache"]()["meta"].to_csv("donnees/resultats/sans_feats_normalise/01_meta_cache.csv", index=False)
    ns["charge_mikeysem"]().to_csv("donnees/resultats/sans_feats_normalise/01_mikeysem_actuel.csv", index=False)
    ns["enregistrer"]("donnees/resultats/sans_feats_normalise/01_meta_cache.csv", ns["signature"](ns["REFERENCE"]))
    path.write_text(json.dumps(nb, ensure_ascii=False, indent=1) + "\n")
    print("EXÉCUTION SCIENTIFIQUE TERMINÉE", flush=True)


if __name__ == "__main__":
    main()
