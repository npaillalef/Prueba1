"""E1 y E3: configuración por validación y test final pareado por semilla."""
import csv
import importlib.util
import json
import math
import platform
import statistics
import sys
import time
import warnings
from copy import deepcopy

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from .comun import ROOT, binary_metrics, load_split, save_json
from .red_desde_cero import MLP, gradient_check

CONFIGS = [{"h": 4, "lr": .1}, {"h": 8, "lr": .1}]
SEEDS = [17, 29, 43]
MAX_EPOCHS = 200
PATIENCE = 25


def probability_loss(y, p):
    # Solo para medir salidas de biblioteca; la red propia usa BCE estable por logit.
    eps = 1e-15
    return -sum(t * math.log(min(1-eps,max(eps,v))) + (1-t)*math.log(min(1-eps,max(eps,1-v)))
                for t, v in zip(y, p)) / len(y)


def train_manual(cfg, seed, X, y, Xv, yv):
    model = MLP(d=4, h=cfg["h"], learning_rate=cfg["lr"], seed=seed)
    start = time.perf_counter()
    model.fit(X, y, Xv, yv, epochs=MAX_EPOCHS, batch_size=64, patience=PATIENCE)
    return model, time.perf_counter() - start


def train_library(cfg, seed, X, y, Xv, yv):
    from sklearn.neural_network import MLPClassifier
    model = MLPClassifier(hidden_layer_sizes=(cfg["h"],), activation="tanh", solver="sgd",
        alpha=0.0, batch_size=64, learning_rate="constant", learning_rate_init=cfg["lr"],
        momentum=0.0, nesterovs_momentum=False, shuffle=True, random_state=seed,
        max_iter=1, early_stopping=False, tol=0.0)
    best, best_loss, stale, history = None, math.inf, 0, []
    start = time.perf_counter()
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        for epoch in range(1, MAX_EPOCHS + 1):
            model.partial_fit(np.asarray(X), np.asarray(y), classes=np.array([0, 1]))
            train_loss = probability_loss(y, model.predict_proba(X)[:, 1].tolist())
            val_loss = probability_loss(yv, model.predict_proba(Xv)[:, 1].tolist())
            history.append({"epoch": epoch, "train_loss": train_loss, "validation_loss": val_loss})
            if val_loss < best_loss - 1e-7:
                best, best_loss, stale = deepcopy(model), val_loss, 0
                best_epoch = epoch
            else:
                stale += 1
            if stale >= PATIENCE:
                break
    best.history = history
    best.best_epoch = best_epoch
    best.best_validation_loss = best_loss
    best.recorded_warnings = sorted(set(str(w.message) for w in caught))
    return best, time.perf_counter() - start


def run(require_library=False):
    result_dir = ROOT / "resultados"
    result_dir.mkdir(exist_ok=True)
    check = gradient_check()
    assert check["passed"], "La comprobación matemática falló"
    save_json(result_dir / "gradientes.json", check)
    xor = MLP(d=2, h=6, learning_rate=.5, seed=17)
    Xxor, yxor = [[0.,0.],[0.,1.],[1.,0.],[1.,1.]], [0,1,1,0]
    xor.fit(Xxor, yxor, epochs=3000, batch_size=4)
    xor_result = {"synthetic": True, "task": "XOR", "probabilities": xor.predict_proba(Xxor),
        "predictions": xor.predict(Xxor), "expected": yxor, "loss": xor.loss(Xxor,yxor),
        "checks": "Funcionalidad no lineal; no demuestra generalización sobre datos reales"}
    assert xor_result["predictions"] == yxor
    save_json(result_dir / "sanidad_xor.json", xor_result)
    ids, X, y = load_split("train")
    iv, Xv, yv = load_split("validation")
    it, Xt, yt = load_split("test")
    available = importlib.util.find_spec("sklearn") is not None
    trainers = [("propia", train_manual)]
    if available:
        trainers.append(("sklearn", train_library))
    status = {"E1": "ejecutado", "E2": "ejecutado", "E3": "ejecutado" if available else "pendiente: falta instalar scikit-learn",
              "selection": "BCE de validación; test no participa en configuración ni umbral", "seeds": SEEDS,
              "common_threshold": .5, "grid": CONFIGS, "max_epochs": MAX_EPOCHS, "patience": PATIENCE}
    records, metrics, selection, curves = [], [], {}, {}
    # La línea base se fija con entrenamiento.
    majority = int(sum(y) > len(y)/2)
    baseline_probs = [float(majority)] * len(yt)
    baseline = binary_metrics(yt, baseline_probs)
    baseline.update({"model": "mayoritaria", "seed": 0, "train_seconds": 0., "inference_seconds": 0.})
    metrics.append(baseline)
    for rid, t, p in zip(it, yt, baseline_probs):
        records.append({"model": "mayoritaria", "seed": 0, "record_id": rid, "y_true": t,
            "p_clase1": p, "y_pred": int(p >= .5), "threshold": .5, "nota": "ejecucion_original"})
    for name, trainer in trainers:
        candidates = []
        trained = []
        for cfg in CONFIGS:
            model, elapsed = trainer(cfg, SEEDS[0], X, y, Xv, yv)
            candidates.append({**cfg, "validation_bce": model.best_validation_loss,
                "best_epoch": model.best_epoch, "train_seconds": elapsed})
            trained.append((model, elapsed))
        best_idx = min(range(len(candidates)), key=lambda i: candidates[i]["validation_bce"])
        cfg = CONFIGS[best_idx]
        selection[name] = {"candidates": candidates, "selected": cfg, "selection_seed": SEEDS[0]}
        for seed in SEEDS:
            model, elapsed = trained[best_idx] if seed == SEEDS[0] else trainer(cfg, seed, X, y, Xv, yv)
            start = time.perf_counter()
            probs = model.predict_proba(Xt) if name == "propia" else model.predict_proba(Xt)[:,1].tolist()
            inference = time.perf_counter() - start
            m = binary_metrics(yt, probs)
            m.update({"model": name, "seed": seed, "h": cfg["h"], "lr": cfg["lr"],
                "train_seconds": elapsed, "inference_seconds": inference,
                "epochs_executed": len(model.history), "best_epoch": model.best_epoch,
                "validation_bce": model.best_validation_loss,
                "warnings_library": getattr(model, "recorded_warnings", [])})
            metrics.append(m)
            for rid, t, p in zip(it, yt, probs):
                records.append({"model": name, "seed": seed, "record_id": rid, "y_true": t,
                    "p_clase1": p, "y_pred": int(p >= .5), "threshold": .5, "nota": "ejecucion_original"})
            stem = f"{name}_semilla{seed}"
            save_json(result_dir / (stem + "_curva.json"), model.history)
            if name == "propia":
                save_json(result_dir / (stem + "_pesos.json"), {"d": 4, "h": cfg["h"], **model.state()})
            if seed == SEEDS[0]:
                curves[name] = model.history
                fig, ax = plt.subplots(figsize=(5,4))
                ax.imshow(m["confusion_matrix"], cmap="Blues")
                for row in range(2):
                    for col in range(2):
                        ax.text(col,row,str(m["confusion_matrix"][row][col]),ha="center",va="center",fontsize=18)
                ax.set(xticks=[0,1], yticks=[0,1], xlabel="Clase predicha", ylabel="Clase real",
                       title=f"{name}: test reservado, semilla {seed}")
                fig.tight_layout(); fig.savefig(ROOT / "figuras_resultados" / (name+"_confusion.png"),dpi=160);plt.close(fig)
    with (result_dir / "predicciones_test.csv").open("w",encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(records[0]));w.writeheader();w.writerows(records)
    save_json(result_dir / "metricas.json", metrics)
    save_json(result_dir / "seleccion_validacion.json", selection)
    save_json(result_dir / "estado.json", status)
    summaries={}
    for name,_ in trainers:
        ms=[m for m in metrics if m["model"]==name]
        summaries[name]={k:{"mean":statistics.mean(m[k] for m in ms),
                            "sample_std":statistics.stdev(m[k] for m in ms)}
                         for k in ("accuracy","precision","recall","f1","train_seconds","inference_seconds")}
    save_json(result_dir / "resumen_semillas.json", summaries)
    fig,axes=plt.subplots(1,len(curves),figsize=(7*len(curves),4),squeeze=False)
    for ax,(name,hist) in zip(axes.flat,curves.items()):
        ax.plot([r["epoch"] for r in hist],[r["train_loss"] for r in hist],label="Entrenamiento")
        ax.plot([r["epoch"] for r in hist],[r["validation_loss"] for r in hist],label="Validación")
        ax.set(xlabel="Época",ylabel="BCE media",title=name+" (semilla 17)");ax.legend()
    fig.tight_layout();fig.savefig(ROOT / "figuras_resultados/curvas_perdida.png",dpi=160);plt.close(fig)
    fig,ax=plt.subplots(figsize=(8,4))
    labels=[f"{m['model']} / {m['seed']}" for m in metrics]
    ax.bar(labels,[m["f1"] for m in metrics],color=["#888888" if m["model"]=="mayoritaria" else "#284f6b" if m["model"]=="propia" else "#bf5a32" for m in metrics])
    ax.set(ylabel="F1 para clase 1",ylim=(0,1.04),title="Mismo test y umbral 0,5")
    ax.tick_params(axis="x",labelrotation=30);fig.tight_layout();fig.savefig(ROOT/"figuras_resultados/comparacion_f1.png",dpi=160);plt.close(fig)
    env={"python":sys.version,"executable":sys.executable,"platform":platform.platform(),
         "processor":platform.processor(),"numpy":np.__version__,"runs_per_model":len(SEEDS),
         "timings": "Una medición por semilla; wall clock; no prueba de superioridad general"}
    if available:
        import sklearn
        env["scikit_learn"]=sklearn.__version__
    save_json(ROOT/"evidencias/entorno.json",env)
    if require_library and not available:
        raise RuntimeError("E3 requiere scikit-learn. Instalar requirements.txt y volver a ejecutar.")
    return status


if __name__ == "__main__":
    print(json.dumps(run(require_library="--require-library" in sys.argv),ensure_ascii=False,indent=2))
