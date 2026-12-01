"""Verifica la reproducción contra referencias incluidas, sin consultar Internet.

La referencia está congelada en configuracion/referencia_resultados.json.
No compara tiempos, rutas, fechas ni bytes de PDF (dependen del equipo).
"""
import csv
import hashlib
import io
import json
import math
import sqlite3
from contextlib import closing
from pathlib import Path
from xml.etree import ElementTree as E
from zipfile import ZipFile

from src.comun import ROOT, binary_metrics


def read(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def hash_ids(values):
    return hashlib.sha256("\n".join(values).encode("utf-8")).hexdigest()


def verify():
    ref = read("configuracion/referencia_resultados.json")
    errors = []
    def check(condition, message):
        if not condition:
            errors.append(message)
    raw = ROOT / "datos/brutos/data_banknote_authentication.txt"
    check(hashlib.sha256(raw.read_bytes()).hexdigest() == ref["raw_sha256"], "Cambió la copia bruta de UCI")
    manifest = read("datos/particiones/manifiesto.json")
    all_ids = set()
    for name, expected in ref["partitions"].items():
        ids = manifest["partitions"][name]["ids"]
        check(len(ids) == expected["n"] and hash_ids(ids) == expected["ids_sha256"], f"Partición {name} diferente")
        check(not (set(ids) & all_ids), "IDs compartidos entre particiones")
        all_ids.update(ids)
    check(len(all_ids) == 1372, "Cobertura incompleta del ETL")
    for key in ["mean_train", "scale_train_ddof0"]:
        check(all(math.isclose(a, b, rel_tol=1e-10, abs_tol=1e-10) for a, b in zip(manifest[key], ref[key])), f"Escala de train diferente: {key}")
    state = read("resultados/estado.json")
    check(all(state.get(k) == "ejecutado" for k in ["E1", "E2", "E3"]), "Ejercicio sin ejecutar")
    selected = read("resultados/seleccion_validacion.json")
    check({key: value["selected"] for key, value in selected.items()} == ref["selected"], "Configuración seleccionada diferente")
    check(read("resultados/gradientes.json")["passed"], "Falló el chequeo de gradientes")
    xor = read("resultados/sanidad_xor.json")
    check(xor["predictions"] == xor["expected"], "Falló XOR")
    with (ROOT / "resultados/predicciones_test.csv").open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    groups = {}
    for row in rows:
        groups.setdefault(f"{row['model']}:{row['seed']}", []).append(row)
    check(set(groups) == set(ref["models"]), "Faltan modelos/semillas")
    metrics = {f"{m['model']}:{m['seed']}": m for m in read("resultados/metricas.json")}
    maximum_probability_delta = 0.0
    for key, expected in ref["models"].items():
        group = groups.get(key, [])
        check([r["record_id"] for r in group] == manifest["partitions"]["test"]["ids"], f"IDs de test desalineados: {key}")
        if not group:
            continue
        labels = [int(r["y_true"]) for r in group]
        probabilities = [float(r["p_clase1"]) for r in group]
        measured = binary_metrics(labels, probabilities)
        check(measured["confusion_matrix"] == expected["confusion_matrix"], f"Matriz diferente: {key}")
        check(all(r["threshold"] == "0.5" and int(r["y_pred"]) == int(float(r["p_clase1"]) >= .5) for r in group), f"Umbral/clases incoherentes: {key}")
        for field in ["accuracy", "precision", "recall", "f1"]:
            check(key in metrics and math.isclose(metrics[key][field], measured[field], abs_tol=1e-12), f"Métrica/CSV incoherentes: {key}/{field}")
        deltas = [abs(a - b) for a, b in zip(probabilities, expected["probabilities"])]
        delta = max(deltas, default=math.inf)
        maximum_probability_delta = max(delta, maximum_probability_delta)
        check(len(probabilities) == len(expected["probabilities"]) and delta <= ref["probability_atol"], f"Probabilidades fuera de tolerancia: {key} ({delta:.3g})")
    integration = read("evidencias/integracion.json")
    check(integration["idempotent"] and integration["updated_report"], "E4 no acredita repetición/actualización")
    check(integration["original"]["rows"] == 1925 and integration["original"]["groups"] == 7, "Recuento de E4 incorrecto")
    with closing(sqlite3.connect(ROOT / "datos/analitica/clasificacion.sqlite")) as database:
        check(database.execute("SELECT COUNT(*) FROM predicciones").fetchone()[0] == len(rows), "SQLite y CSV no coinciden")
    from openpyxl import load_workbook
    ns = {"c": "http://schemas.openxmlformats.org/drawingml/2006/chart"}
    with ZipFile(ROOT / "presentaciones/Presentacion_ejercicios.pptx") as archive:
        check(archive.testzip() is None, "PPTX dañado")
        chart = E.fromstring(archive.read("ppt/slides/charts/chart1.xml"))
        cache = [float(e.text) for e in chart.findall(".//c:ser/c:val/c:numRef/c:numCache/c:pt/c:v", ns)]
        values = [m["f1"] for m in read("resultados/metricas.json")]
        check(cache == values, "Gráfico de PowerPoint desactualizado")
        workbook = load_workbook(io.BytesIO(archive.read("ppt/embeddings/chart_data_1.xlsx")), data_only=True)
        check(all(math.isclose(workbook.active.cell(i + 2, 2).value, value, abs_tol=1e-12) for i, value in enumerate(values)), "Excel del gráfico desactualizado")
    pdfs_previos=[]
    for path in ["informes/Informe_ejercicios_INFB6052.pdf", "presentaciones/Presentacion_ejercicios.pdf"]:
        target=ROOT/path
        if not target.exists() and path.startswith("informes/"):
            target=ROOT/"informes/version_anterior"/Path(path).name
            pdfs_previos.append(path)
        content = target.read_bytes()
        check(content.startswith(b"%PDF") and len(content) > 20000, f"PDF inválido: {path}")
    result = {"passed": not errors, "errors": errors, "raw_rows": len(all_ids), "models": len(groups),
              "predictions": len(rows), "pdfs_version_anterior": pdfs_previos, "latex_pdf_pending": bool(pdfs_previos), "max_probability_delta": maximum_probability_delta,
              "probability_atol": ref["probability_atol"],
              "comparison": "Particiones y clases exactas; probabilidades con tolerancia; tiempos y metadatos no se comparan"}
    (ROOT / "evidencias/verificacion_resultados.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    return result


if __name__ == "__main__":
    result = verify()
    print(json.dumps(result, ensure_ascii=False, indent=2))
    raise SystemExit(0 if result["passed"] else 1)
