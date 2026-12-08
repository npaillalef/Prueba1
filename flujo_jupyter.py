"""Flujo final: pruebas, notebooks y documentos opcionales con Python 3.14."""
import argparse
from datetime import datetime,timezone
import json
import os
from pathlib import Path
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parent


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--sin-pdf',action='store_true',help='No regenera los documentos de la propuesta original')
    args=parser.parse_args()
    if sys.version_info[:2]!=(3,14) or Path(sys.prefix).name!='.venv':raise SystemExit('Ejecute con .venv y Python 3.14 de la raíz')
    env=os.environ.copy()
    env.update(PYTHONUTF8='1',PYTHONHASHSEED='2026',OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1')
    tectonic=Path(os.environ.get('LOCALAPPDATA',''))/'Programs/Tectonic'
    if tectonic.is_dir():env['PATH']=str(tectonic)+os.pathsep+env.get('PATH','')
    ex,pr=ROOT/'PARTE 2',ROOT/'PROYECTO'
    steps=[(ex,['-m','unittest','discover','-s','tests','-v']),
           (pr,['-m','unittest','discover','-s','tests','-v']),
           (pr,['tests/probar_http.py']),
           (ROOT,['ejecutar_notebooks.py']),
           (ex,['verificar_resultados.py'])]
    if not args.sin_pdf:steps.extend([(ex,['build/documentos.py']),(ex,['build/presentaciones.py']),(pr,['build/documentos.py']),(pr,['build/presentaciones.py'])])
    evidence=ROOT/'evidencias';evidence.mkdir(exist_ok=True)
    history=[]
    for i,(folder,command) in enumerate(steps,1):
        print(f'[{i}/{len(steps)}] {folder.name}: {" ".join(command)}',flush=True)
        started=time.perf_counter()
        result=subprocess.run([sys.executable,*command],cwd=folder,env=env,text=True,encoding='utf-8',errors='replace',capture_output=True)
        (evidence/f'flujo_paso_{i}.txt').write_text(result.stdout+result.stderr,encoding='utf-8')
        history.append({'folder':folder.name,'command':command,'returncode':result.returncode,'seconds':time.perf_counter()-started})
        (evidence/'reproduccion_completa.json').write_text(json.dumps({'completed':i==len(steps),'passed':i==len(steps) and all(x['returncode']==0 for x in history),'utc':datetime.now(timezone.utc).isoformat(),'python':sys.version,'kernel':sys.executable,'pdf_regenerados':not args.sin_pdf,'steps':history},ensure_ascii=False,indent=2),encoding='utf-8')
        if result.returncode:
            print(result.stdout+result.stderr)
            return result.returncode
    print('Flujo aprobado. Notebooks ejecutados y HTML de ensayo en vista_presentacion/.')
    return 0


if __name__=='__main__':raise SystemExit(main())
