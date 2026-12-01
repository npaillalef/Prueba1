"""Aplicación local sin dependencias. python -m proyecto_botilleria.app

El módulo predictivo se diseña en el anteproyecto. No se presentan predicciones
de una botillería real ni una red de regresión entrenada como si ya existieran.
"""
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
    rows=inventory(db)
    options="".join(f"<option value='{r[0]}'>{html.escape(r[1])}</option>" for r in rows)
    body="".join(f"<tr><td>{r[0]}</td><td>{html.escape(r[1])}</td><td>{html.escape(r[2])}</td><td>${r[3]:,}</td><td>{r[4]}</td><td>{r[5]}</td><td>{'Reponer' if r[4]<r[5] else 'Disponible'}</td></tr>" for r in rows)
    with closing(sqlite3.connect(db)) as con:
        sales=con.execute("SELECT COALESCE(SUM(cantidad*precio_unitario_clp),0) FROM movimientos WHERE tipo='venta'").fetchone()[0]
        n=con.execute("SELECT COUNT(*) FROM movimientos").fetchone()[0]
    return f"""<!doctype html><html lang='es'><meta charset='utf-8'><meta name='viewport' content='width=device-width'>
    <title>Gestión de botillería</title><style>body{{font:16px system-ui;color:#193044;background:#f6f8fa;margin:0}}main{{max-width:1150px;margin:auto;padding:30px}}h1{{font-size:32px}}.demo{{color:#815321}}.stats{{font-size:20px}}form{{display:flex;gap:12px;flex-wrap:wrap;margin:25px 0}}input,select,button{{font:inherit;padding:10px;border:1px solid #bdc8d1;border-radius:5px}}button{{background:#284f6b;color:white}}table{{width:100%;border-collapse:collapse;background:white}}th,td{{text-align:left;padding:11px;border-bottom:1px solid #dce2e7}}th{{background:#e6edf2}}.scroll{{overflow-x:auto}}a{{color:#284f6b}}.msg{{font-weight:600}}</style>
    <main><p class='demo'>DEMOSTRACIÓN CON PRODUCTOS Y PRECIOS FICTICIOS</p><h1>Ventas e inventario</h1>
    <p class='stats'>{len(rows)} productos · {n} movimientos registrados · Ventas registradas ${sales:,} CLP</p>
    <p class='msg'>{html.escape(message)}</p><h2>Registrar movimiento</h2>
    <form method='post' action='/movimiento'><input type='hidden' name='csrf' value='{token}'>
    <select name='codigo' aria-label='Producto'>{options}</select><select name='tipo' aria-label='Movimiento'><option value='venta'>Venta</option><option value='compra'>Compra recibida</option></select>
    <input name='cantidad' type='number' min='1' max='10000' value='1' aria-label='Cantidad' required><button>Registrar</button></form>
    <p><a href='/exportar'>Descargar inventario CSV</a></p><div class='scroll'><table><tr><th>Código</th><th>Producto</th><th>Categoría</th><th>Precio CLP</th><th>Existencias</th><th>Mínimo</th><th>Estado</th></tr>{body}</table></div>
    <h2>Desarrollo previsto</h2><p>El anteproyecto propone una red neuronal para estimar ventas de los próximos siete días. Este prototipo inicial permite registrar los datos necesarios para esa etapa.</p></main></html>"""


def make_server(port=8765,db=DB,quiet=False):
    """Crea el servidor en localhost; las pruebas usan puerto y BD temporales."""
    db=Path(db)
    initialize(db);token=secrets.token_urlsafe(32)
    class Handler(BaseHTTPRequestHandler):
        def log_message(self,format,*args):
            if not quiet:super().log_message(format,*args)
        def send(self,status,body,ctype="text/html; charset=utf-8"):
            self.send_response(status);self.send_header("Content-Type",ctype);self.send_header("Cache-Control","no-store");self.end_headers();self.wfile.write(body.encode("utf-8"))
        def do_GET(self):
            if self.path=="/": self.send(200,page(db=db,token=token))
            elif self.path=="/exportar":
                stream=io.StringIO();w=csv.writer(stream);w.writerow(["codigo","nombre","categoria","precio_clp","stock","minimo"]);w.writerows(inventory(db));self.send(200,stream.getvalue(),"text/csv; charset=utf-8")
            else:self.send(404,"Recurso no encontrado")
        def do_POST(self):
            if self.path!="/movimiento":return self.send(404,"Recurso no encontrado")
            try:length=int(self.headers.get("Content-Length",0))
            except ValueError:return self.send(400,"Longitud inválida")
            if not 0<length<4096:return self.send(400,"Solicitud inválida")
            try:data=parse_qs(self.rfile.read(length).decode("utf-8"))
            except UnicodeDecodeError:return self.send(400,"Codificación inválida")
            if data.get("csrf",[""])[0]!=token:return self.send(403,"Formulario no válido; vuelva al inicio")
            try:
                movement(data.get("codigo",[""])[0],data.get("tipo",[""])[0],int(data.get("cantidad",["0"])[0]),db=db)
                self.send(200,page("Movimiento registrado",db=db,token=token))
            except ValueError as e:self.send(400,page(str(e),db=db,token=token))
    return HTTPServer(("127.0.0.1",port),Handler)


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
