"""Panel local de inventario, historial, pronóstico y evaluación. Sin servicios externos."""
import csv
import html
import io
import json
import sqlite3
from contextlib import closing
from http.server import BaseHTTPRequestHandler
from urllib.parse import parse_qs, urlparse
from pathlib import Path

from .pronostico import ROOT, replenishment, train_forecast, validate_daily


def esc(value):return html.escape(str(value),quote=True)


def read_json(path,default=None):
    return json.loads(Path(path).read_text(encoding='utf-8')) if Path(path).exists() else default


def read_csv(path):
    if not Path(path).exists():return []
    with Path(path).open(encoding='utf-8-sig',newline='') as stream:return list(csv.DictReader(stream))


def ledger(db,limit=None):
    sql='SELECT m.id,m.fecha_utc,m.codigo,p.nombre,m.tipo,m.cantidad,m.precio_unitario_clp FROM movimientos m JOIN productos p USING(codigo) ORDER BY m.id DESC'
    with closing(sqlite3.connect(db)) as con:return con.execute(sql+(' LIMIT ?' if limit else ''),(limit,) if limit else ()).fetchall()


def add_product(db,code,name,category,price,stock,minimum):
    code,name,category=code.strip().upper(),name.strip(),category.strip()
    if not code or len(code)>24 or not name or len(name)>120 or not category or len(category)>50:
        raise ValueError('Complete código, nombre y categoría dentro de los límites indicados')
    if any(v<0 or v>100000000 for v in [price,stock,minimum]):raise ValueError('Precio, stock y mínimo deben ser enteros no negativos')
    try:
        with closing(sqlite3.connect(db)) as con,con:
            con.execute('INSERT INTO productos VALUES (?,?,?,?,?,?)',(code,name,category,price,stock,minimum))
    except sqlite3.IntegrityError as error:raise ValueError('Ese código de producto ya existe') from error


def table(headers,rows):
    return '<div class="table-wrap"><table><thead><tr>'+''.join('<th>'+esc(h)+'</th>' for h in headers)+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+str(c)+'</td>' for c in row)+'</tr>' for row in rows)+'</tbody></table></div>'


def sparkline(values,color='#11847e'):
    if not values:return ''
    high=max(values) or 1
    points=' '.join(f'{i*700/max(1,len(values)-1):.1f},{130-float(v)/high*110:.1f}' for i,v in enumerate(values))
    return f'<svg viewBox="0 0 700 145" role="img" aria-label="Unidades diarias del historial simulado"><path d="M0 132 H700" stroke="#dce7e7"/><polyline fill="none" stroke="{color}" stroke-width="3" points="{points}"/></svg>'


STYLE='''*{box-sizing:border-box}body{margin:0;background:#f3f6f7;color:#17363e;font:15px/1.55 system-ui,Segoe UI,sans-serif}a{color:#067d78;text-decoration:none}.shell{display:grid;grid-template-columns:224px 1fr;min-height:100vh}.sidebar{background:#123a40;color:#cfe7e6;padding:30px 20px;position:sticky;top:0;height:100vh}.brand{font-weight:800;font-size:22px;color:white;letter-spacing:-1px}.brand small{display:block;font-size:11px;letter-spacing:2px;color:#82c4bd;margin-top:5px}nav{margin-top:38px}nav a{display:block;padding:12px 14px;color:#cfe7e6;border-radius:9px;margin:5px 0}nav a.active,nav a:hover{background:#23565a;color:white}.side-note{margin-top:40px;font-size:12px;color:#a6c8c9}.main{padding:30px 40px;max-width:1440px;width:100%;margin:0 auto}.top{display:flex;justify-content:space-between;align-items:center;gap:15px;margin-bottom:20px}.eyebrow{font-size:11px;letter-spacing:1.8px;font-weight:800;color:#67868a}h1{font-size:32px;line-height:1.2;letter-spacing:-1px;margin:5px 0 10px}h2{font-size:19px;margin:0 0 13px}h3{font-size:15px;margin:0 0 8px}.sub{color:#607a80;margin:0 0 24px}.badge{background:#fff1d8;border:1px solid #f1deb5;border-radius:30px;padding:7px 12px;font-weight:700;font-size:11px;white-space:nowrap}.cards{display:grid;grid-template-columns:repeat(4,1fr);gap:16px;margin-bottom:23px}.card,.panel{background:white;border:1px solid #e0e9eb;border-radius:14px;padding:20px;box-shadow:0 4px 20px #183b4004}.card span{font-size:12px;color:#667e83}.card strong{display:block;font-size:27px;margin-top:8px;letter-spacing:-1px}.card em{font-size:11px;color:#087d78;font-style:normal}.panel{margin-bottom:22px}.grid{display:grid;grid-template-columns:1.35fr 1fr;gap:22px}.table-wrap{overflow:auto}table{border-collapse:collapse;width:100%;white-space:nowrap;font-size:13px}th{text-align:left;color:#658088;background:#f5f9f9;font-size:11px;text-transform:uppercase;letter-spacing:.5px;padding:12px}td{padding:13px 12px;border-bottom:1px solid #edf1f2}tbody tr:hover{background:#f9fcfc}input,select,textarea,button{font:inherit;border-radius:8px;border:1px solid #cfdddf;padding:10px;background:white;color:#17363e}input[type=number]{width:110px}input[type=search]{min-width:260px}textarea{width:100%;height:150px;font:12px/1.4 monospace}button,.button{background:#087e78;color:white;border:0;padding:11px 17px;border-radius:8px;font-weight:650;cursor:pointer;display:inline-block}label{display:flex;flex-direction:column;gap:5px;font-size:12px;color:#607a80}.form{display:flex;gap:13px;align-items:flex-end;flex-wrap:wrap}.form select{max-width:290px}.success{padding:12px 17px;background:#e5f5ec;border:1px solid #b9dfc9;border-radius:9px;margin:15px 0}.warning{padding:12px 17px;background:#fff5e5;border-left:3px solid #d5963c;border-radius:7px;margin:15px 0;color:#805821}.pill{padding:4px 8px;border-radius:25px;font-size:11px;background:#e8f5ef;color:#21734e}.pill.low{background:#fff0df;color:#a35a1d}.muted{color:#71858b;font-size:12px}.split{display:flex;justify-content:space-between;gap:14px;align-items:center}.bar{height:8px;background:#d9ecea;border-radius:9px}.bar i{display:block;background:#0a827a;height:8px;border-radius:9px}svg{width:100%;max-height:170px}details{margin-top:15px}summary{cursor:pointer;font-weight:650}.footer{font-size:11px;color:#84999d;padding:12px 0 30px}code{font-size:12px;background:#f0f5f5;padding:2px 4px}@media(max-width:1000px){.cards{grid-template-columns:repeat(2,1fr)}.grid{grid-template-columns:1fr}.main{padding:25px}.shell{grid-template-columns:190px 1fr}}@media(max-width:650px){.shell{display:block}.sidebar{position:static;height:auto;padding:16px}nav{display:flex;overflow:auto;margin-top:12px}nav a{white-space:nowrap;font-size:12px}.side-note{display:none}.main{padding:18px}.top{display:block}.badge{display:inline-block;margin-top:10px}.cards{gap:10px}.card{padding:15px}.card strong{font-size:22px}h1{font-size:27px}}'''


def render(db,token,message='',view='inventario',params=None,error=False):
    from .app import inventory
    params=params or {}
    products=inventory(db)
    movements=ledger(db,100)
    with closing(sqlite3.connect(db)) as con:
        n=con.execute('SELECT COUNT(*) FROM movimientos').fetchone()[0]
        sales=con.execute("SELECT COALESCE(SUM(cantidad*precio_unitario_clp),0) FROM movimientos WHERE tipo='venta'").fetchone()[0]
    low=sum(r[4]<r[5] for r in products)
    value=sum(r[3]*r[4] for r in products)
    csrf=f"<input type='hidden' name='csrf' value='{token}'>"
    nav=[('inventario','Inventario'),('movimientos','Movimientos'),('pronostico','Pronóstico y reposición'),('evaluacion','Evaluación del modelo'),('uci','Experimento UCI'),('datos','Importar ventas')]
    title=dict(nav).get(view,'Inventario')
    cards=''.join(f'<div class="card"><span>{label}</span><strong>{val}</strong><em>{note}</em></div>' for label,val,note in [
        ('Productos',len(products),'Catálogo de demostración'),('Unidades disponibles',sum(r[4] for r in products),f'{low} productos bajo mínimo'),('Ventas registradas',f'${sales:,} CLP','Acumulado de movimientos ficticios'),('Movimientos',n,'Persistidos en SQLite')])
    content=''
    if view=='inventario':
        q=params.get('q',[''])[0]
        shown=[r for r in products if q.casefold() in (r[0]+' '+r[1]+' '+r[2]).casefold()]
        options=''.join(f"<option value='{esc(r[0])}'>{esc(r[1])}</option>" for r in products)
        rows=[[esc(r[0]),f'<b>{esc(r[1])}</b>',esc(r[2]),f'${r[3]:,}',f'<b>{r[4]}</b>',r[5],f'<span class="pill {"low" if r[4]<r[5] else ""}">{"Reponer" if r[4]<r[5] else "Disponible"}</span>'] for r in shown]
        content=f'''<section class="panel"><div class="split"><h2>Registrar movimiento</h2><span class="muted">Compra recibida / Venta</span></div><form class="form" method="post" action="/movimiento">{csrf}<label>Producto<select name="codigo" aria-label="Producto">{options}</select></label><label>Movimiento<select name="tipo" aria-label="Movimiento"><option value="venta">Venta</option><option value="compra">Compra recibida</option></select></label><label>Cantidad<input name="cantidad" type="number" min="1" max="10000" value="1" aria-label="Cantidad" required></label><button>Registrar</button></form></section><section class="panel"><div class="split"><h2>Existencias</h2><a href="/exportar">Descargar inventario CSV</a></div><form method="get" style="margin:12px 0"><input type="search" name="q" placeholder="Buscar producto, código o categoría" value="{esc(q)}"><button>Buscar</button></form>{table(['Código','Producto','Categoría','Precio CLP','Existencias','Mínimo','Estado'],rows)}<details><summary>Agregar producto al catálogo de demostración</summary><form class="form" method="post" action="/producto" style="margin-top:15px">{csrf}<label>Código<input name="codigo" maxlength="24" required></label><label>Nombre<input name="nombre" maxlength="120" required></label><label>Categoría<input name="categoria" maxlength="50" required></label><label>Precio CLP<input type="number" name="precio" min="0" required></label><label>Stock inicial<input type="number" name="stock" min="0" value="0" required></label><label>Mínimo<input type="number" name="minimo" min="0" value="10" required></label><button>Agregar producto</button></form></details></section>'''
    elif view=='movimientos':
        rows=[[r[0],esc(r[1][:19].replace('T',' ')),esc(r[3]),'<span class="pill">'+esc(r[4])+'</span>',r[5],f'${r[6]:,}',f'${r[5]*r[6]:,}'] for r in movements]
        content='<section class="panel"><div class="split"><h2>Historial de operaciones</h2><a href="/exportar_movimientos">Exportar todos los movimientos</a></div><p class="muted">Últimos 100 registros. Fechas almacenadas en UTC.</p>'+table(['ID','Fecha UTC','Producto','Tipo','Cantidad','Precio','Total CLP'],rows)+'</section>'
    elif view=='pronostico':
        private=(ROOT/'datos/privados/ventas_diarias.csv').exists()
        result=ROOT/'resultados'/('privados' if private else 'demo')
        forecasts={r['codigo']:r for r in read_csv(result/'pronostico.csv')}
        lead=float(params.get('plazo',['2'])[0]); review=float(params.get('revision',['5'])[0]); safety=float(params.get('seguridad',['5'])[0])
        rows=[]
        for r in products:
            f=forecasts.get(r[0]); pred=float(f['pronostico7']) if f else None
            suggestion=replenishment(r[4],pred,safety=safety,lead_days=lead,review_days=review) if f else None
            rows.append([esc(r[1]),r[4],f'{pred:.1f}' if f else 'Sin historial',suggestion if f else '-',esc(f['modelo']) if f else '-'])
        sample=next(iter(forecasts.values()),None)
        notice='CSV aportado por el usuario; procedencia y calidad deben revisarse.' if private else 'Historial SIMULADO. Estas cifras demuestran el funcionamiento; no son ventas de una botillería real.'
        content=f'<div class="warning">{notice}</div><section class="panel"><h2>Plan de reposición</h2><p class="muted">Cobertura = plazo + revisión. Compra sugerida = máximo de 0 y techo(pronóstico7 / 7 × cobertura + seguridad) - stock. Supone tasa diaria constante; no incluye pedidos pendientes en esta vista.</p><form class="form" method="get"><input type="hidden" name="vista" value="pronostico"><label>Plazo proveedor (días)<input type="number" name="plazo" min="0" value="{lead:g}"></label><label>Revisión (días)<input type="number" name="revision" min="0" value="{review:g}"></label><label>Stock de seguridad<input type="number" name="seguridad" min="0" value="{safety:g}"></label><button>Calcular</button></form><p class="muted">'+(f'Pronóstico histórico/futuro según corte: {esc(sample["desde"])} a {esc(sample["hasta"])}.' if sample else 'Prepare el modelo desde el notebook de proyecto o en Importar ventas.')+'</p>'+table(['Producto','Stock','Pronóstico 7 días','Compra sugerida','Método seleccionado'],rows)+'</section>'
    elif view in ('evaluacion','uci'):
        domain='uci' if view=='uci' else 'privados' if (ROOT/'datos/privados/ventas_diarias.csv').exists() else 'demo'
        result=ROOT/'resultados'/domain
        report=read_json(result/'metricas.json',[])
        manifest=read_json(result/'manifiesto.json',{})
        quality=read_json(ROOT/'datos'/domain/'fuente.json',{})
        rows=[[esc(r['modelo']),f"{r['mae']:.2f}",f"{r['rmse']:.2f}",f"{r['wape']*100:.1f}%" if r['wape'] is not None else '-', 'Seleccionado en validación' if r['seleccionado'] else 'Comparación'] for r in report]
        splits=[[esc(k),v['desde'],v['hasta'],v['fin_etiqueta'],v['n']] for k,v in manifest.get('particiones',{}).items()]
        note='Ventas abiertas de un comercio británico, UCI 352 / CC BY 4.0. Experimento de otro dominio, separado de inventario y precios CLP. El pronóstico usa un corte histórico de 2011.' if domain=='uci' else 'CSV aportado por el usuario. Revise procedencia y calidad antes de atribuir validez comercial. Entrene después de importar para actualizar estas métricas.' if domain=='privados' else 'Experimento con ventas SIMULADAS de 30 productos. Métricas funcionales; no acreditan desempeño comercial.'
        daily=read_csv(ROOT/'datos'/domain/'ventas_diarias.csv')
        totals={}
        for row in daily:totals[row['fecha']]=totals.get(row['fecha'],0)+float(row['cantidad'])
        trend=sparkline([totals[d] for d in sorted(totals)[-90:]])
        content=f'<div class="warning">{note}</div><section class="panel"><h2>Unidades diarias registradas</h2><p class="muted">Últimos 90 días del conjunto; respeta su fecha histórica de corte.</p>{trend}</section><section class="panel"><h2>Comparación en test reservado</h2><p>Se entrenaron dos MLP y se compararon con dos referencias. Se elige el método por MAE de validación antes de consultar test.</p>'+table(['Método','MAE (unidades)','RMSE','WAPE','Uso'],rows)+'</section><section class="panel"><h2>Particiones temporales</h2><p class="muted">Las etiquetas de train terminan antes de validación; las de validación terminan antes de test. Se guardan también métricas sobre orígenes semanales no solapados.</p>'+table(['Partición','Desde','Hasta origen','Fin etiqueta','Filas'],splits)+'</section><section class="panel"><h2>Datos y límites</h2><p>'+esc(quality.get('limitacion',quality.get('alcance','Prepare primero los resultados.')))+'</p><p class="muted">'+esc(quality.get('zero_policy',''))+'</p></section>'
    elif view=='datos':
        content=f'''<section class="panel"><h2>Preparar ventas propias cuando estén disponibles</h2><p>Formato diario: <code>fecha,codigo,cantidad</code>. Una fila por producto y día, fechas ISO, cantidades no negativas, calendario completo. Los códigos deben existir en el catálogo. Un cero debe estar declarado y revisado.</p><div class="warning">La importación se conserva en una carpeta privada excluida de Git. No agregue nombres, RUT ni datos de clientes.</div><form method="post" action="/importar">{csrf}<label>Seleccionar CSV local<input id="csvfile" type="file" accept=".csv,text/csv"></label><label>Contenido CSV<textarea id="csv" name="csv" placeholder="fecha,codigo,cantidad&#10;2026-01-01,P001,4" required></textarea></label><button>Validar y guardar CSV</button></form><script>document.getElementById('csvfile').addEventListener('change',async e=>{{if(e.target.files[0]) document.getElementById('csv').value=await e.target.files[0].text();}});</script></section><section class="panel"><h2>Entrenar y actualizar el pronóstico</h2><p>Utiliza el CSV importado, si existe. En caso contrario, utiliza el historial simulado preparado en el notebook. Se necesitan aproximadamente 125 días o más para ventanas, separación temporal y evaluación.</p><form method="post" action="/entrenar">{csrf}<button>Entrenar, comparar y generar pronóstico</button></form><p class="muted">El cálculo se realiza localmente y puede tardar varios segundos. La aplicación conserva inventario y movimientos.</p></section>'''
    else:raise ValueError('Vista no encontrada')
    links=''.join(f'<a class="{"active" if key==view else ""}" href="/?vista={key}">{label}</a>' for key,label in nav)
    msg=f'<div class="{"warning" if error else "success"}" role="{"alert" if error else "status"}">{esc(message)}</div>' if message else ''
    return f'''<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Botillería | {esc(title)}</title><style>{STYLE}</style></head><body><div class="shell"><aside class="sidebar"><div class="brand">Botillería<small>VENTAS + DATOS</small></div><nav>{links}</nav><div class="side-note">Proyecto INFB6052<br>Aplicación local · SQLite<br>Pronóstico de 7 días<br><br>Control humano de las decisiones.</div></aside><main class="main"><header class="top"><div><div class="eyebrow">PANEL DE GESTIÓN</div><h1>{esc(title)}</h1></div><span class="badge">DEMOSTRACIÓN CON PRODUCTOS Y PRECIOS FICTICIOS</span></header><p class="sub">{len(products)} productos · {n} movimientos registrados · Ventas registradas ${sales:,} CLP</p>{msg}<div class="cards">{cards}</div>{content}<footer class="footer">INFB6052 · Prototipo académico con modelo evaluado. Validación comercial con un negocio real pendiente.</footer></main></div></body></html>'''


def build_handler(db,token,quiet=False):
    from .app import inventory,movement
    class Handler(BaseHTTPRequestHandler):
        def log_message(self,format,*args):
            if not quiet:super().log_message(format,*args)
        def send(self,status,body,ctype='text/html; charset=utf-8'):
            data=body.encode('utf-8')
            self.send_response(status);self.send_header('Content-Type',ctype);self.send_header('Cache-Control','no-store');self.send_header('Content-Length',str(len(data)));self.send_header('X-Content-Type-Options','nosniff');self.end_headers();self.wfile.write(data)
        def do_GET(self):
            url=urlparse(self.path);params=parse_qs(url.query)
            try:
                if url.path=='/':return self.send(200,render(db,token,params.get('mensaje',[''])[0],params.get('vista',['inventario'])[0],params))
                if url.path in ('/exportar','/exportar_movimientos'):
                    buf=io.StringIO();writer=csv.writer(buf)
                    writer.writerow(['codigo','nombre','categoria','precio_clp','stock','minimo'] if url.path=='/exportar' else ['id','fecha_utc','codigo','producto','tipo','cantidad','precio_clp'])
                    writer.writerows(inventory(db) if url.path=='/exportar' else ledger(db))
                    return self.send(200,buf.getvalue(),'text/csv; charset=utf-8')
                return self.send(404,'Recurso no encontrado')
            except (ValueError,TypeError) as error:return self.send(400,esc(error))
        def do_POST(self):
            routes={'/movimiento','/producto','/importar','/entrenar'}
            if self.path not in routes:return self.send(404,'Recurso no encontrado')
            try:
                length=int(self.headers.get('Content-Length',0))
                if not 0<length<2_000_000:return self.send(400,'Tamaño de solicitud inválido')
                data=parse_qs(self.rfile.read(length).decode('utf-8'))
            except (ValueError,UnicodeDecodeError):return self.send(400,'Solicitud inválida')
            if data.get('csrf',[''])[0]!=token:return self.send(403,'Formulario no válido; vuelva al inicio')
            get=lambda key,default='':data.get(key,[default])[0]
            try:
                view='inventario'
                if self.path=='/movimiento':
                    movement(get('codigo'),get('tipo'),int(get('cantidad','0')),db)
                    message='Movimiento registrado'
                elif self.path=='/producto':
                    add_product(db,get('codigo'),get('nombre'),get('categoria'),int(get('precio')),int(get('stock')),int(get('minimo')))
                    message='Producto agregado'
                elif self.path=='/importar':
                    import pandas as pd
                    frame=validate_daily(pd.read_csv(io.StringIO(get('csv')), dtype={'codigo': str}))
                    from .pronostico import make_features,split_temporal
                    split_temporal(make_features(frame))
                    if not set(frame.codigo).issubset({r[0] for r in inventory(db)}):raise ValueError('Registre primero en el catálogo los códigos del CSV')
                    folder=ROOT/'datos/privados';folder.mkdir(parents=True,exist_ok=True)
                    temporary=folder/'ventas_diarias.tmp'
                    frame.to_csv(temporary,index=False)
                    temporary.replace(folder/'ventas_diarias.csv')
                    message='CSV validado y guardado. Entrene para actualizar el pronóstico.';view='datos'
                else:
                    import pandas as pd
                    private=(ROOT/'datos/privados/ventas_diarias.csv').exists()
                    path=ROOT/'datos'/('privados' if private else 'demo')/'ventas_diarias.csv'
                    if not path.exists():raise ValueError('Prepare el historial desde el notebook de proyecto o importe un CSV')
                    train_forecast(pd.read_csv(path, dtype={'codigo': str}),ROOT/'resultados'/('privados' if private else 'demo'),'CSV aportado' if private else 'SIMULADO - botillería ficticia')
                    message='Entrenamiento y comparación terminados';view='pronostico'
                return self.send(200,render(db,token,message,view))
            except (ValueError,KeyError,FileNotFoundError) as error:return self.send(400,render(db,token,str(error),error=True))
    return Handler
