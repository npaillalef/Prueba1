"""Aplicación local de inventario y pronóstico. Ejecute con el entorno .venv de la raíz."""
import argparse
import csv
import html
import io
import secrets
import sqlite3
from contextlib import closing
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import parse_qs

ROOT=Path(__file__).resolve().parents[1]
DB=ROOT/"datos/botilleria/demo.sqlite"


def initialize(db=DB):
    db=Path(db);db.parent.mkdir(parents=True,exist_ok=True)
    categories=[("Cerveza",330,1500),("Vino",750,6000),("Destilado",750,10000),("Bebida",1500,2000),("Agua",1500,1200)]
    with closing(sqlite3.connect(db)) as con, con:
        con.execute("PRAGMA foreign_keys=ON")
        con.executescript("""
        CREATE TABLE IF NOT EXISTS productos(codigo TEXT PRIMARY KEY,nombre TEXT NOT NULL,categoria TEXT NOT NULL,
          precio_clp INTEGER NOT NULL CHECK(precio_clp>=0),stock INTEGER NOT NULL CHECK(stock>=0),minimo INTEGER NOT NULL CHECK(minimo>=0));
        CREATE TABLE IF NOT EXISTS movimientos(id INTEGER PRIMARY KEY,fecha_utc TEXT NOT NULL,codigo TEXT NOT NULL REFERENCES productos,
          tipo TEXT NOT NULL CHECK(tipo IN ('venta','compra')),cantidad INTEGER NOT NULL CHECK(cantidad>0),precio_unitario_clp INTEGER NOT NULL);
        """)
        for i in range(30):
            cat,ml,price=categories[i%5]
            con.execute("INSERT OR IGNORE INTO productos VALUES (?,?,?,?,?,?)",
                (f"P{i+1:03d}",f"{cat} demostración {i//5+1} {ml} ml",cat,price+(i//5)*200,12+(i%8)*3,10))


def movement(code,kind,quantity,db=DB):
    if kind not in ("venta","compra") or not isinstance(quantity,int) or quantity<=0 or quantity>10000:
        raise ValueError("Seleccione un movimiento y una cantidad entera entre 1 y 10000")
    with closing(sqlite3.connect(db)) as con, con:
        con.execute("PRAGMA foreign_keys=ON")
        con.execute("BEGIN IMMEDIATE")
        row=con.execute("SELECT precio_clp,stock FROM productos WHERE codigo=?",(code,)).fetchone()
        if row is None:
            raise ValueError("Producto inexistente")
        price,stock=row
        if kind=="venta" and quantity>stock:
            raise ValueError("Existencias insuficientes para registrar la venta")
        con.execute("UPDATE productos SET stock=stock+? WHERE codigo=?",(quantity if kind=="compra" else -quantity,code))
        con.execute("INSERT INTO movimientos(fecha_utc,codigo,tipo,cantidad,precio_unitario_clp) VALUES (?,?,?,?,?)",
            (datetime.now(timezone.utc).isoformat(),code,kind,quantity,price))


def inventory(db=DB):
    with closing(sqlite3.connect(db)) as con:
        return con.execute("SELECT codigo,nombre,categoria,precio_clp,stock,minimo FROM productos ORDER BY codigo").fetchall()


def page(message="",db=DB,token=""):
    from .panel import render
    return render(db,token,message)


def make_server(port=8765,db=DB,quiet=False):
    from .panel import build_handler
    db=Path(db)
    initialize(db)
    token=secrets.token_urlsafe(32)
    return HTTPServer(("127.0.0.1",port),build_handler(db,token,quiet))


def serve(port=8765,db=DB):
    with make_server(port,db) as server:
        print(f"Aplicación local de demostración: http://127.0.0.1:{server.server_port}",flush=True)
        print("Detener con Ctrl+C. Los movimientos se guardan en su base local.",flush=True)
        try:server.serve_forever()
        except KeyboardInterrupt:pass


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port",type=int,default=8765)
    parser.add_argument("--db",type=Path,default=DB)
    args=parser.parse_args()
    serve(args.port,args.db)
