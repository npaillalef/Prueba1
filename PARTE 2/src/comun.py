"""Rutas y métricas compartidas por E1 y E3."""
import csv
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FEATURES = ["varianza", "asimetria", "curtosis", "entropia"]


def save_json(path, obj):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2, allow_nan=False), encoding="utf-8")


def load_split(name):
    with (ROOT / "datos/procesados" / (name + ".csv")).open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    return ([r["record_id"] for r in rows],
            [[float(r[c]) for c in FEATURES] for r in rows], [int(r["clase"]) for r in rows])


def binary_metrics(y, probabilities, threshold=0.5):
    if len(y) != len(probabilities) or not y:
        raise ValueError("Predicciones incompatibles")
    counts = {"tn": 0, "fp": 0, "fn": 0, "tp": 0}
    for t, p in zip(y, probabilities):
        if t not in (0, 1) or not math.isfinite(p) or not 0 <= p <= 1:
            raise ValueError("Etiqueta o probabilidad inválida")
        pred = int(p >= threshold)
        counts[{(0, 0): "tn", (0, 1): "fp", (1, 0): "fn", (1, 1): "tp"}[(t, pred)]] += 1
    tp, fp, fn, tn = (counts[k] for k in ("tp", "fp", "fn", "tn"))
    warnings = []
    def ratio(a, b, name):
        if not b:
            warnings.append(name + ": denominador cero; se informa 0")
            return 0.0
        return a / b
    precision = ratio(tp, tp + fp, "precision")
    recall = ratio(tp, tp + fn, "recall")
    return {**counts, "n": len(y), "accuracy": (tp + tn) / len(y),
            "precision": precision, "recall": recall,
            "f1": ratio(2 * tp, 2 * tp + fp + fn, "f1"),
            "threshold": threshold, "positive_class": 1, "warnings": warnings,
            "confusion_matrix": [[tn, fp], [fn, tp]]}
