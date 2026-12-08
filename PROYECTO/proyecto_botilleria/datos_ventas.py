"""Fuentes separadas y trazabilidad: simulación funcional y ventas abiertas de UCI."""
import hashlib
from pathlib import Path
import numpy as np
import pandas as pd
from .pronostico import ROOT, save_json


def demo_daily(seed=2026, days=365):
    """Historial SINTÉTICO: no representa ventas de ninguna botillería real."""
    rng=np.random.default_rng(seed)
    dates=pd.date_range(end='2026-12-07',periods=days)
    rows=[]
    for i in range(30):
        base=2+(i%7)*.6
        weekly=np.where(dates.dayofweek>=4,1.8, .85)
        trend=1+np.arange(days)/days*.25
        quantity=rng.poisson(base*weekly*trend)
        rows.extend({'fecha':d,'codigo':f'P{i+1:03d}','cantidad':int(q)} for d,q in zip(dates,quantity))
    data=pd.DataFrame(rows)
    folder=ROOT/'datos/demo'
    folder.mkdir(parents=True,exist_ok=True)
    data.to_csv(folder/'ventas_diarias.csv',index=False)
    save_json(folder/'fuente.json', {'tipo':'SIMULADO','semilla':seed,'productos':30,'dias':days,
        'alcance':'Prueba funcional del flujo de botillería; no acredita ventas, demanda ni beneficios reales.'})
    return data


def prepare_uci(path, top_n=24):
    path=Path(path)
    frame=pd.read_excel(path,usecols=['InvoiceNo','StockCode','Description','Quantity','InvoiceDate','UnitPrice','Country'])
    quality={'source':'https://archive.ics.uci.edu/dataset/352/online+retail','doi':'10.24432/C5BW33',
        'author':'Daqing Chen (2015)','license':'CC BY 4.0','tipo':'COMERCIO REAL ABIERTO - REINO UNIDO',
        'raw_rows':len(frame),'raw_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),
        'limitacion':'Comercio británico de otro dominio. No son ventas de alcohol en Chile. Sin inventario para estimar demanda perdida.'}
    valid=(~frame.InvoiceNo.astype(str).str.upper().str.startswith('C') & (frame.Quantity>0) & (frame.UnitPrice>0)
           & frame.InvoiceDate.notna() & frame.StockCode.astype(str).str.match(r'^\d{5}[A-Za-z]?$') & (frame.Country=='United Kingdom'))
    quality['excluded_rows']=int((~valid).sum())
    frame=frame.loc[valid].copy()
    quality['duplicate_rows_removed']=int(frame.duplicated().sum())
    frame=frame.drop_duplicates()
    frame['fecha']=pd.to_datetime(frame.InvoiceDate).dt.normalize()
    # Se excluye la última fecha de captura potencialmente incompleta.
    end=frame.fecha.max()-pd.Timedelta(days=1)
    start=frame.fecha.min()
    dates=pd.date_range(start,end)
    selection_end=dates[int(len(dates)*.5)]
    past=frame[frame.fecha <= selection_end]
    stats=past.groupby('StockCode').agg(dias=('fecha','nunique'),unidades=('Quantity','sum'))
    chosen=stats[stats.dias>=40].sort_values(['unidades'],ascending=False).head(top_n).index.astype(str)
    frame['StockCode']=frame.StockCode.astype(str)
    selected=frame[(frame.StockCode.isin(chosen)) & (frame.fecha<=end)]
    grouped=selected.groupby(['StockCode','fecha']).Quantity.sum()
    index=pd.MultiIndex.from_product([chosen,dates],names=['codigo','fecha'])
    daily=grouped.reindex(index,fill_value=0).rename('cantidad').reset_index()[['fecha','codigo','cantidad']]
    descriptions=past.assign(StockCode=past.StockCode.astype(str)).dropna(subset=['Description']).groupby('StockCode').Description.last()
    catalog=pd.DataFrame({'codigo':chosen,'nombre':[str(descriptions.get(c,c)).strip() for c in chosen]})
    quality.update({'products':len(chosen),'days':len(dates),'daily_rows':len(daily),'desde':str(start.date()),'hasta':str(end.date()),
        'selection_until':str(selection_end.date()),'selection_rule':'Top unidades entre productos con >=40 días activos, usando solo primer 50% del calendario, dentro de train.',
        'zero_policy':'Producto sin transacción diaria se completa con 0 ventas registradas; no equivale a demanda 0 ni certifica apertura o stock.',
        'personal_data':'No se leen ni se conservan identificadores de clientes.'})
    folder=ROOT/'datos/uci'
    folder.mkdir(parents=True,exist_ok=True)
    daily.to_csv(folder/'ventas_diarias.csv',index=False)
    catalog.to_csv(folder/'catalogo.csv',index=False)
    save_json(folder/'fuente.json',quality)
    return daily,quality
