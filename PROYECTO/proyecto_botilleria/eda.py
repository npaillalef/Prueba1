"""EDA trazable de UCI: descripción de entrenamiento y serie histórica contextual."""
from pathlib import Path
import hashlib
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from .pronostico import ROOT, make_features, split_temporal, save_json


def run(quiet=False):
    source = ROOT / 'datos/uci/ventas_diarias.csv'
    daily = pd.read_csv(source, dtype={'codigo': str}, parse_dates=['fecha'])
    train, val, test = split_temporal(make_features(daily))
    # Este EDA no usa validación/test para justificar transformaciones aprendidas.
    past = daily[daily.fecha <= train.fecha.max()].copy()
    folder = ROOT / 'figuras_resultados'
    folder.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 10, 'axes.spines.top': False,
        'axes.spines.right': False, 'figure.facecolor': 'white'})
    blue, teal, orange = '#173D50', '#087D83', '#BC631B'
    fig, axes = plt.subplots(1, 2, figsize=(11.5, 3.7))
    axes[0].hist(np.log1p(past.cantidad), bins=32, color=teal, edgecolor='white', linewidth=.5)
    axes[0].set(title='Distribución por producto y día (train)', xlabel='log(1 + unidades registradas)', ylabel='Número de registros')
    by_weekday = past.groupby(past.fecha.dt.dayofweek).cantidad.mean().reindex(range(7))
    axes[1].bar(['Lun', 'Mar', 'Mié', 'Jue', 'Vie', 'Sáb', 'Dom'], by_weekday, color=blue)
    axes[1].set(title='Media por día de semana (train)', xlabel='Día de la semana', ylabel='Unidades / producto / día')
    fig.tight_layout()
    fig.savefig(folder / 'uci_eda_train.png', dpi=180, bbox_inches='tight')
    plt.close(fig)
    totals = daily.groupby('fecha').cantidad.sum()
    fig, ax = plt.subplots(figsize=(11.5, 3.5))
    ax.plot(totals.index, totals.values, color=blue, linewidth=1, label='Ventas registradas de 24 productos')
    for boundary, label, color in [(val.fecha.min(), 'Inicio validación', teal), (test.fecha.min(), 'Inicio test', orange)]:
        ax.axvline(boundary, color=color, linestyle='--', label=label)
    ax.set(title='Historia UCI y cortes temporales (descriptivo)', xlabel='Fecha', ylabel='Unidades registradas / día')
    ax.legend(fontsize=8, loc='upper left')
    fig.autofmt_xdate()
    fig.tight_layout()
    fig.savefig(folder / 'uci_serie_particiones.png', dpi=180, bbox_inches='tight')
    plt.close(fig)
    summary = {'fuente': source.relative_to(ROOT).as_posix(), 'sha256_csv_normalizado_lf': hashlib.sha256(source.read_bytes().replace(b'\r\n', b'\n')).hexdigest(),
        'alcance': 'Estadísticas e histograma calculados solo hasta el último origen de entrenamiento; serie completa únicamente descriptiva.',
        'train_hasta': str(train.fecha.max().date()), 'n_productos': int(past.codigo.nunique()),
        'registros_train_eda': len(past), 'proporcion_ceros_train': float(past.cantidad.eq(0).mean()),
        'media_train': float(past.cantidad.mean()), 'mediana_train': float(past.cantidad.median()),
        'p95_train': float(past.cantidad.quantile(.95)), 'maximo_train': float(past.cantidad.max()),
        'media_por_dia_semana_train': {str(k): float(v) for k, v in by_weekday.items()},
        'interpretacion': [
            'Los ceros y la cola de la distribución justifican describir ventas registradas, no demanda satisfecha o perdida.',
            'La transformación log1p es coherente con asimetría y heterogeneidad; no se elige usando el error de test.',
            'El calendario del comercio británico debe interpretarse por separado del patrón viernes-domingo impuesto en la simulación.',
            'Picos y cambios de nivel son descriptivos; atribuir el fallo de la red a Navidad requiere pruebas adicionales.']}
    save_json(ROOT / 'resultados/uci/eda.json', summary)
    if not quiet:
        print(json.dumps(summary, ensure_ascii=False))
    return summary


if __name__ == '__main__':
    run()
