"""Prepara dos experimentos separados; todos los resultados quedan en resultados/."""
import argparse
from pathlib import Path
import pandas as pd
from proyecto_botilleria.datos_ventas import demo_daily, prepare_uci
from proyecto_botilleria.pronostico import ROOT, train_forecast, save_json


def run(include_uci=True):
    demo=demo_daily()
    results={'demo':train_forecast(demo,ROOT/'resultados/demo','SIMULADO - botillería ficticia')}
    if include_uci:
        prepared=ROOT/'datos/uci/ventas_diarias.csv'
        if prepared.exists():
            uci=pd.read_csv(prepared)
        else:
            source=ROOT/'datos/brutos/Online Retail.xlsx'
            if not source.exists():
                raise FileNotFoundError('Descargue UCI 352 o conserve el CSV agregado incluido en datos/uci/.')
            uci,_=prepare_uci(source)
        results['uci']=train_forecast(uci,ROOT/'resultados/uci','UCI Online Retail - comercio británico')
    summary={name:{'modelo':r['manifest']['modelo_seleccionado'],'metricas_test':r['test']} for name,r in results.items()}
    save_json(ROOT/'evidencias/avance_predictivo.json',summary)
    print(summary)
    return results


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--solo-demo',action='store_true')
    args=parser.parse_args()
    run(not args.solo_demo)
