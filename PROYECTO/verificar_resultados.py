"""Contrasta modelos, predicciones, métricas y particiones del proyecto sin reentrenar."""
from datetime import datetime, timezone
from pathlib import Path
import hashlib
import json
import os
import subprocess
import sys
import joblib
import numpy as np
import pandas as pd
from proyecto_botilleria.pronostico import FEATURES, NUMERIC, make_features, split_temporal, validate_daily

ROOT = Path(__file__).resolve().parent


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def main():
    domains = {}
    for domain in ['demo', 'uci']:
        folder = ROOT / 'resultados' / domain
        data = validate_daily(pd.read_csv(ROOT / 'datos' / domain / 'ventas_diarias.csv', dtype={'codigo': str}))
        train, val, test = split_temporal(make_features(data))
        manifest = read(folder / 'manifiesto.json')
        assert manifest['sha256_diario'] == hashlib.sha256(data.to_csv(index=False, lineterminator='\n').encode()).hexdigest()
        assert train.fin_objetivo.max() < val.fecha.min() and val.fin_objetivo.max() < test.fecha.min()
        predictions = pd.read_csv(folder / 'predicciones_test.csv', dtype={'codigo': str}, parse_dates=['fecha'])
        assert predictions.codigo.tolist() == test.codigo.tolist()
        assert predictions.fecha.tolist() == test.fecha.tolist()
        np.testing.assert_allclose(predictions.objetivo7, test.objetivo7, rtol=0, atol=1e-9)
        anchors = sorted(predictions.fecha.unique())[::7]
        for filename, subset in [('metricas.json', predictions), ('metricas_semanales.json', predictions[predictions.fecha.isin(anchors)])]:
            for row in read(folder / filename):
                error = subset.objetivo7.to_numpy() - subset[row['modelo']].to_numpy()
                expected = {'mae': float(np.abs(error).mean()), 'rmse': float(np.sqrt(np.square(error).mean())),
                    'wape': float(np.abs(error).sum() / subset.objetivo7.sum()), 'n': len(subset)}
                for key, value in expected.items():
                    np.testing.assert_allclose(row[key], value, rtol=1e-10, atol=1e-9)
        validation = read(folder / 'validacion.json')
        selected = min((row for row in validation if row['seleccionable']), key=lambda row: row['mae_validacion'])['modelo']
        assert selected == manifest['modelo_seleccionado']
        bundle = joblib.load(folder / 'modelo.joblib')  # Solo artefactos propios del repositorio.
        assert bundle['winner'] == selected
        np.testing.assert_allclose(bundle['pre'].named_transformers_['numericas'].mean_, train[NUMERIC].mean().to_numpy())
        predicted = np.maximum(0, np.expm1(np.clip(bundle['mlp'].predict(bundle['pre'].transform(test[FEATURES])), 0, 15)))
        np.testing.assert_allclose(predicted, predictions[bundle['mlp_name']], rtol=1e-9, atol=1e-8)
        forecast = pd.read_csv(folder / 'pronostico.csv')
        assert forecast.modelo.eq(selected).all()
        assert len(forecast) == data.codigo.nunique()
        domains[domain] = {'passed': True, 'selected_by_validation': selected,
            'n_test': len(test), 'n_weekly': len(predictions[predictions.fecha.isin(anchors)]),
            'daily_sha256': manifest['sha256_diario']}
    # Un hash reproducible debe resistir cambios del orden aleatorio de sets entre procesos.
    probe = "import hashlib,pandas as pd; from proyecto_botilleria.pronostico import validate_daily; d=pd.DataFrame({'fecha':['2026-01-01'],'codigo':['001'],'cantidad':[3]}); print(hashlib.sha256(validate_daily(d).to_csv(index=False).encode()).hexdigest())"
    hashes = [subprocess.check_output([sys.executable, '-c', probe], cwd=ROOT,
        env={**os.environ, 'PYTHONHASHSEED': seed, 'PYTHONDONTWRITEBYTECODE': '1'}, text=True).strip() for seed in ['1', '2']]
    assert hashes[0] == hashes[1]
    report = {'passed': True, 'utc': datetime.now(timezone.utc).isoformat(), 'python': sys.version,
        'kernel': sys.executable, 'domains': domains, 'hash_independent_of_pythonhashseed': True,
        'scope': 'Recalcula métricas desde predicciones, compara etiquetas contra fuente diaria, comprueba escala ajustada en train y predicción del modelo persistido.'}
    target = ROOT / 'evidencias/verificacion_resultados_final.json'
    target.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(report, ensure_ascii=False))


if __name__ == '__main__':
    main()
