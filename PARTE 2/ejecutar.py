"""Ejecutar desde la raíz: python ejecutar.py [--require-library]."""
import json
import subprocess
import sys
import time
from src.comun import ROOT, save_json
from src.etl import run as etl
from src.experimentos import run as experiments
from src.integracion import run as integration


if __name__=="__main__":
    started=time.perf_counter()
    q,m=etl()
    preprocessing=time.perf_counter()-started
    status=experiments(require_library="--require-library" in sys.argv)
    evidence=integration()
    save_json(ROOT/"evidencias/ejecucion.json",{"command":"python ejecutar.py"+(" --require-library" if "--require-library" in sys.argv else ""),
        "preprocessing_seconds":preprocessing,"total_seconds":time.perf_counter()-started,
        "status":status,"integration":evidence})
    freeze=subprocess.run([sys.executable,"-m","pip","freeze"],capture_output=True,text=True,check=True)
    (ROOT/"evidencias/paquetes_entorno.txt").write_text(freeze.stdout,encoding="utf-8")
    print(json.dumps({"status":status,"integration":evidence,"preprocessing_seconds":preprocessing},ensure_ascii=False,indent=2))
