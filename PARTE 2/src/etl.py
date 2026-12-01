"""E2: extracción, validación, particiones sin duplicados cruzados, carga y EDA."""
import csv
import hashlib
import json
import random
from collections import defaultdict
from datetime import datetime, timezone

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from .comun import ROOT, FEATURES, save_json


def run(seed=2026):
    path = ROOT / "datos/brutos/data_banknote_authentication.txt"
    with path.open(encoding="utf-8", newline="") as stream:
        for line, fields in enumerate(csv.reader(stream), 1):
            if len(fields) != 5:
                raise ValueError(f"Fila {line}: se esperaban cinco campos")
    data = pd.read_csv(path, header=None, names=FEATURES + ["clase"])
    if data.shape[1] != 5 or data.empty:
        raise ValueError("Esquema inesperado")
    for c in FEATURES + ["clase"]:
        data[c] = pd.to_numeric(data[c], errors="raise")
    if data.isna().any().any() or not np.isfinite(data.to_numpy()).all():
        raise ValueError("Se detectaron ausentes o valores no finitos")
    if not data["clase"].isin([0, 1]).all():
        raise ValueError("La clase no es binaria")
    data["clase"] = data["clase"].astype(int)
    duplicate_count = int(data.duplicated().sum())
    data.insert(0, "record_id", [f"BN{i+1:06d}" for i in range(len(data))])
    # No eliminamos mediciones. Filas idénticas permanecen juntas para evitar fuga.
    groups = defaultdict(list)
    for i, row in data.iterrows():
        key = tuple(row[c] for c in FEATURES + ["clase"])
        groups[key].append(i)
    indices = {name: [] for name in ("train", "validation", "test")}
    rng = random.Random(seed)
    for label in (0, 1):
        members = [v for k, v in groups.items() if k[-1] == label]
        rng.shuffle(members)
        members.sort(key=len, reverse=True)
        n = int((data["clase"] == label).sum())
        targets = {"train": round(n * .6), "validation": round(n * .2)}
        targets["test"] = n - sum(targets.values())
        assigned = dict.fromkeys(indices, 0)
        for group in members:
            dest = max(indices, key=lambda p: targets[p] - assigned[p])
            indices[dest].extend(group)
            assigned[dest] += len(group)
    all_ids = [i for items in indices.values() for i in items]
    assert len(all_ids) == len(set(all_ids)) == len(data)
    train = data.loc[indices["train"], FEATURES].to_numpy(dtype=float)
    mean, scale = train.mean(axis=0), train.std(axis=0, ddof=0)
    constant = [FEATURES[i] for i, s in enumerate(scale) if s == 0]
    scale[scale == 0] = 1.0
    out = ROOT / "datos/procesados"
    out.mkdir(parents=True, exist_ok=True)
    manifest = {"seed": seed, "policy": "estratificación por clase y grupos de filas idénticas",
                "rounding": "round(0.6*n), round(0.2*n), resto; grupos por déficit de cuota",
                "mean_train": mean.tolist(), "scale_train_ddof0": scale.tolist(),
                "constant_features": constant, "partitions": {}}
    for name, ids in indices.items():
        original = data.loc[sorted(ids)].copy()
        manifest["partitions"][name] = {"ids": original["record_id"].tolist(), "n": len(ids),
            "class_counts": {str(k): int(v) for k, v in original["clase"].value_counts().items()}}
        original.loc[:, FEATURES] = (original[FEATURES].to_numpy() - mean) / scale
        original.to_csv(out / (name + ".csv"), index=False, float_format="%.17g")
    data.to_csv(out / "datos_con_ids.csv", index=False)
    data[FEATURES].describe().to_csv(out / "estadisticas.csv")
    data[FEATURES].corr().to_csv(out / "correlaciones.csv")
    quality = {"rows": len(data), "features": 4, "missing": int(data.isna().sum().sum()),
        "non_finite": 0, "duplicate_rows_after_first": duplicate_count, "identical_groups": len(groups),
        "policy_duplicates": "Se conservan; cada grupo idéntico se asigna a una sola partición",
        "class_counts": {str(k): int(v) for k, v in data["clase"].value_counts().items()},
        "source": "https://archive.ics.uci.edu/dataset/267/banknote+authentication",
        "source_content": "https://archive.ics.uci.edu/ml/machine-learning-databases/00267/data_banknote_authentication.txt",
        "doi": "10.24432/C55P57", "license": "CC BY 4.0", "author": "Volker Lohweg (2012)",
        "acquisition": "Contenido textual oficial materializado mediante lectura web; saltos de línea normalizados",
        "recorded_utc": datetime.now(timezone.utc).isoformat(), "file_bytes": path.stat().st_size,
        "sha256_local_copy": hashlib.sha256(path.read_bytes()).hexdigest(),
        "label_semantics": "La ficha consultada no asigna significado verificable a 0/1; positivo=1 por convención",
        "feature_units": "No informadas en la ficha; características derivadas de imágenes mediante wavelets"}
    save_json(ROOT / "datos/particiones/manifiesto.json", manifest)
    save_json(ROOT / "resultados/calidad.json", quality)
    figures = ROOT / "figuras_resultados"
    figures.mkdir(exist_ok=True)
    plt.rcParams.update({"font.size": 11, "axes.spines.top": False, "axes.spines.right": False})
    fig, ax = plt.subplots(figsize=(7, 4))
    counts = data["clase"].value_counts().sort_index()
    bars = ax.bar(["Clase 0", "Clase 1"], counts.values, color=["#284f6b", "#bf5a32"])
    ax.bar_label(bars); ax.set_ylabel("Número de registros"); ax.set_title("Distribución de clases")
    fig.tight_layout(); fig.savefig(figures / "e2_clases.png", dpi=180); plt.close(fig)
    fig, axes = plt.subplots(2, 2, figsize=(10, 7))
    for ax, c in zip(axes.flat, FEATURES):
        for label, color in [(0, "#284f6b"), (1, "#bf5a32")]:
            ax.hist(data.loc[data.clase == label, c], bins=24, alpha=.55, label=f"Clase {label}", color=color)
        ax.set_xlabel(c + " (unidad no informada)"); ax.set_ylabel("Registros"); ax.legend()
    fig.tight_layout(); fig.savefig(figures / "e2_distribuciones.png", dpi=160); plt.close(fig)
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.5))
    for label, color in [(0, "#284f6b"), (1, "#bf5a32")]:
        subset = data[data.clase == label]
        axes[0].scatter(subset.varianza, subset.asimetria, s=9, alpha=.5, label=f"Clase {label}", color=color)
    axes[0].set(xlabel="Varianza (unidad no informada)", ylabel="Asimetría (unidad no informada)")
    axes[0].legend()
    image = axes[1].imshow(data[FEATURES].corr(), vmin=-1, vmax=1, cmap="RdBu")
    axes[1].set_xticks(range(4), FEATURES, rotation=30, ha="right")
    axes[1].set_yticks(range(4), FEATURES)
    fig.colorbar(image, ax=axes[1], label="Correlación lineal")
    fig.tight_layout(); fig.savefig(figures / "e2_relaciones.png", dpi=160); plt.close(fig)
    return quality, manifest


if __name__ == "__main__":
    q, m = run()
    print(json.dumps({"quality": q, "partitions": {k: v["n"] for k,v in m["partitions"].items()}}, ensure_ascii=False, indent=2))
