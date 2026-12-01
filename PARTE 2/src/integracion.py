"""E4: carga idempotente, consultas y reporte HTML persistente."""
import csv
import hashlib
import html
import json
import math
import sqlite3
from contextlib import closing
from pathlib import Path
from .comun import ROOT, save_json


def load_report(source, database, report):
    with Path(source).open(encoding="utf-8",newline="") as f:
        rows=list(csv.DictReader(f))
    required={"model","seed","record_id","y_true","p_clase1","y_pred","threshold","nota"}
    if not rows or set(rows[0])!=required:
        raise ValueError("Esquema de predicciones inválido")
    keys=set()
    allowed=set(json.loads((ROOT/"datos/particiones/manifiesto.json").read_text(encoding="utf-8"))["partitions"]["test"]["ids"])
    with (ROOT/"datos/procesados/test.csv").open(encoding="utf-8",newline="") as f:
        expected_labels={r["record_id"]:int(r["clase"]) for r in csv.DictReader(f)}
    parsed=[]
    for r in rows:
        key=(r["model"],int(r["seed"]),r["record_id"])
        p,t,truth,pred=float(r["p_clase1"]),float(r["threshold"]),int(r["y_true"]),int(r["y_pred"])
        if key in keys or r["record_id"] not in allowed or not math.isfinite(p+t) or not 0<=p<=1 or not 0<t<1:
            raise ValueError("ID, duplicado o probabilidad inválida")
        if truth not in (0,1) or truth!=expected_labels.get(r["record_id"]) or pred!=int(p>=t):
            raise ValueError("Clase o umbral incoherente")
        keys.add(key);parsed.append((*key,truth,p,pred,t,r["nota"]))
    for model,seed in {(r[0],r[1]) for r in parsed}:
        if {r[2] for r in parsed if r[0]==model and r[1]==seed}!=allowed:
            raise ValueError("Predicciones incompletas para una implementación")
    database=Path(database);database.parent.mkdir(parents=True,exist_ok=True)
    with closing(sqlite3.connect(database)) as con, con:
        con.execute("CREATE TABLE IF NOT EXISTS predicciones (modelo TEXT, semilla INTEGER, record_id TEXT, real INTEGER, probabilidad REAL, predicha INTEGER, umbral REAL, nota TEXT, PRIMARY KEY(modelo,semilla,record_id))")
        # Política explícita: reemplazar la instantánea completa dentro de una transacción.
        con.execute("DELETE FROM predicciones")
        con.executemany("INSERT INTO predicciones VALUES (?,?,?,?,?,?,?,?)",parsed)
        stats=con.execute("SELECT modelo,semilla,COUNT(*),SUM(real=predicha),AVG(probabilidad),GROUP_CONCAT(DISTINCT nota) FROM predicciones GROUP BY modelo,semilla ORDER BY modelo,semilla").fetchall()
        count=con.execute("SELECT COUNT(*) FROM predicciones").fetchone()[0]
    lines=["<!doctype html><html lang='es'><meta charset='utf-8'><title>Reporte E4</title>",
           "<style>body{font:17px system-ui;max-width:1000px;margin:45px auto;padding:20px;color:#1c2d3a}table{border-collapse:collapse;width:100%}td,th{padding:12px;border:1px solid #ccd4db;text-align:left}th{background:#edf2f5}small{color:#526575}</style>",
           "<h1>Reporte de clasificación</h1><p>Test reservado de Banknote Authentication. Positivo: clase 1. La semántica de 0/1 no se presume.</p>",
           "<table><tr><th>Modelo</th><th>Semilla</th><th>Registros</th><th>Accuracy</th><th>Probabilidad media</th><th>Nota de entrada</th></tr>"]
    for model,seed,n,correct,mean,note in stats:
        lines.append(f"<tr><td>{html.escape(model)}</td><td>{seed}</td><td>{n}</td><td>{correct/n:.4f}</td><td>{mean:.4f}</td><td>{html.escape(note)}</td></tr>")
    lines.append("</table><p>La probabilidad media es descriptiva y no demuestra calibración.</p><p><small>Fuente: Volker Lohweg (2012), UCI 267, DOI 10.24432/C55P57, CC BY 4.0.</small></p></html>")
    report=Path(report);report.parent.mkdir(parents=True,exist_ok=True);report.write_text("\n".join(lines),encoding="utf-8")
    return {"rows":count,"groups":len(stats),"report_sha256":hashlib.sha256(report.read_bytes()).hexdigest()}


def run():
    source=ROOT/"resultados/predicciones_test.csv"
    db=ROOT/"datos/analitica/clasificacion.sqlite"
    report=ROOT/"reportes/reporte_clasificacion.html"
    first=load_report(source,db,report)
    second=load_report(source,db,report)
    assert first==second,"Carga no idempotente"
    with source.open(encoding="utf-8",newline="") as f:
        rows=list(csv.DictReader(f))
    rows[0]["nota"]="prueba_actualizacion_de_metadato"
    demo=ROOT/"evidencias/entrada_actualizada_demo.csv"
    demo.parent.mkdir(exist_ok=True)
    with demo.open("w",encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    changed=load_report(demo,ROOT/"evidencias/demo_actualizacion.sqlite",ROOT/"reportes/reporte_actualizado_demo.html")
    assert changed["rows"]==first["rows"] and changed["report_sha256"]!=first["report_sha256"]
    evidence={"original":first,"repeat":second,"changed_metadata":changed,
        "idempotent":True,"updated_report":True,
        "change": "Se cambia únicamente la nota de una fila en una copia de entrada; no se alteran predicciones ni etiquetas de test"}
    save_json(ROOT/"evidencias/integracion.json",evidence)
    return evidence


if __name__=="__main__":
    print(json.dumps(run(),ensure_ascii=False,indent=2))
