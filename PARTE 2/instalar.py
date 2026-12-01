"""Crea un entorno local aislado; ejecutar con py instalar.py en Windows."""
import subprocess
import sys
import venv
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ENV = ROOT / ".venv"


def main():
    if sys.version_info[:2] not in {(3, 12), (3, 14)} or sys.maxsize <= 2**32:
        raise SystemExit("Use Python 3.12 o 3.14 de 64 bits. Ejemplo: py -3.14 instalar.py")
    config = ENV / "pyvenv.cfg"
    if config.exists():
        text = config.read_text(encoding="utf-8").lower()
        if "include-system-site-packages = true" in text:
            raise SystemExit("El entorno existente comparte paquetes globales. Renombre .venv y vuelva a ejecutar.")
    else:
        venv.EnvBuilder(with_pip=True, system_site_packages=False).create(ENV)
    python = ENV / ("Scripts/python.exe" if sys.platform == "win32" else "bin/python")
    subprocess.run([str(python), "-m", "pip", "install", "-r", str(ROOT / "requirements.txt")], check=True, cwd=ROOT)
    subprocess.run([str(python), "-m", "pip", "check"], check=True, cwd=ROOT)
    subprocess.run([str(python), str(ROOT / "verificar_entorno.py")], check=True, cwd=ROOT)
    print("Instalación completa. Ejecute REPRODUCIR_TODO.bat (Windows).")
    print("Alternativa: .venv/bin/python reproducir.py --todo (Linux/macOS).")


if __name__ == "__main__":
    main()
