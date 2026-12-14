"""Genera evidencias/verificacion_entorno_git.txt exigida por la Sección 5.1 de la Guía del Proyecto Final."""
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "evidencias" / "verificacion_entorno_git.txt"
OUT.parent.mkdir(parents=True, exist_ok=True)

COMMANDS = [
    ("python --version", [sys.executable, "--version"]),
    ("python -c sys.executable", [sys.executable, "-c", "import sys; print(sys.executable)"]),
    ("python -m pip check", [sys.executable, "-m", "pip", "check"]),
    ("git status", ["git", "status"]),
    ("git log --oneline -n 15", ["git", "log", "--oneline", "-n", "15"]),
]

lines = [f"Verificación generada (UTC): {datetime.now(timezone.utc).isoformat()}", ""]
for label, cmd in COMMANDS:
    lines.append(f"=== {label} ===")
    try:
        r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
        lines.append(f"returncode: {r.returncode}")
        if r.stdout.strip():
            lines.append(r.stdout.strip())
        if r.stderr.strip():
            lines.append("[stderr] " + r.stderr.strip())
    except FileNotFoundError as exc:
        lines.append(f"ERROR: {exc}")
    lines.append("")

OUT.write_text("\n".join(lines), encoding="utf-8")
print(f"Evidencia guardada en: {OUT}")
