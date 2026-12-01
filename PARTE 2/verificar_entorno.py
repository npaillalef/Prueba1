"""Compara el intérprete y las dependencias con requirements.txt."""
import importlib.metadata
import json
import platform
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def verify():
    errors = []
    packages = {}
    try:
        from packaging.requirements import Requirement
    except ImportError:
        return {"python": platform.python_version(), "platform": platform.platform(),
                "isolated_venv": sys.prefix != sys.base_prefix, "packages": {},
                "errors": ["Faltan dependencias. Ejecute instalar.py antes de reproducir."], "passed": False}
    if sys.version_info[:2] not in {(3, 12), (3, 14)} or sys.maxsize <= 2**32:
        errors.append("Se requiere Python 3.12 o 3.14 de 64 bits")
    for line in (ROOT / "requirements.txt").read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        req = Requirement(line)
        if req.marker and not req.marker.evaluate():
            continue
        try:
            version = importlib.metadata.version(req.name)
            packages[req.name] = version
            if version not in req.specifier:
                errors.append(f"{req.name}: instalado {version}; requerido {req.specifier}")
        except importlib.metadata.PackageNotFoundError:
            errors.append(f"Falta instalar {req.name}")
    return {"python": platform.python_version(), "platform": platform.platform(),
            "isolated_venv": sys.prefix != sys.base_prefix, "packages": packages,
            "errors": errors, "passed": not errors}


if __name__ == "__main__":
    result = verify()
    print(json.dumps(result, ensure_ascii=False, indent=2))
    raise SystemExit(0 if result["passed"] else 1)
