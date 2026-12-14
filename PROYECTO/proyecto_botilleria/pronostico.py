"""Pronóstico de siete días con separación temporal y selección por validación.

Dos dominios separados: demostración sintética de botillería y comercio público UCI.
Ningún ajuste utiliza el test. Los modelos se persisten solo desde este proceso local.
"""
from __future__ import annotations

import hashlib
import json
import math
import warnings
from copy import deepcopy
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.neural_network import MLPRegressor
from sklearn.preprocessing import OneHotEncoder, StandardScaler

ROOT = Path(__file__).resolve().parents[1]
NUMERIC = ['suma7', 'media28', 'std28', 'semana_anterior', 'dia_sin', 'dia_cos', 'mes_sin', 'mes_cos']
FEATURES = NUMERIC + ['codigo']
HORIZON = 7


def save_json(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False), encoding='utf-8')


def validate_daily(frame):
    required = ['fecha', 'codigo', 'cantidad']
    if not set(required).issubset(frame.columns):
        raise ValueError('CSV requerido: fecha,codigo,cantidad; una fila por producto y día')
    data = frame[required].copy()
    if data.empty or data.isna().any().any():
        raise ValueError('Datos vacíos o valores ausentes')
    data['fecha'] = pd.to_datetime(data.fecha, errors='raise').dt.normalize()
    data['codigo'] = data.codigo.astype(str).str.strip()
    data['cantidad'] = pd.to_numeric(data.cantidad, errors='raise')
    if data.empty or data.isna().any().any() or (data.codigo == '').any():
        raise ValueError('Datos vacíos, códigos vacíos o valores ausentes')
    if not np.isfinite(data.cantidad).all() or (data.cantidad < 0).any():
        raise ValueError('Las cantidades diarias deben ser finitas y no negativas')
    if data.duplicated(['fecha', 'codigo']).any():
        raise ValueError('Hay días/productos repetidos: agregue las transacciones antes de importar')
    return data.sort_values(['codigo', 'fecha']).reset_index(drop=True)


def make_features(frame, include_target=True):
    """Origen t incluye observaciones hasta t; etiqueta suma t+1,...,t+7."""
    daily = validate_daily(frame)
    all_dates = pd.date_range(daily.fecha.min(), daily.fecha.max(), freq='D')
    items = []
    for code, group in daily.groupby('codigo', sort=True):
        # CSV importado debe declarar cada día: no se imputan ausencias silenciosamente.
        if not group.fecha.reset_index(drop=True).equals(pd.Series(all_dates)):
            raise ValueError(f'{code}: calendario incompleto; declare ceros de forma explícita')
        s = group.set_index('fecha').cantidad.reindex(all_dates)
        f = pd.DataFrame({'fecha': all_dates, 'codigo': code})
        f['suma7'] = s.rolling(7, min_periods=7).sum().to_numpy()
        f['media28'] = s.rolling(28, min_periods=28).mean().to_numpy()
        f['std28'] = s.rolling(28, min_periods=28).std(ddof=0).to_numpy()
        f['semana_anterior'] = s.shift(7).rolling(7, min_periods=7).sum().to_numpy()
        f['dia_sin'] = np.sin(2 * np.pi * all_dates.dayofweek / 7)
        f['dia_cos'] = np.cos(2 * np.pi * all_dates.dayofweek / 7)
        f['mes_sin'] = np.sin(2 * np.pi * (all_dates.month - 1) / 12)
        f['mes_cos'] = np.cos(2 * np.pi * (all_dates.month - 1) / 12)
        if include_target:
            # Suma explícita: evita desplazar el horizonte o incluir el propio día t.
            f['objetivo7'] = pd.concat([s.shift(-i) for i in range(1, 8)], axis=1).sum(axis=1, min_count=7).to_numpy()
            f['fin_objetivo'] = f.fecha + pd.Timedelta(days=7)
        items.append(f.dropna().copy())
    return pd.concat(items, ignore_index=True).sort_values(['fecha', 'codigo']).reset_index(drop=True)


def split_temporal(features):
    dates = sorted(features.fecha.unique())
    if len(dates) < 90:
        raise ValueError('Se requieren al menos 90 orígenes diarios completos después de las ventanas')
    v_start, t_start = pd.Timestamp(dates[int(len(dates)*.6)]), pd.Timestamp(dates[int(len(dates)*.8)])
    train = features[(features.fecha < v_start) & (features.fin_objetivo < v_start)].copy()
    val = features[(features.fecha >= v_start) & (features.fecha < t_start) & (features.fin_objetivo < t_start)].copy()
    test = features[features.fecha >= t_start].copy()
    assert train.fin_objetivo.max() < val.fecha.min()
    assert val.fin_objetivo.max() < test.fecha.min()
    return train, val, test


def metrics(y, pred):
    y, pred = np.asarray(y, dtype=float), np.maximum(0, np.asarray(pred, dtype=float))
    error = y-pred
    return {'mae': float(np.abs(error).mean()), 'rmse': float(np.sqrt((error**2).mean())),
            'wape': float(np.abs(error).sum()/y.sum()) if y.sum() > 0 else None, 'n': len(y)}


def train_forecast(daily, output_dir, dataset_name, seed=2026):
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    daily = validate_daily(daily)
    features = make_features(daily)
    train, val, test = split_temporal(features)
    pre = ColumnTransformer([
        ('numericas', StandardScaler(), NUMERIC),
        ('producto', OneHotEncoder(handle_unknown='ignore', sparse_output=False), ['codigo']),
    ])
    X = pre.fit_transform(train[FEATURES])
    Xv, Xt = pre.transform(val[FEATURES]), pre.transform(test[FEATURES])
    # Log1p controla escala y asimetría; inversa antes de comparar MAE en unidades.
    y = np.log1p(train.objetivo7.to_numpy())
    candidates, models, curves = [], [], []
    for hidden, alpha in [((16,), .01), ((32, 16), .1)]:
        model = MLPRegressor(hidden_layer_sizes=hidden, activation='relu', solver='adam',
                             alpha=alpha, learning_rate_init=.005, batch_size=min(128,len(train)),
                             random_state=seed, max_iter=1, early_stopping=False, shuffle=True)
        best, best_mae, stale, history = None, math.inf, 0, []
        with warnings.catch_warnings():
            warnings.simplefilter('ignore', UserWarning)
            for epoch in range(1, 181):
                model.partial_fit(X, y)
                pv = np.maximum(0, np.expm1(np.clip(model.predict(Xv), 0, 15)))
                score = metrics(val.objetivo7, pv)['mae']
                history.append({'epoca': epoch, 'perdida_log_train': float(model.loss_), 'mae_validacion': score})
                if score < best_mae - 1e-5:
                    best, best_mae, stale = deepcopy(model), score, 0
                else:
                    stale += 1
                if stale >= 25:
                    break
        candidates.append({'modelo': 'MLP '+str(hidden), 'hidden': list(hidden), 'alpha': alpha, 'mae_validacion': best_mae, 'epocas': len(history)})
        models.append(best)
        curves.append(history)
    best_idx = min(range(len(candidates)), key=lambda i: candidates[i]['mae_validacion'])
    best_model = models[best_idx]
    baseline_v = {'Ultimos 7 dias': val.suma7.to_numpy(), 'Promedio 28 dias': val.media28.to_numpy()*7}
    baseline_t = {'Ultimos 7 dias': test.suma7.to_numpy(), 'Promedio 28 dias': test.media28.to_numpy()*7}
    validation = [{**c, 'seleccionable': False} for c in candidates]
    for name, pv in baseline_v.items():
        validation.append({'modelo': name, 'mae_validacion': metrics(val.objetivo7,pv)['mae'], 'seleccionable': True})
    winner_mlp = candidates[best_idx]['modelo']
    validation[best_idx]['seleccionable'] = True
    winner = min((x for x in validation if x['seleccionable']), key=lambda x: x['mae_validacion'])['modelo']
    preds = dict(baseline_t)
    preds[winner_mlp] = np.maximum(0, np.expm1(np.clip(best_model.predict(Xt),0,15)))
    evaluation = [{'modelo': name, **metrics(test.objetivo7, prediction), 'seleccionado': name == winner} for name, prediction in preds.items()]
    predictions = test[['fecha','codigo','objetivo7']].copy()
    for name, prediction in preds.items():
        predictions[name] = prediction
    predictions.to_csv(out/'predicciones_test.csv',index=False)
    # Un origen por semana para una lectura con menor solapamiento de etiquetas.
    anchors = sorted(test.fecha.unique())[::7]
    mask = test.fecha.isin(anchors)
    weekly = [{'modelo': name, **metrics(test.loc[mask,'objetivo7'], prediction[mask.to_numpy()])} for name,prediction in preds.items()]
    manifest = {'horizonte_dias': 7, 'semilla': seed, 'features': FEATURES, 'dataset': dataset_name,
                'politica': 'Escala/one-hot/log-target ajustados en train. Selección por MAE de validación. Test reservado.',
                'separacion': 'fin de etiquetas de train < inicio de validación; fin de validación < inicio test',
                'particiones': {name:{'n':len(f),'desde':str(f.fecha.min().date()),'hasta':str(f.fecha.max().date()),'fin_etiqueta':str(f.fin_objetivo.max().date())} for name,f in [('train',train),('validacion',val),('test',test)]},
                'sha256_diario': hashlib.sha256(daily.to_csv(index=False, lineterminator='\n').encode()).hexdigest(), 'modelo_seleccionado': winner}
    save_json(out/'validacion.json', validation)
    save_json(out/'metricas.json', evaluation)
    save_json(out/'metricas_semanales.json', weekly)
    save_json(out/'manifiesto.json', manifest)
    save_json(out/'curvas.json', {candidates[i]['modelo']:h for i,h in enumerate(curves)})
    bundle = {'pre':pre, 'mlp':best_model, 'mlp_name':winner_mlp, 'winner':winner, 'dataset':dataset_name, 'features':FEATURES}
    joblib.dump(bundle,out/'modelo.joblib')
    latest = make_features(daily, include_target=False)
    latest = latest[latest.fecha == daily.fecha.max()].copy()
    latest['mlp'] = np.maximum(0,np.expm1(np.clip(best_model.predict(pre.transform(latest[FEATURES])),0,15)))
    latest['pronostico7'] = latest['mlp'] if winner == winner_mlp else latest.suma7 if winner == 'Ultimos 7 dias' else latest.media28*7
    latest['modelo'] = winner
    latest['desde'] = (latest.fecha+pd.Timedelta(days=1)).dt.date.astype(str)
    latest['hasta'] = (latest.fecha+pd.Timedelta(days=7)).dt.date.astype(str)
    latest[['codigo','fecha','desde','hasta','pronostico7','mlp','modelo']].to_csv(out/'pronostico.csv',index=False)
    return {'manifest':manifest,'validation':validation,'test':evaluation,'forecast':latest}


def replenishment(stock, forecast7, safety=5, pending=0, lead_days=2, review_days=5):
    if any(not math.isfinite(float(x)) or x < 0 for x in [stock,forecast7,safety,pending,lead_days,review_days]):
        raise ValueError('Los parámetros de reposición deben ser finitos y no negativos')
    # Aproximación de tasa diaria constante, declarada para horizontes distintos de siete días.
    target = math.ceil(forecast7/7*(lead_days+review_days)+safety)
    return max(0, target-stock-pending)
