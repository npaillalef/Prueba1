"""Reinicia y ejecuta todas las celdas; conserva salidas y exporta HTML para ensayo."""
import argparse
from datetime import datetime,timezone
import json
import os
from pathlib import Path
import sys
import time

import nbformat
from nbclient import NotebookClient
from nbconvert import HTMLExporter
from nbconvert.preprocessors import TagRemovePreprocessor

ROOT=Path(__file__).resolve().parent
PATHS=['00_COMENZAR.ipynb','PARTE 2/notebooks/E1_Red_desde_cero.ipynb','PARTE 2/notebooks/E2_Datos_ETL.ipynb',
       'PARTE 2/notebooks/E3_Comparacion.ipynb','PARTE 2/notebooks/E4_Integracion.ipynb','PROYECTO/notebooks/Proyecto_Botilleria.ipynb']


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--solo',help='Fragmento del nombre del notebook')
    args=parser.parse_args()
    assert sys.version_info[:2]==(3,14),'Se requiere Python 3.14'
    assert Path(sys.prefix).name=='.venv','Ejecute con .venv'
    os.environ.update(PYTHONUTF8='1',PYTHONHASHSEED='2026',OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1')
    os.environ['JUPYTER_PATH']=str(Path(sys.prefix)/'share/jupyter')
    history=[]
    evidence=ROOT/'evidencias';evidence.mkdir(exist_ok=True)
    output=ROOT/'vista_presentacion';output.mkdir(exist_ok=True)
    exporter=HTMLExporter(template_name='lab')
    exporter.register_preprocessor(TagRemovePreprocessor(remove_input_tags={'ocultar_codigo'}),enabled=True)
    for relative in PATHS:
        if args.solo and args.solo not in relative:continue
        path=ROOT/relative
        print('Ejecutando',relative,flush=True)
        nb=nbformat.read(path,as_version=4)
        started=time.perf_counter()
        client=NotebookClient(nb,timeout=420,kernel_name='infb6052-314',resources={'metadata':{'path':str(path.parent)}},allow_errors=False)
        try:
            client.execute()
            nbformat.write(nb,path)
            body,_=exporter.from_notebook_node(nb)
            (output/(path.stem+'.html')).write_text(body,encoding='utf-8')
            errors=[o for cell in nb.cells if cell.cell_type=='code' for o in cell.outputs if o.output_type=='error']
            history.append({'notebook':relative,'passed':not errors,'code_cells':sum(c.cell_type=='code' for c in nb.cells),'seconds':time.perf_counter()-started})
        except Exception as error:
            history.append({'notebook':relative,'passed':False,'error':str(error),'seconds':time.perf_counter()-started})
            (evidence/'notebooks_ejecucion.json').write_text(json.dumps({'passed':False,'notebooks':history},ensure_ascii=False,indent=2),encoding='utf-8')
            raise
        (evidence/'notebooks_ejecucion.json').write_text(json.dumps({'passed':all(r['passed'] for r in history),'python':sys.version,'kernel':sys.executable,'utc':datetime.now(timezone.utc).isoformat(),'notebooks':history},ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(history,ensure_ascii=False,indent=2))


if __name__=='__main__':main()
