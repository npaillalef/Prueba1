"""Genera las fuentes .ipynb; ejecutar_notebooks.py prueba cada celda desde cero."""
import ast
import json
from pathlib import Path
import textwrap

ROOT=Path(__file__).resolve().parent
KERNEL='infb6052-314'


def md(s):return {'cell_type':'markdown','metadata':{},'source':textwrap.dedent(s).strip()}
def code(s):return {'cell_type':'code','metadata':{},'source':textwrap.dedent(s).strip(),'execution_count':None,'outputs':[]}


BOOT='''
import os, sys, json, time
from pathlib import Path
os.environ.update(OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1', MKL_NUM_THREADS='1')
ROOT = next(p for p in [Path.cwd(), *Path.cwd().parents] if (p/'PARTE 2').is_dir() and (p/'PROYECTO').is_dir())
EX, PR = ROOT/'PARTE 2', ROOT/'PROYECTO'
for p in [ROOT,EX,PR]:
    if str(p) not in sys.path: sys.path.insert(0,str(p))
assert sys.version_info[:2] == (3,14), 'Seleccione .venv con Python 3.14'
assert Path(sys.prefix).name == '.venv', 'Seleccione el kernel .venv'
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from IPython.display import display, Image, HTML
from notebook_utils import setup, hero, cards, note, show_table, show_fig, BLUE, TEAL, ORANGE
setup()
print('Kernel:', sys.executable)
print('Python:', sys.version.split()[0], '| Entorno aislado:', sys.prefix != sys.base_prefix)
'''


def write(path,cells):
    path=ROOT/path;path.parent.mkdir(parents=True,exist_ok=True)
    team=json.loads((ROOT/'equipo.json').read_text(encoding='utf-8'))
    if team.get('seccion'):
        cells[0]['source']+='\n\n**Herramientas de Ciencias de Datos · Sección '+str(team['seccion'])+'**'
    n={'nbformat':4,'nbformat_minor':5,'metadata':{'kernelspec':{'name':KERNEL,'display_name':'.venv (Python 3.14)','language':'python'},'language_info':{'name':'python','version':'3.14.4'},'vscode':{'interpreter':{'hash':''}}},'cells':cells}
    for i,c in enumerate(cells):
        c['id']=f'celda-{i:03d}'
        if c['cell_type']=='code' and (c['source']==textwrap.dedent(BOOT).strip() or c['source'].startswith('hero(') or c['source'].startswith('class MLP:')):
            c['metadata']['jupyter']={'source_hidden':True}
            c['metadata']['tags']=['ocultar_codigo']
    path.write_text(json.dumps(n,ensure_ascii=False,indent=1),encoding='utf-8')


index=[md('''
# INFB6052 · Empieza aquí
## Cuatro ejercicios y un proyecto que se pueden ejecutar y explicar

**Kernel:** selecciona `.venv (Python 3.14)` arriba a la derecha. Usa **Restart Kernel / Run All** antes del ensayo.

| Orden sugerido | Notebook | Qué mostrar |
|---|---|---|
| 1 | [E2 · Datos y ETL](PARTE%202/notebooks/E2_Datos_ETL.ipynb) | Datos, particiones y tres gráficos |
| 2 | [E1 · Red desde cero](PARTE%202/notebooks/E1_Red_desde_cero.ipynb) | Matemática, comprobaciones y entrenamiento |
| 3 | [E3 · Comparación](PARTE%202/notebooks/E3_Comparacion.ipynb) | Tres semillas, métricas y límites |
| 4 | [E4 · Integración](PARTE%202/notebooks/E4_Integracion.ipynb) | SQLite, reporte y actualización |
| 5 | [Proyecto · Ventas y pronóstico](PROYECTO/notebooks/Proyecto_Botilleria.ipynb) | Dos fuentes, regresión, evaluación y reposición |

Cada ejercicio tiene **A. Desarrollo · B. Ejecución · C. Análisis · D. Justificación**.
Las salidas guardadas provienen de ejecución real de las celdas. Los notebooks pueden volver a ejecutarse sin depender de variables de otro notebook.
'''),code(BOOT),code("hero('RUTA DE PRESENTACIÓN','Del dato a una decisión','Preparamos → entrenamos → comparamos → persistimos → mostramos.'); cards({'Ejercicios':'4','Python':'3.14','Modelo propio':'4–8–1','Proyecto':'Inventario + pronóstico'})"),md('''
### Guion para dos personas
Una persona explica datos y red propia; la otra presenta comparación e integración. Ambos deben comprender todas las partes. Para el proyecto, alternen problema, demostración y lectura crítica de resultados.

**Antes de mostrar:** ejecuta las celdas, colapsa las implementaciones largas si no las estás explicando y usa el índice de encabezados de VS Code. La fuente del modelo propio permanece visible en E1.

**Proyecto:** `PROYECTO/INICIAR_BOTILLERIA.bat` abre el panel local en http://127.0.0.1:8765. No inicies otra instancia si ese puerto ya está ocupado.

**Estado:** hay entrenamiento y evaluación de regresión sobre datos públicos y una simulación funcional. La validación comercial y los datos de una botillería asociada siguen pendientes.
''')]
write(Path('00_COMENZAR.ipynb'),index)

source=(ROOT/'PARTE 2/src/red_desde_cero.py').read_text(encoding='utf-8')
nodes=ast.parse(source)
parts={n.name:ast.get_source_segment(source,n) for n in nodes.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
e1=[md('# E1 · Red neuronal desde cero\n**Pregunta:** ¿podemos implementar y comprobar el aprendizaje de un MLP binario?'),code(BOOT),code("hero('E1 · DESARROLLO Y EVIDENCIA','Una red que podemos explicar','Cuatro entradas, una capa no lineal y una salida. Operaciones propias de Python dentro de Jupyter.')"),md(r'''
## A. Desarrollo
La arquitectura seleccionada es **4–8–1**, con **49 parámetros**. La capa oculta usa `tanh` y la salida usa sigmoide.

$$a=\tanh(W_1x+b_1),\quad z=W_2a+b_2,\quad p=\sigma(z)$$
$$L=\max(z,0)-yz+\log(1+e^{-|z|}),\quad \delta_{salida}=p-y$$

La pérdida es BCE estable desde el logit. Calculamos todos los gradientes con los pesos anteriores y después actualizamos los parámetros.
**Jupyter es el formato de presentación; la red mantiene las operaciones propias que exige la pauta.**
'''),code('import math, random\nfrom copy import deepcopy\n'+parts['sigmoid']+'\n\n'+parts['bce_logit']),code(parts['MLP']),md('### Comprobación matemática\nEl siguiente control compara derivadas analíticas y diferencias finitas en una red pequeña. Comprueba la implementación, no su generalización.'),code(parts['gradient_check']),code("check=gradient_check(); assert check['passed']; cards({'Gradientes':'Aprobados','Error máximo':f\"{check['max_absolute_error']:.2e}\"}); show_table(pd.DataFrame(check['checks']).head(8),{'analytic':'{:.6f}','numerical':'{:.6f}','absolute_error':'{:.2e}'})"),md('''
## B. Ejecución
Primero comprobamos XOR. Después preparamos los datos y seleccionamos 4 u 8 neuronas mediante validación. El test participa solo después de fijar la configuración.
'''),code('''
xor=MLP(d=2,h=6,learning_rate=.5,seed=17)
Xxor,yxor=[[0.,0.],[0.,1.],[1.,0.],[1.,1.]],[0,1,1,0]
xor.fit(Xxor,yxor,epochs=3000,batch_size=4)
assert xor.predict(Xxor)==yxor
show_table(pd.DataFrame({'x1':[0,0,1,1],'x2':[0,1,0,1],'real':yxor,'probabilidad':xor.predict_proba(Xxor),'predicha':xor.predict(Xxor)}),{'probabilidad':'{:.4f}'})
'''),code('''
from src.etl import run as preparar
from src.comun import load_split,binary_metrics,save_json
quality,manifest=preparar()
_,X,y=load_split('train'); _,Xv,yv=load_split('validation'); ids,Xt,yt=load_split('test')
candidates=[]; fitted=[]
for h in [4,8]:
    model=MLP(d=4,h=h,learning_rate=.1,seed=17)
    model.fit(X,y,Xv,yv,epochs=200,batch_size=64,patience=25)
    candidates.append({'neuronas':h,'BCE_validacion':model.best_validation_loss,'mejor_epoca':model.best_epoch})
    fitted.append(model)
chosen=min(range(len(candidates)),key=lambda i:candidates[i]['BCE_validacion'])
show_table(pd.DataFrame(candidates),{'BCE_validacion':'{:.6f}'})
model=fitted[chosen]
results=[]; models=[]
for seed in [17,29,43]:
    current=model if seed==17 else MLP(d=4,h=candidates[chosen]['neuronas'],learning_rate=.1,seed=seed).fit(X,y,Xv,yv)
    result=binary_metrics(yt,current.predict_proba(Xt))
    results.append({'semilla':seed,**result});models.append(current)
save_json(EX/'evidencias/notebooks/E1_resumen.json',results)
show_table(pd.DataFrame(results)[['semilla','accuracy','precision','recall','f1']],{k:'{:.4f}' for k in ['accuracy','precision','recall','f1']})
'''),code('''
fig,axes=plt.subplots(1,2,figsize=(12,4))
curve=pd.DataFrame(model.history)
axes[0].plot(curve.epoch,curve.train_loss,label='Entrenamiento',color=BLUE)
axes[0].plot(curve.epoch,curve.validation_loss,label='Validación',color=ORANGE)
axes[0].set(title='La pérdida a lo largo del entrenamiento',xlabel='Época',ylabel='BCE');axes[0].legend()
matrix=results[0]['confusion_matrix']; axes[1].imshow(matrix,cmap='Blues')
for i in range(2):
    for j in range(2):axes[1].text(j,i,str(matrix[i][j]),ha='center',va='center',fontsize=22,color='white' if matrix[i][j]>100 else BLUE)
axes[1].set(title='Test reservado · semilla 17',xticks=[0,1],yticks=[0,1],xlabel='Clase predicha',ylabel='Clase real');axes[1].grid(False)
fig.tight_layout();show_fig(fig)
'''),md('''
## C. Análisis
- Observa si train y validación bajan juntos o divergen. La parada conserva el estado de menor BCE de validación.
- Explica los errores de las tres semillas; un test perfecto en una ejecución no demuestra perfección universal.
- XOR es una prueba sintética de funcionamiento. Los datos reales reservados evalúan rendimiento.
- Las clases se denominan **0 y 1**; no inventamos su semántica.

## D. Justificación
La no linealidad permite separar patrones que una regla lineal no representa. La sigmoide es coherente con BCE y el umbral común 0,5. La escala se ajusta solo en entrenamiento. La semilla y el manifiesto permiten repetir las condiciones.

**Qué decir:** “Podemos seguir una predicción desde las cuatro entradas y explicar cómo cada derivada corrige el error”.
''')]
write(Path('PARTE 2/notebooks/E1_Red_desde_cero.ipynb'),e1)

e2=[md('# E2 · Datos, ETL y exploración\n**Pregunta:** ¿cómo convertimos la fuente en datos utilizables sin contaminar la evaluación?'),code(BOOT),code("hero('E2 · INGENIERÍA DE DATOS','Primero entender, después transformar','Fuente preservada, calidad cuantificada, particiones disjuntas y gráficos interpretables.')"),md('''
## A. Desarrollo
Fuente: [Banknote Authentication, UCI 267](https://archive.ics.uci.edu/dataset/267/banknote+authentication), Volker Lohweg (2012), CC BY 4.0.
Son estadísticas derivadas de imágenes mediante wavelets. Conservamos la copia bruta y asignamos IDs estables.
'''),code('''
from src.comun import FEATURES
raw=pd.read_csv(EX/'datos/brutos/data_banknote_authentication.txt',header=None,names=FEATURES+['clase'])
cards({'Registros':len(raw),'Características':4,'Ausentes':int(raw.isna().sum().sum()),'Duplicados':int(raw.duplicated().sum())})
show_table(raw.head(8),{c:'{:.3f}' for c in FEATURES})
'''),md('''
## B. Ejecución
El ETL valida esquema, tipos, clase y finitud. Agrupa filas idénticas antes de asignarlas a particiones; la media y la desviación se aprenden solo con train.
'''),code('''
from src.etl import run as ejecutar_etl
quality,manifest=ejecutar_etl()
partitions=pd.DataFrame([{'particion':name,'filas':v['n'],'clase0':v['class_counts']['0'],'clase1':v['class_counts']['1']} for name,v in manifest['partitions'].items()])
show_table(partitions)
ids=[set(v['ids']) for v in manifest['partitions'].values()]
assert not ids[0]&ids[1] and not ids[0]&ids[2] and not ids[1]&ids[2]
assert sum(map(len,ids))==len(raw)
print('Integridad de particiones: aprobada')
'''),code('''
fig,axes=plt.subplots(1,2,figsize=(12,4))
counts=raw.clase.value_counts().sort_index()
bars=axes[0].bar(['Clase 0','Clase 1'],counts,color=[BLUE,ORANGE]);axes[0].bar_label(bars);axes[0].set(title='Distribución de clases',ylabel='Registros')
im=axes[1].imshow(raw[FEATURES].corr(),vmin=-1,vmax=1,cmap='RdBu');axes[1].grid(False)
axes[1].set(xticks=range(4),yticks=range(4),xticklabels=FEATURES,yticklabels=FEATURES,title='Relaciones lineales')
plt.setp(axes[1].get_xticklabels(),rotation=25,ha='right');fig.colorbar(im,ax=axes[1],label='Correlación')
fig.tight_layout();show_fig(fig)
'''),code("display(Image(filename=str(EX/'figuras_resultados/e2_distribuciones.png'))); display(Image(filename=str(EX/'figuras_resultados/e2_relaciones.png')))"),code('''
train=pd.read_csv(EX/'datos/procesados/train.csv')
show_table(pd.DataFrame({'caracteristica':FEATURES,'media_train_original':manifest['mean_train'],'escala_train_original':manifest['scale_train_ddof0'],'media_train_transformada':train[FEATURES].mean().values}),{'media_train_original':'{:.4f}','escala_train_original':'{:.4f}','media_train_transformada':'{:.2e}'})
assert np.allclose(train[FEATURES].mean(),0,atol=1e-12)
'''),md('''
## C. Análisis
Las clases no están exactamente equilibradas. Los histogramas permiten comparar distribuciones; la dispersión y la correlación muestran asociaciones, sin demostrar causalidad. Las cuatro variables no tienen unidades verificadas en la ficha: se declara esa limitación.

Los duplicados se conservan juntos para evitar coincidencias idénticas entre train y test. Estandarizar facilita el entrenamiento sin cambiar etiquetas.

## D. Justificación
**ETL:** extraer, transformar en Python y cargar las tablas. **ELT:** cargar primero y transformar en el destino. Ajustar la escala antes de separar datos permitiría utilizar información del test. Por eso se guarda un manifiesto compartido por E1 y E3.

**Qué decir:** “La calidad y la separación de datos forman parte del experimento; una métrica alta no compensa una fuga de información”.
''')]
write(Path('PARTE 2/notebooks/E2_Datos_ETL.ipynb'),e2)

e3=[md('# E3 · Red propia frente a scikit-learn\n**Pregunta:** ¿cómo comparamos dos implementaciones bajo condiciones comunes?'),code(BOOT),code("hero('E3 · EXPERIMENTACIÓN','Comparar con el mismo test','Tres semillas por implementación, un manifiesto compartido y selección solo por validación.')"),md('''
## A. Desarrollo
Usamos MLPClassifier, activación tanh y SGD sin momentum. Compartimos datos, IDs, escala, arquitectura candidata, tasa, lotes, umbral y métricas. Las inicializaciones internas y el orden de las operaciones pueden diferir entre implementaciones.
'''),code('''
import inspect
from src.experimentos import train_library,SEEDS,CONFIGS,run as comparar
display(HTML('<details><summary>Ver entrenamiento de biblioteca con validación externa</summary><pre>'+__import__('html').escape(inspect.getsource(train_library))+'</pre></details>'))
show_table(pd.DataFrame(CONFIGS).rename(columns={'h':'neuronas','lr':'tasa'}))
'''),md('''
## B. Ejecución
Esta celda entrena realmente ambas implementaciones, guarda pesos/predicciones, y produce los artefactos comunes. Duración habitual: decenas de segundos en CPU.
'''),code('''
from src.etl import run as preparar
preparar()
started=time.perf_counter(); status=comparar(require_library=True)
print('Tiempo completo:',round(time.perf_counter()-started,2),'s')
metrics_df=pd.read_json(EX/'resultados/metricas.json')
show_table(metrics_df[['model','seed','accuracy','precision','recall','f1','train_seconds']],{c:'{:.4f}' for c in ['accuracy','precision','recall','f1','train_seconds']})
'''),code('''
summary=metrics_df[metrics_df.model!='mayoritaria'].groupby('model').agg(accuracy_media=('accuracy','mean'),F1_medio=('f1','mean'),F1_desviacion=('f1','std'),entrenamiento_s=('train_seconds','mean')).reset_index()
show_table(summary,{c:'{:.4f}' for c in summary.columns if c!='model'})
fig,axes=plt.subplots(1,2,figsize=(12,4))
for name,color in [('propia',BLUE),('sklearn',ORANGE)]:
    subset=metrics_df[metrics_df.model==name]
    axes[0].plot(subset.seed,subset.f1,'o-',label=name,color=color)
    axes[1].bar(name,subset.train_seconds.mean(),color=color)
axes[0].set(title='Variabilidad entre inicializaciones',xlabel='Semilla',ylabel='F1 clase 1',ylim=(.97,1.005),xticks=SEEDS);axes[0].legend()
axes[1].set(title='Tiempo observado en este equipo',ylabel='Segundos de entrenamiento')
fig.tight_layout();show_fig(fig)
'''),md('''
## C. Análisis
La línea base permite interpretar el aporte del aprendizaje. Comparamos medias y dispersión de las tres semillas, no solo la ejecución más favorable. Un tiempo de este equipo no acredita superioridad general.

## D. Justificación
El protocolo común controla variables importantes, pero una misma semilla no hace idénticos dos algoritmos. La implementación propia ayuda a entender y verificar el aprendizaje; una biblioteca aporta mantenimiento y una implementación especializada.

**Qué decir:** “La comparación es defendible porque fijamos el protocolo antes de mirar el test y conservamos las salidas de todas las semillas”.
''')]
write(Path('PARTE 2/notebooks/E3_Comparacion.ipynb'),e3)

e4=[md('# E4 · Integración analítica y decisión tecnológica\n**Pregunta:** ¿cómo convertimos predicciones en un reporte que se puede actualizar?'),code(BOOT),code("hero('E4 · INTEGRACIÓN','De un CSV a un reporte persistente','Validación → transacción SQLite → consulta → HTML. Repetición sin duplicados y actualización verificable.')"),md('''
## A. Desarrollo
La clave de una predicción es **modelo + semilla + record_id**. Se validan esquema, IDs, etiquetas, probabilidad y umbral antes de cargar. La instantánea se reemplaza dentro de una transacción.
'''),code('''
import sqlite3,tempfile,hashlib
from contextlib import closing
from src.integracion import load_report,run as integrar
predictions=pd.read_csv(EX/'resultados/predicciones_test.csv')
cards({'Predicciones':len(predictions),'Grupos':predictions[['model','seed']].drop_duplicates().shape[0],'Test por grupo':predictions.record_id.nunique()})
show_table(predictions.head(8),{'p_clase1':'{:.5f}'})
'''),md('''
## B. Ejecución
La prueba de repetición y actualización usa una base temporal; no modifica las predicciones originales. También se regenera el reporte persistente de la entrega.
'''),code('''
evidence=integrar()
with tempfile.TemporaryDirectory() as tmp:
    folder=Path(tmp);db=folder/'test.sqlite';report=folder/'reporte.html'
    a=load_report(EX/'resultados/predicciones_test.csv',db,report)
    b=load_report(EX/'resultados/predicciones_test.csv',db,report)
    assert a==b
    changed=predictions.copy();changed.loc[0,'nota']='actualizacion_en_jupyter'
    changed.to_csv(folder/'cambio.csv',index=False)
    c=load_report(folder/'cambio.csv',db,report)
    assert c['rows']==a['rows'] and c['report_sha256']!=a['report_sha256']
    with closing(sqlite3.connect(db)) as con:
        sql_summary=pd.read_sql_query('SELECT modelo,semilla,COUNT(*) registros,SUM(real=predicha)*1.0/COUNT(*) accuracy FROM predicciones GROUP BY modelo,semilla',con)
show_table(sql_summary,{'accuracy':'{:.4f}'})
cards({'Repetición':'Sin duplicados','Cambio de nota':'Reporte actualizado','Filas conservadas':a['rows']})
'''),code("display(HTML((EX/'reportes/reporte_clasificacion.html').read_text(encoding='utf-8')))"),md('''
## C. Análisis
Idempotencia significa que repetir la misma entrada produce el mismo resultado sin duplicar registros. El cambio de metadato modifica el reporte conservando etiquetas y probabilidades. La base permite consultar por modelo y semilla.

## D. Justificación
| Responsabilidad | Implementación local | Diseño comercial equivalente |
|---|---|---|
| Preparación y modelo | Python | Proceso Python administrado |
| Ingesta y coordinación | Scripts | Data Factory |
| Persistencia | SQLite | Azure SQL |
| Reporte | HTML y gráficos | Power BI |

La alternativa comercial se evalúa por costo total, permisos, integración y mantenimiento. Es un diseño documental; los servicios de pago no se contrataron ni ejecutaron. Para la demostración local, SQLite reduce componentes y permite transacciones.

**Qué decir:** “El valor del flujo es que podemos repetirlo y demostrar qué cambió, con datos persistidos y un reporte verificable”.
''')]
write(Path('PARTE 2/notebooks/E4_Integracion.ipynb'),e4)

project=[md('# Proyecto · Botillería, datos y pronóstico\n**De una propuesta a un flujo funcional con evaluación reproducible.**'),code(BOOT),code("hero('PROYECTO · AVANCE EJECUTABLE','Inventario + pronóstico de siete días','Operación local, datos trazables, comparación temporal y decisiones de reposición revisables.')"),md('''
## 1. Qué está implementado
Catálogo, compras, ventas, historial, exportación, importación de ventas diarias, entrenamiento, comparación con referencias y pronóstico integrado al stock.

Se mantienen dos dominios separados:
- **Demostración de botillería:** historial simulado de los productos ficticios P001–P030. Sirve para probar integración.
- **Experimento UCI 352:** ventas abiertas de un comercio británico. Sirve para evaluar regresión en datos observados de otro dominio.

La validación con una botillería real sigue pendiente. Ningún resultado de simulación o UCI acredita beneficio comercial local.
'''),code('''
from proyecto_botilleria.datos_ventas import demo_daily
from proyecto_botilleria.pronostico import make_features,split_temporal,train_forecast,replenishment
demo=demo_daily()
uci=pd.read_csv(PR/'datos/uci/ventas_diarias.csv')
quality=json.loads((PR/'datos/uci/fuente.json').read_text(encoding='utf-8'))
cards({'Demo: productos':demo.codigo.nunique(),'Demo: días':demo.fecha.nunique(),'UCI: registros fuente':f"{quality['raw_rows']:,}",'UCI: productos':uci.codigo.nunique()})
show_table(pd.DataFrame([{'fuente':'Simulada','filas_diarias':len(demo),'dominio':'Botillería ficticia'},{'fuente':'UCI 352','filas_diarias':len(uci),'dominio':'Comercio británico'}]))
note(quality['zero_policy'])
'''),code('''
fig,axes=plt.subplots(1,2,figsize=(12,4))
for ax,data,title in [(axes[0],demo,'Historia simulada'),(axes[1],uci,'Ventas públicas UCI')]:
    totals=data.groupby('fecha').cantidad.sum()
    ax.plot(pd.to_datetime(totals.index),totals.values,color=TEAL,lw=1)
    ax.set(title=title,xlabel='Fecha',ylabel='Unidades registradas');ax.tick_params(axis='x',rotation=25)
fig.tight_layout();show_fig(fig)
'''),md('''
## 2. Features y separación temporal
Origen t: se usan ventas hasta t. Etiqueta: suma de ventas entre t+1 y t+7. Las entradas incluyen suma de 7 días, media y dispersión de 28 días, semana previa, calendario y producto.
Se descartan los orígenes cuyas etiquetas crucen la siguiente partición. La selección de productos UCI usa solo el primer 50% de las fechas, dentro de entrenamiento.
'''),code('''
features=make_features(demo)
tr,va,te=split_temporal(features)
assert tr.fin_objetivo.max()<va.fecha.min() and va.fin_objetivo.max()<te.fecha.min()
show_table(pd.DataFrame([{'particion':name,'filas':len(f),'desde':str(f.fecha.min().date()),'hasta_origen':str(f.fecha.max().date()),'fin_etiqueta':str(f.fin_objetivo.max().date())} for name,f in [('train',tr),('validacion',va),('test',te)]]))
show_table(features[['fecha','codigo','suma7','media28','objetivo7']].head(8),{'media28':'{:.2f}'})
'''),md('''
## 3. Entrenar y comparar realmente
Se entrenan dos MLP con transformaciones ajustadas solo en train y parada por validación temporal externa. Se comparan con repetir últimos 7 días y promediar 28 días. El método se elige con validación, antes de consultar test. MAE y RMSE se expresan en unidades.
'''),code('''
demo_result=train_forecast(demo,PR/'resultados/demo','SIMULADO - botillería ficticia')
uci_result=train_forecast(uci,PR/'resultados/uci','UCI Online Retail - comercio británico')
for name,result in [('Demostración simulada',demo_result),('Comercio abierto UCI',uci_result)]:
    display(HTML('<h3>'+name+'</h3>'))
    show_table(pd.DataFrame(result['test']),{'mae':'{:.2f}','rmse':'{:.2f}','wape':'{:.2%}'})
    selected=result['manifest']['modelo_seleccionado']
    best_test=min(result['test'],key=lambda x:x['mae'])['modelo']
    note(f'Selección fijada por validación: {selected}. Menor MAE observado en test: {best_test}. El test no se utiliza para volver a seleccionar ni ajustar el modelo.')
'''),code('''
fig,axes=plt.subplots(1,2,figsize=(12,4))
for ax,result,title in [(axes[0],demo_result,'Demostración simulada'),(axes[1],uci_result,'Comercio abierto UCI')]:
    t=pd.DataFrame(result['test'])
    bars=ax.bar(t.modelo,t.mae,color=[ORANGE if s else BLUE for s in t.seleccionado]);ax.bar_label(bars,fmt='%.1f',padding=3)
    ax.set(title=title,ylabel='MAE en test (unidades)');ax.tick_params(axis='x',rotation=15)
fig.tight_layout();show_fig(fig)
'''),code('''
pred=pd.read_csv(PR/'resultados/uci/predicciones_test.csv')
item=pred.codigo.astype(str).iloc[0]
one=pred[pred.codigo.astype(str)==item]
fig,ax=plt.subplots(figsize=(12,4))
ax.plot(pd.to_datetime(one.fecha),one.objetivo7,label='Ventas observadas próximos 7 días',color=BLUE)
ax.plot(pd.to_datetime(one.fecha),one[uci_result['manifest']['modelo_seleccionado']],label='Método elegido por validación',color=ORANGE)
ax.set(title=f'Pronóstico histórico UCI · producto {item}',ylabel='Unidades en 7 días',xlabel='Fecha de origen');ax.legend();show_fig(fig)
'''),md('''
## 4. Integrar pronóstico y reposición
La demo utiliza únicamente su propio historial simulado. El experimento UCI permanece separado del inventario y de los precios ficticios CLP.

Compra sugerida = máximo(0, techo(pronóstico7 / 7 × (plazo + revisión) + seguridad) − stock − pedidos pendientes).
La extensión del horizonte supone tasa diaria constante. Los parámetros y la decisión final requieren revisión humana.
'''),code('''
forecast=pd.read_csv(PR/'resultados/demo/pronostico.csv')
forecast['stock_ejemplo']=12
forecast['compra_sugerida']=forecast.pronostico7.apply(lambda x:replenishment(12,x,safety=5,pending=0,lead_days=2,review_days=5))
show_table(forecast[['codigo','desde','hasta','pronostico7','modelo','stock_ejemplo','compra_sugerida']].head(10),{'pronostico7':'{:.1f}'})
'''),md('''
## 5. Demostración y próximos siete días
1. Abrir el panel local y registrar una compra de 5 y una venta de 2.
2. Revisar el historial y exportar CSV.
3. Mostrar el pronóstico, sus fechas de corte, el método elegido y la sugerencia de compra.
4. Abrir evaluación y explicar cuándo una referencia sencilla supera a la red.
5. Cuando exista un CSV propio, validarlo y entrenar sin mezclarlo con la simulación ni con UCI.

**Pendientes humanos:** confirmar carrera/sección y pauta final, revisar aportes reales, ensayar ambos integrantes y conseguir datos de negocio para validación comercial. La semana disponible se usa para revisión y defensa; no se promete una mejora comercial sin datos.

**Fuentes:** [UCI Online Retail](https://archive.ics.uci.edu/dataset/352/online+retail), Daqing Chen (2015), CC BY 4.0. No se leen identificadores de clientes. Los CSV diarios agregados y el manifiesto están incluidos para ejecutar sin descargar el Excel de nuevo.
''')]
write(Path('PROYECTO/notebooks/Proyecto_Botilleria.ipynb'),project)
print('Generados: índice + E1-E4 + proyecto')
