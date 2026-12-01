"""Empaqueta las dos partes sin entornos ni bases personales de la demo."""
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT.parent / 'Entrega_INFB6052_Botilleria.zip'
REQUIRED = ['README.md', 'equipo.json', 'reproducir_todo.py', '.gitignore',
    'PARTE 2/README.md', 'PARTE 2/instalar.py', 'PARTE 2/reproducir.py',
    'PARTE 2/src/red_desde_cero.py', 'PARTE 2/src/etl.py', 'PARTE 2/src/experimentos.py',
    'PARTE 2/src/integracion.py', 'PARTE 2/requirements.txt',
    'PARTE 2/informes/Informe_ejercicios_INFB6052.pdf', 'PARTE 2/informes/latex/main.tex', 'PARTE 2/informes/latex/contenido.tex',
    'PARTE 2/presentaciones/Presentacion_ejercicios.pptx',
    'PARTE 2/presentaciones/Presentacion_ejercicios.pdf',
    'PROYECTO/README.md', 'PROYECTO/proyecto_botilleria/app.py',
    'PROYECTO/informes/Anteproyecto_botilleria_red_neuronal.pdf', 'PROYECTO/informes/latex/main.tex', 'PROYECTO/informes/latex/contenido.tex',
    'PROYECTO/presentaciones/Presentacion_anteproyecto_botilleria.pptx',
    'PROYECTO/presentaciones/Presentacion_anteproyecto_botilleria.pdf',
    'PROYECTO/INICIAR_BOTILLERIA.bat', 'PROYECTO/tests/test_inventario.py']


def selected():
    for path in sorted(ROOT.rglob('*')):
        if not path.is_file():
            continue
        relative = path.relative_to(ROOT)
        if any(p in {'.git', '__pycache__', '.pytest_cache'} or p.startswith(('.venv', '.chart-data-')) for p in relative.parts):
            continue
        if 'version_anterior' in relative.parts:
            continue
        if relative.as_posix().startswith('PROYECTO/datos/botilleria/'):
            continue
        if any(p in {'qa', 'validated'} or p.startswith('latex_') for p in relative.parts[:-1]):
            continue
        if path.name == '.env' or path.name.startswith('.env.') or path.suffix.lower() in {'.pyc', '.tmp'}:
            continue
        yield path, relative.as_posix()


def main():
    for relative in REQUIRED:
        if not (ROOT / relative).is_file():
            raise FileNotFoundError(relative)
    items = list(selected())
    status = json.loads((ROOT / 'PARTE 2/resultados/estado.json').read_text(encoding='utf-8'))
    manifest = {'layout': ['PARTE 2', 'PROYECTO'],
        'status': {**{k: status[k] for k in ['E1', 'E2', 'E3']}, 'E4': 'resultados incluidos',
                   'proyecto': 'anteproyecto con prototipo inicial; red de ventas propuesta para después',
                   'informes_latex': 'dos PDF compilados desde LaTeX; fuentes y verificación incluidos'},
        'validation': 'Ver PARTE 2/evidencias/organizacion_verificada.json; resultados de entrenamiento previos conservados',
        'files': [{'path': relative, 'bytes': path.stat().st_size,
                   'sha256': hashlib.sha256(path.read_bytes()).hexdigest()}
                  for path, relative in items if relative != 'MANIFIESTO_ENTREGA.json']}
    (ROOT / 'MANIFIESTO_ENTREGA.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding='utf-8')
    temporary = OUTPUT.with_suffix('.zip.tmp')
    with ZipFile(temporary, 'w', ZIP_DEFLATED, compresslevel=8) as archive:
        for path, relative in selected():
            archive.write(path, 'INFB6052_Botilleria/' + relative)
    with ZipFile(temporary) as archive:
        assert archive.testzip() is None
        assert all('INFB6052_Botilleria/' + name in archive.namelist() for name in REQUIRED)
        count = len(archive.namelist())
    temporary.replace(OUTPUT)
    print(json.dumps({'path': str(OUTPUT), 'files': count, 'bytes': OUTPUT.stat().st_size,
                      'sha256': hashlib.sha256(OUTPUT.read_bytes()).hexdigest()}, ensure_ascii=False))


if __name__ == '__main__':
    main()
