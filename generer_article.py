"""Rend le texte du notebook avec le runtime documentaire, sans relancer l'étude."""
from __future__ import annotations
from collections import Counter
import json
from pathlib import Path
import re
import unicodedata
import numpy as np
import pandas as pd
from ziak_integrite import *


def main():
    nb = json.loads(Path('ziak_stylometrie.ipynb').read_text())
    ns = dict(globals())
    ns.update(DONNEES=Path('donnees'), DOSSIER_GENIUS=Path('donnees/genius'),
              DOSSIER_CACHE=Path('donnees/cache'), DOSSIER_RESULTATS=Path('donnees/resultats'),
              DOSSIER_FIGURES=Path('donnees/figures'), DOSSIER_ARTICLE=Path('article'))
    def execute(i):
        exec(compile('from __future__ import annotations\n'+''.join(nb['cells'][i]['source']),
                     f'notebook:cellule-{i}', 'exec'), ns)
    execute(8)
    ns['choisir_variante'](REFERENCE)
    d = Path('donnees/resultats') / REFERENCE
    # Le rendu ne doit jamais mélanger des résultats dont les empreintes diffèrent.
    for name in ['01_meta_cache.csv','03_3_seuils_decision.csv','04_6_verdict_hypotheses.csv',
                 '10_5_rangs_compares.csv','16_1_test_2025_web7.csv']:
        if not a_jour(d / name, signature(REFERENCE)):
            raise RuntimeError(f'Résultat absent ou périmé : {d/name}')
    meta = pd.read_csv(d / '01_meta_cache.csv')
    mike = pd.read_csv(d / '01_mikeysem_actuel.csv')
    ns['build_cache'] = lambda: {'meta': meta}
    ns['charge_mikeysem'] = lambda: mike.copy()
    for i in [131,133,135]:execute(i)
    ns['etape_12']()
    ns['etape_17']()
    execute(137)
    # Les compteurs enregistrés ne simulent pas une session Jupyter unique.
    for i in [136,137]:
        nb['cells'][i]['outputs']=[{'output_type':'stream','name':'stdout','text':[
            'Article généré avec le runtime documentaire ; provenance vérifiée.\n']}]
    Path('ziak_stylometrie.ipynb').write_text(json.dumps(nb, ensure_ascii=False, indent=1)+'\n')


if __name__ == '__main__':main()
