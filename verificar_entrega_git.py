"""Registra el entorno y el estado de Git de la sección 5.1 de la guía."""
from datetime import datetime, timezone
from pathlib import Path
import json
import platform
import subprocess
import sys

ROOT = Path(__file__).resolve().parent


def main():
    git = ['git', '-c', f'safe.directory={ROOT}']
    commands = [
        ('python --version', [sys.executable, '--version']),
        ('python -c sys.executable', [sys.executable, '-c', 'import sys; print(sys.executable)']),
        ('python -m pip check', [sys.executable, '-m', 'pip', 'check']),
        ('git status', git + ['status']),
        ('git log --oneline -n 15', git + ['log', '--oneline', '-n', '15']),
        ('git rev-parse HEAD', git + ['rev-parse', 'HEAD']),
    ]
    records = []
    for label, command in commands:
        try:
            result = subprocess.run(command, cwd=ROOT, capture_output=True, text=True,
                encoding='utf-8', errors='replace')
            record = {'command': label, 'returncode': result.returncode,
                'stdout': result.stdout.strip(), 'stderr': result.stderr.strip()}
        except OSError as error:
            record = {'command': label, 'returncode': 1, 'stdout': '', 'stderr': str(error)}
        records.append(record)
    isolated = sys.prefix != sys.base_prefix and Path(sys.prefix).name == '.venv'
    passed = all(record['returncode'] == 0 for record in records) and isolated and sys.version_info[:2] == (3, 14)
    report = {'utc': datetime.now(timezone.utc).isoformat(), 'passed': passed,
        'python': sys.version, 'executable': sys.executable, 'platform': platform.platform(),
        'machine': platform.machine(), 'processor': platform.processor(), 'kernel_venv': isolated,
        'records': records,
        'nota': 'Git status documenta cambios locales; un retorno 0 no significa que el árbol esté limpio. La versión de entrega se identifica por etiqueta Git.'}
    folder = ROOT / 'evidencias'
    folder.mkdir(exist_ok=True)
    (folder / 'verificacion_entorno_git.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    lines = [f"Verificación (UTC): {report['utc']}", f'Entorno .venv y Python 3.14 correctos: {isolated and sys.version_info[:2] == (3, 14)}', '']
    for record in records:
        lines.extend([f"=== {record['command']} ===", f"returncode: {record['returncode']}", record['stdout'], record['stderr'], ''])
    (folder / 'verificacion_entorno_git.txt').write_text('\n'.join(lines).rstrip() + '\n', encoding='utf-8')
    print(json.dumps({'passed': passed, 'python': platform.python_version(), 'kernel': sys.executable,
        'git_commit': records[-1]['stdout'], 'commands': len(records)}, ensure_ascii=False))
    return 0 if passed else 1


if __name__ == '__main__':
    raise SystemExit(main())
