"""Régénère les figures depuis les résultats actuels, sans recalcul des distances."""
from pathlib import Path
import json

def main():
    nb=json.loads(Path('ziak_stylometrie.ipynb').read_text())
    ns={'RECALCULER': False}
    for i in (5,8,10,124,125):
        exec(compile('from __future__ import annotations\n'+''.join(nb['cells'][i]['source']), f'figures:cellule-{i}', 'exec'), ns)

if __name__=='__main__':main()
