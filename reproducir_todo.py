"""Reproduce PARTE 2 y el avance de PROYECTO con el entorno de PARTE 2."""
import json
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
EX = ROOT / 'PARTE 2'
PR = ROOT / 'PROYECTO'


def main():
    env = os.environ.copy()
    env.update({'OMP_NUM_THREADS': '1', 'OPENBLAS_NUM_THREADS': '1', 'MKL_NUM_THREADS': '1',
                'PYTHONHASHSEED': '2026', 'PYTHONUTF8': '1', 'MPLBACKEND': 'Agg'})
    steps = [(EX, ['reproducir.py', '--todo']),
             (PR, ['-m', 'unittest', 'discover', '-s', 'tests', '-v']),
             (PR, ['tests/probar_http.py']),
             (PR, ['build/documentos.py']),
             (PR, ['build/presentaciones.py'])]
    evidence = PR / 'evidencias'
    evidence.mkdir(exist_ok=True)
    history = []
    for i, (folder, args) in enumerate(steps, 1):
        print(f'[{i}/{len(steps)}] {folder.name}: {" ".join(args)}', flush=True)
        started = time.perf_counter()
        run = subprocess.run([sys.executable, *args], cwd=folder, env=env, capture_output=True,
                             text=True, encoding='utf-8', errors='replace')
        (evidence / f'flujo_completo_paso_{i}.txt').write_text(run.stdout + run.stderr, encoding='utf-8')
        history.append({'folder': folder.name, 'command': args, 'returncode': run.returncode,
                        'seconds': time.perf_counter() - started})
        (evidence / 'reproduccion_completa.json').write_text(json.dumps({
            'completed': i == len(steps), 'passed': i == len(steps) and all(s['returncode'] == 0 for s in history),
            'steps': history}, ensure_ascii=False, indent=2), encoding='utf-8')
        if run.returncode:
            print(run.stdout + run.stderr)
            return run.returncode
    print('Listo: ejercicios en PARTE 2 y anteproyecto con prototipo en PROYECTO.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
