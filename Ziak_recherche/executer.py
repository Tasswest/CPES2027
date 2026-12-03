"""Exécuter le notebook sans serveur Jupyter et conserver ses sorties."""
import __future__
import argparse,contextlib,io,json,os,sys,traceback
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--article',action='store_true');args=p.parse_args()
root=Path(__file__).resolve().parent.parent;os.chdir(root)
for name in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS']:os.environ.setdefault(name,'1')
path=root/'Ziak_recherche/Enquete_Ziak.ipynb';nb=json.loads(path.read_text());ns={'__name__':'__main__'};n=0
for i,c in enumerate(nb['cells']):
    if c['cell_type']!='code' or ('article' if args.article else 'science') not in c['metadata'].get('tags',[]):continue
    n+=1;capture=io.StringIO();print(f'Cellule {i+1} ({n})',flush=True)
    try:
        with contextlib.redirect_stdout(capture):exec(compile(''.join(c['source']),f'Enquete_Ziak:cellule_{i+1}','exec',flags=__future__.annotations.compiler_flag),ns)
        output=capture.getvalue();c['execution_count']=n;c['outputs']=[{'output_type':'stream','name':'stdout','text':output.splitlines(True)}] if output else [];print(output,flush=True)
    except Exception:
        c['outputs']=[{'output_type':'error','ename':sys.exc_info()[0].__name__,'evalue':str(sys.exc_info()[1]),'traceback':traceback.format_exc().splitlines()}];path.write_text(json.dumps(nb,ensure_ascii=False,indent=1));raise
    path.write_text(json.dumps(nb,ensure_ascii=False,indent=1))
print('Notebook enregistré.',flush=True)
