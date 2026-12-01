"""Reproduce los resultados, las pruebas y los documentos desde cualquier carpeta."""
import argparse
import json
import os
import subprocess
import sys
import time
from pathlib import Path
from verificar_entorno import verify

ROOT = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--todo", action="store_true", help="Ejecuta el flujo completo (opción predeterminada)")
    parser.add_argument("--solo-verificar", action="store_true", help="Comprueba archivos/resultados sin entrenar")
    args = parser.parse_args()
    evidence = ROOT / "evidencias"
    evidence.mkdir(exist_ok=True)
    environment = verify()
    (evidence / "dependencias_verificadas.json").write_text(json.dumps(environment, ensure_ascii=False, indent=2), encoding="utf-8")
    if not environment["passed"]:
        print("Instale primero con py instalar.py o python instalar.py.")
        print("\n".join(environment["errors"]))
        return 1
    env = os.environ.copy()
    env.update({"OMP_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1", "MKL_NUM_THREADS": "1",
                "PYTHONHASHSEED": "2026", "PYTHONUTF8": "1", "MPLBACKEND": "Agg"})
    steps = [
        ["ejecutar.py", "--require-library"],
        ["-m", "unittest", "discover", "-s", "tests", "-v"],
        ["build/documentos.py"],
        ["build/presentaciones.py"],
        ["verificar_resultados.py"],
    ] if not args.solo_verificar else [["verificar_resultados.py"]]
    history = []
    for i, step in enumerate(steps, 1):
        print(f"[{i}/{len(steps)}] {' '.join(step)}", flush=True)
        started = time.perf_counter()
        run = subprocess.run([sys.executable, *step], cwd=ROOT, env=env,
                             capture_output=True, text=True, encoding="utf-8", errors="replace")
        output = run.stdout + run.stderr
        (evidence / f"paso_{i}.txt").write_text(output, encoding="utf-8")
        if "unittest" in step:
            (evidence / "pruebas_terminal.txt").write_text(output, encoding="utf-8")
        history.append({"step": step, "returncode": run.returncode, "seconds": time.perf_counter() - started})
        (evidence / "reproduccion_local.json").write_text(json.dumps({"steps": history, "completed": len(history) == len(steps), "passed": len(history) == len(steps) and all(s["returncode"] == 0 for s in history), "environment": environment}, ensure_ascii=False, indent=2), encoding="utf-8")
        if run.returncode:
            print(output)
            return run.returncode
    print("Reproducción completa. Revise informes/, presentaciones/, reportes/ y evidencias/.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
