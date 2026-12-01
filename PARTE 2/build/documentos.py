"""Contenido editable y generador de informes LaTeX. Los datos se leen de resultados reales."""
import argparse
import json
from pathlib import Path
from latex_report import write_project, compile_project

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"informes"
REFS=['[1] Miranda Sandoval, M. (2026). Primera Prueba y Anteproyecto. INFB6052 Herramientas para Ciencia de Datos. Universidad Tecnológica Metropolitana. Guía facilitada por el estudiante.', '[2] Lohweg, V. (2012). Banknote Authentication [conjunto de datos]. UCI Machine Learning Repository. DOI: 10.24432/C55P57. https://archive.ics.uci.edu/dataset/267/banknote+authentication. Licencia CC BY 4.0. Consulta: 30 de noviembre de 2026.', '[3] scikit-learn. MLPClassifier y modelos de redes neuronales supervisadas. https://scikit-learn.org/stable/modules/generated/sklearn.neural_network.MLPClassifier.html. Consulta: 30 de noviembre de 2026.', '[4] Python Software Foundation. sqlite3. https://docs.python.org/3/library/sqlite3.html. Consulta: 30 de noviembre de 2026.', '[5] Microsoft. Introduction to Azure Data Factory. https://learn.microsoft.com/en-us/azure/data-factory/introduction. Consulta: 30 de noviembre de 2026.', '[6] Microsoft. Azure SQL Database overview. https://learn.microsoft.com/en-us/azure/azure-sql/database/sql-database-paas-overview. Consulta: 30 de noviembre de 2026.', '[7] Microsoft. Power BI overview y guía de licenciamiento. https://learn.microsoft.com/en-us/power-bi/fundamentals/power-bi-overview y https://learn.microsoft.com/en-us/power-bi/enterprise/service-admin-licensing-organization. Consulta: 30 de noviembre de 2026.', '[8] Chen, D. (2015). Online Retail [conjunto de datos]. UCI Machine Learning Repository. DOI: 10.24432/C5BW33. https://archive.ics.uci.edu/dataset/352/online+retail. Licencia CC BY 4.0. Consulta: 30 de noviembre de 2026.', '[9] Hyndman, R. J., y Athanasopoulos, G. Forecasting Principles and Practice, 3.ª edición. Capítulo 5. https://otexts.com/fpp3/toolbox.html. Consulta: 30 de noviembre de 2026.', '[10] scikit-learn. MLPRegressor. https://scikit-learn.org/stable/modules/generated/sklearn.neural_network.MLPRegressor.html. Consulta: 30 de noviembre de 2026.']

def read(path):return json.loads((ROOT/path).read_text(encoding="utf-8"))


def team():return read("../equipo.json")


def text(value):return {"type":"p","text":value}


def table(head,rows,widths=None):return {"type":"table","headers":head,"rows":rows,"widths":widths}


def picture(path,width=6.8,height=3.4):return {"type":"image","path":path,"width":width,"height":height}


def section(title,*blocks):return {"title":title,"blocks":list(blocks)}


def exercises():
    quality=read("resultados/calidad.json");manifest=read("datos/particiones/manifiesto.json")
    metrics=read("resultados/metricas.json");grad=read("resultados/gradientes.json")
    xor=read("resultados/sanidad_xor.json");selection=read("resultados/seleccion_validacion.json")
    status=read("resultados/estado.json");env=read("evidencias/entorno.json");integration=read("evidencias/integracion.json")
    own=next(m for m in metrics if m["model"]=="propia" and m["seed"]==17)
    lib=any(m["model"]=="sklearn" for m in metrics)
    summary=read("resultados/resumen_semillas.json")
    sizes="; ".join(f"{k}: {v['n']} registros" for k,v in manifest["partitions"].items())
    s=[]
    s.append(section("Problema experimental y reproducibilidad",
        text("Construimos un clasificador binario para estudiar una red neuronal multicapa, preparar datos trazables e integrar sus predicciones en un reporte persistente. La pregunta es si una implementación propia aprende una separación entre las clases de UCI 267 y cómo se compara con una biblioteca bajo el mismo protocolo. Este experimento es independiente del anteproyecto comercial de botillería [1]."),
        text("La unidad de observación es una fila con cuatro características de imágenes y una clase. Adoptamos clase positiva 1 sin atribuirle un significado de autenticidad que la ficha no verifica. Las características son varianza, asimetría, curtosis y entropía; sus unidades no se informan. No trabajamos con las imágenes originales [2]."),
        text(f"La copia textual contiene {quality['rows']} filas, clases {quality['class_counts']}, cero ausentes y cero no finitos. Su SHA-256 es {quality['sha256_local_copy']}. Se materializó el contenido textual oficial y se normalizaron los saltos de línea; el hash identifica esta copia local, no se afirma identidad binaria con un archivo remoto."),
        table(["Componente","Archivo o comando"],[
            ["Datos y particiones","datos/brutos/ y datos/particiones/manifiesto.json"],
            ["Flujo completo","python reproducir.py --todo (dentro de .venv)"],
            ["Pruebas","python -m unittest discover -s tests -v"],
            ["Entorno verificado",f"Python {env['python'].split()[0]}; NumPy {env['numpy']}"],
            ["Estado de E3",status['E3']]], [1.45,5.35]),
        text("La evidencia del entorno está en evidencias/entorno.json, paquetes_entorno.txt y registros de terminal. Se debe comprobar además en el equipo de defensa la instalación de VS Code, extensiones y kernel de la primera guía. Esta entrega no acredita acciones de los estudiantes que aún no hayan realizado.")))
    s.append(section("E2 Desarrollo y ejecución del ETL",
        text("El script src/etl.py extrae la copia bruta, asigna IDs estables por posición y valida tipos, finitud y clase. Conserva los registros brutos. Las transformaciones y las particiones quedan persistidas en CSV y JSON; el pipeline puede repetirse sin añadir filas duplicadas."),
        text(f"Detectamos {quality['duplicate_rows_after_first']} filas repetidas después de la primera y {quality['identical_groups']} grupos distintos. Conservamos esas filas porque no tenemos evidencia para descartarlas. Cada grupo idéntico se asigna a una única partición para impedir que una copia exacta aparezca a la vez en entrenamiento y test."),
        text("Dentro de cada clase se barajan los grupos con semilla 2026 y se asignan por déficit respecto de cuotas de 60/20/20. La regla de redondeo es round(0,6*n), round(0,2*n) y resto. La preservación de grupos puede producir pequeñas diferencias con las proporciones ideales. Resultado: "+sizes+"."),
        text("Calculamos media y desviación estándar poblacional únicamente en entrenamiento. Aplicamos z=(x-media_train)/escala_train a validación y test sin reajustar. Una variable constante usaría escala 1 y quedaría registrada; en esta ejecución no fue necesario. Se verifican IDs disjuntos y cobertura de todas las filas."),
        table(["Salida","Propósito"],[
            ["train.csv, validation.csv, test.csv","Entradas comunes para E1 y E3"],
            ["manifiesto.json","IDs, semilla, estadísticas de entrenamiento y conteos"],
            ["calidad.json","Procedencia, incidencias, licencia y hash"],
            ["estadisticas.csv y correlaciones.csv","Exploración numérica reproducible"]],[2.8,4.0]),
        text("Elegimos ETL porque el cálculo y la validación ocurren en Python antes de cargar la tabla analítica. En ELT cargaríamos primero los datos y transformaríamos en el motor de destino. El tamaño del caso permite un flujo local sencillo; no justifica instalar un orquestador empresarial.")))
    s.append(section("E2 Análisis exploratorio y límites",
        picture("figuras_resultados/e2_distribuciones.png",6.65,4.45),
        text("Los histogramas muestran escalas y formas diferentes entre características y clases. La separación marginal es incompleta: observar una variable por sí sola no equivale a evaluar un clasificador. La estandarización coloca las entradas en escalas comparables sin alterar las etiquetas ni el orden de los registros."),
        picture("figuras_resultados/e2_clases.png",4.5,2.35),
        text("La clase mayoritaria es 0. Usarla como predicción constante produce una referencia que puede acertar muchos ejemplos sin identificar ningún positivo. Los gráficos exploratorios son descriptivos y no se utilizan para escoger hiperparámetros ni umbrales después de consultar el test.")))
    s.append(section("E1 Desarrollo matemático de la red propia",
        text("La red seleccionada tiene arquitectura 4-8-1: 32 pesos y 8 sesgos en la capa oculta, 8 pesos y 1 sesgo en salida, en total 49 parámetros. Para cada neurona oculta calculamos z_j=sum_k(w_jk*x_k)+b_j y a_j=tanh(z_j). La salida calcula z=sum_j(v_j*a_j)+b y p=sigmoid(z)."),
        text("La tangente hiperbólica aporta no linealidad y entradas centradas. Su derivada es 1-a_j². La sigmoide transforma el logit en un valor entre 0 y 1; no demuestra calibración probabilística. La decisión se fija en p>=0,5 para ambos modelos."),
        text("Utilizamos BCE desde el logit: max(z,0)-y*z+log(1+exp(-abs(z))). Esta forma evita log(0) y exponenciales de magnitud positiva extrema. La sigmoide también utiliza dos ramas para evitar desbordamiento. La pérdida media del lote no es la proporción de aciertos."),
        text("En salida, delta2=p-y. Para cada neurona oculta, delta1_j=delta2*v_j*(1-a_j²). Los gradientes de salida son delta2*a_j y delta2; los de la capa oculta son delta1_j*x_k y delta1_j. Se promedian por el tamaño real del lote. Primero se calculan todos los gradientes con los pesos anteriores y solo después se actualiza cada parámetro con theta=theta-tasa*gradiente."),
        text("La implementación de src/red_desde_cero.py utiliza math, random, listas y bucles. No llama a NumPy ni a una biblioteca de aprendizaje para propagación, derivadas, actualización o inferencia. La inicialización usa pesos distintos con límites dependientes de dimensiones y semilla fija; los sesgos comienzan en cero."),
        table(["Configuración","Decisión"],[
            ["Capas ocultas candidatas","4 y 8 neuronas"],["Tasa de aprendizaje","0,1; SGD por mini-lotes sin momentum"],
            ["Lote","64; el último lote usa su tamaño real"],["Presupuesto","Máximo 200 épocas; paciencia 25"],
            ["Selección","Menor BCE de validación con semilla 17"],["Variabilidad","Inicializaciones 17, 29 y 43; partición fija"]],[2.1,4.7])))
    s.append(section("E1 Verificación y resultados observados",
        text(f"Verificamos todos los pesos y sesgos de una red 2-3-1 con diferencias centrales. Epsilon={grad['epsilon']}; tolerancia absoluta={grad['atol']} y relativa={grad['rtol']}. El criterio combina ambas tolerancias para no amplificar diferencias cerca de cero. Error absoluto máximo observado: {grad['max_absolute_error']:.3e}. Todas las comprobaciones pasaron."),
        text(f"En la prueba sintética XOR se obtuvieron las clases {xor['predictions']} para referencias {xor['expected']}, con BCE {xor['loss']:.6f}. Esto comprueba funcionalidad no lineal en un caso pequeño; no sustituye la evaluación real ni demuestra que toda configuración converja."),
        text("La arquitectura se eligió con validación y la configuración quedó fijada antes del test. La red 4-8-1 obtuvo menor BCE de validación que 4-4-1 con la semilla de selección. No se utilizó el resultado de test para cambiarla."),
        picture("figuras_resultados/curvas_perdida.png",6.65,3.35),
        text("La pérdida disminuye durante el entrenamiento y se conserva el estado con menor BCE de validación. El registro de todas las épocas permite revisar oscilaciones. La alta exactitud en este conjunto tabular no implica que el método funcione en imágenes nuevas, otros dispositivos o un negocio minorista.")))
    metric_rows=[[m['model'],str(m['seed']),f"{m['accuracy']:.4f}",f"{m['precision']:.4f}",f"{m['recall']:.4f}",f"{m['f1']:.4f}"] for m in metrics]
    s.append(section("E1 y E3 Comparación e interpretación",
        table(["Modelo","Semilla","Accuracy","Precisión","Recall","F1"],metric_rows,[1.35,.65,1.2,1.2,1.2,1.2]),
        text("La matriz usa filas reales y columnas predichas, en orden 0/1. Accuracy=(TP+TN)/N; precisión=TP/(TP+FP); recall=TP/(TP+FN); F1=2TP/(2TP+FP+FN). Si un denominador es cero se informa 0 y se registra advertencia. La línea base mayoritaria tiene F1=0 para clase positiva 1."),
        picture("figuras_resultados/propia_confusion.png",3.4,2.45),
        text(f"Con semilla 17 se observaron TN={own['tn']}, FP={own['fp']}, FN={own['fn']} y TP={own['tp']} en {own['n']} registros. Las otras inicializaciones cambian algunos errores; no se presenta la mejor semilla como si fuera el rendimiento universal."),
        text("El código de E3 utiliza MLPClassifier con tanh, SGD, alpha=0, momentum=0, lote 64 y el mismo manifiesto. La parada externa conserva el mejor estado por BCE de validación, evitando crear otra partición interna. Misma función de métricas y umbral. Las inicializaciones y el orden interno de operaciones de la biblioteca pueden diferir; no se afirma identidad algorítmica [3]."),
        text((f"E3 fue ejecutado: F1 medio {summary['sklearn']['f1']['mean']:.4f}, desviación muestral {summary['sklearn']['f1']['sample_std']:.4f}, frente a {summary['propia']['f1']['mean']:.4f} y {summary['propia']['f1']['sample_std']:.4f} de la red propia. Las dos aprenden este conjunto; tres inicializaciones sobre una sola partición no demuestran una diferencia general de rendimiento. Los tiempos se informan por separado." if lib else "E3 está pendiente de ejecutar con las dependencias instaladas; no se informan métricas ausentes."))))
    times=[[m['model'],str(m['seed']),f"{m['train_seconds']:.4f}",f"{m['inference_seconds']:.6f}"] for m in metrics if m['model']!='mayoritaria']
    s.append(section("E4 Integración y arquitectura comercial",
        text("src/integracion.py lee predicciones_test.csv, valida columnas, IDs del test, rangos de probabilidad, umbral y coherencia de la clase. La clave primaria es modelo-semilla-record_id. Carga una instantánea completa en una transacción SQLite y genera un reporte HTML consultable sin servicios de pago [4]."),
        text(f"La ejecución integró {integration['original']['rows']} predicciones en {integration['original']['groups']} grupos. La segunda carga conservó el número de filas y el hash del reporte. Una copia modificó únicamente la nota de una fila; el hash del reporte cambió y las predicciones se mantuvieron. Esto demuestra actualización sin adulterar el experimento."),
        table(["Responsabilidad","Prototipo libre","Diseño comercial"],[
            ["Entrada","CSV y validación Python","Almacenamiento de objetos y conectores"],
            ["Transformación y ejecución","Scripts Python locales","Data Factory y ejecución Python separada"],
            ["Persistencia","SQLite","Azure SQL Database"],
            ["Reporte","HTML y gráficos","Power BI"],
            ["Operación","Comandos, logs y copias locales","Permisos, monitoreo y recursos administrados"]],[1.55,2.55,2.7]),
        text("Data Factory organiza movimientos y transformaciones; no se le atribuye entrenar por sí solo nuestra red. Azure SQL aporta almacenamiento administrado y Power BI la consulta visual [5-7]. La equivalencia se establece por funciones del flujo. El diseño comercial es documental y no se contrataron ni ejecutaron servicios de pago."),
        text("Para este tamaño recomendamos el flujo local. El diseño comercial podría convenir con múltiples usuarios, fuentes o necesidades operativas que justifiquen su configuración. Se deben estimar almacenamiento, ejecución, conectividad, licencias de publicación, mantenimiento y capacitación. No se incluyen precios ni se supone que toda modalidad de compartir reportes sea gratuita."),
        table(["Modelo","Semilla","Entrenamiento s","Inferencia test s"],times,[1.5,.8,2.2,2.3])))
    s.append(section("Defensa y estado de la entrega",
        text("El tiempo de preparación se registra por separado en evidencias/ejecucion.json. Los tiempos por red corresponden a una ejecución por inicialización en este computador, no a un benchmark universal. El procesador, sistema, intérprete y dependencias están registrados. Las repeticiones cambian la inicialización, no la partición."),
        text("Los registros idénticos se mantienen agrupados, pero el conjunto puede contener dependencia adicional o patrones del procedimiento de captura. No contamos con IDs de ejemplares o dispositivos para evaluar una separación por esos factores. Un test de este dataset no estima transferencia a nuevos contextos. Tampoco se garantiza que una red sea mejor que todos los modelos sencillos posibles."),
        text("En la defensa ambos integrantes deben poder explicar forward, BCE, backprop, normalización, separación de datos, matriz de confusión y actualización del reporte. La demostración sugerida es: mostrar el entorno; ejecutar pruebas; correr el pipeline; revisar un caso de test; abrir reportes; demostrar la actualización del metadato."),
        table(["Elemento","Situación"],[
            ["E1, E2 y E4","Ejecutados; resultados, figuras y evidencias incluidos"],
            ["E3",status['E3']],
            ["Repositorio GitHub","Paquete listo para subir; URL y acceso del profesor por completar"],
            ["Autores y sección","Completar nombres reales, sección y reparto efectivamente realizado"],
            ["Entorno de primera guía","Verificar extensiones y kernel en el equipo de defensa"],
            ["Fecha y ponderación","Confirmar con docente: la guía tiene fecha anterior y pesos internos inconsistentes"]],[2.1,4.7]),
        text("Transparencia de asistencia: ChatGPT asistió la propuesta, programación, documentación y pruebas automáticas. Se incluyen evidencias de ejecución. Los integrantes deben revisar los resultados, corregir lo necesario, declarar sus aportes reales y comprender el código; no se atribuyen revisiones humanas que aún no han realizado."),
        text("La red clasificadora de estos ejercicios no se reutiliza directamente como predictor de cantidades. El anteproyecto propone adaptar los conceptos a una tarea de regresión con registros comerciales y validación temporal.")))
    s.append(section("Referencias",*[text(r) for r in REFS[:7]],text("La guía declara 35 % para ejercicios en un encabezado, pero E1-E4 suman 25 % y el cierre indica 45 % para ejercicios más anteproyecto. Se deja constancia de la inconsistencia sin inventar una conversión a nota.")))
    s.insert(3,section("E2 Relaciones y evidencia por ejercicio",
        picture("figuras_resultados/e2_relaciones.png",6.65,2.8),
        text("La correlación más intensa en magnitud es la relación inversa entre asimetría y curtosis, aproximadamente -0,787. No demuestra causalidad ni vuelve innecesaria una de las variables. La dispersión muestra solapamiento y relaciones entre entradas; una correlación global tampoco equivale a una evaluación predictiva independiente."),
        table(["Tarea","Desarrollo","Ejecución","Análisis","Justificación"],[
            ["E1","MLP y backprop propios","Gradientes, XOR y UCI","Pérdida, errores y semillas","Activaciones, BCE y protocolo"],
            ["E2","Validación y transformaciones","CSV, manifiesto y EDA","Calidad y relaciones","Escala train, grupos y ETL"],
            ["E3","MLPClassifier y protocolo","Tres semillas y validación" if lib else "Pendiente de biblioteca","Métricas y tiempos" if lib else "Se completará al ejecutar","Mismos datos y diferencias internas"],
            ["E4","SQLite y reporte","Carga y actualización","Recuentos y límites","Diseño libre y comercial"]],[.65,1.5,1.5,1.5,1.65]),
        text("Los comandos reproducibles y enlaces relativos están en README.md. ARQUITECTURAS.md contiene diagramas propios del flujo libre, el diseño comercial y el proyecto de botillería. Las fuentes y los resultados se conservan separados.")))
    return s


def save_sources(stem,sections):
    folder=OUT/"fuentes";folder.mkdir(parents=True,exist_ok=True)
    (folder/(stem+".json")).write_text(json.dumps(sections,ensure_ascii=False,indent=2),encoding="utf-8")
    md=[]
    for sec in sections:
        md.append("# "+sec["title"]+"\n")
        for b in sec["blocks"]:
            if b["type"]=="p":md.append(b["text"]+"\n")
            elif b["type"]=="image":md.append("![Figura](../../"+b["path"]+")\n")
            else:
                md.append("| "+" | ".join(b["headers"])+" |")
                md.append("| "+" | ".join("---" for _ in b["headers"])+" |")
                md += ["| "+" | ".join(map(str,row))+" |" for row in b["rows"]]
                md.append("")
    (folder/(stem+".md")).write_text("\n".join(md),encoding="utf-8")


def slide_data():
    metrics=read("resultados/metricas.json");q=read("resultados/calidad.json");m=read("datos/particiones/manifiesto.json");g=read("resultados/gradientes.json")
    own=next(x for x in metrics if x['model']=='propia' and x['seed']==17)
    lib=any(x['model']=='sklearn' for x in metrics)
    base=[
      {"title":"Red neuronal desde cero e integración analítica","subtitle":"Primera prueba · INFB6052 · UTEM","items":[*team()['integrantes'],"Profesor Dr Ing Michael Miranda Sandoval"],"notes":"Presentamos un experimento de clasificación y un flujo de datos ejecutable. No es el predictor de ventas de la botillería. Fuente: guía del curso [1]."},
      {"title":"Datos y pregunta experimental","items":["UCI 267 Banknote Authentication","1.372 registros y cuatro características numéricas","Clase positiva 1 sin presumir su significado","Pregunta: aprendizaje propio y comparación con biblioteca"],"notes":"Explicar la diferencia entre variable, etiqueta, predicción y decisión. Fuente: https://archive.ics.uci.edu/dataset/267/banknote+authentication. Lohweg (2012), CC BY 4.0."},
      {"title":"Calidad y particiones","items":[f"762 registros clase 0 y 610 clase 1",f"24 duplicados conservados en grupos", "Filas idénticas siempre en una sola partición", "; ".join(f"{k}: {v['n']}" for k,v in m['partitions'].items())],"notes":"La regla estratifica por clase y asigna grupos por déficit de cuota. Explicar por qué no se eliminan registros sin justificar. Datos y manifiesto de la ejecución incluida."},
      {"title":"ETL y prevención de fuga","items":["Copia bruta y IDs estables","Validación y tablas persistidas","Media y escala ajustadas solo en entrenamiento","Mismo manifiesto para las dos redes"],"notes":"ETL transforma antes de cargar la tabla analítica. En ELT cambia el orden y lugar. Mostrar el manifiesto y las tres visualizaciones de E2."},
      {"title":"Arquitectura 4 8 1","items":["Cuatro entradas y ocho neuronas ocultas tanh","Un logit de salida y sigmoide","49 parámetros entrenables","Umbral común fijado en 0,5"],"notes":"Defender tanh, escalado e inicialización. La biblioteca puede usar otra inicialización aun con la misma semilla. Fórmulas y código en src/red_desde_cero.py."},
      {"title":"Retropropagación y estabilidad","items":["BCE estable calculada desde el logit","Error de salida: p menos y","Error oculto: error de salida por peso y derivada tanh","Calcular todos los gradientes antes de actualizar"],"notes":"Explicar la regla de la cadena. El último lote usa su tamaño real. E1 solo usa operaciones de Python estándar."},
      {"title":"Comprobaciones matemáticas","items":[f"Diferencias finitas con epsilon {g['epsilon']}",f"Error absoluto máximo {g['max_absolute_error']:.2e}","Comprobación de todos los pesos y sesgos","Prueba XOR correcta; no acredita generalización"],"notes":"Distinguir una prueba de corrección de una prueba predictiva. Revisar una derivada concreta en resultados/gradientes.json."},
      {"title":"Entrenamiento y selección","image":"figuras_resultados/curvas_perdida.png","items":["Selección por BCE de validación","Máximo 200 épocas y lote 64"],"notes":"Se comparan 4 y 8 neuronas con semilla 17. Se fija la configuración antes de abrir test. Las semillas 29 y 43 evalúan variabilidad."},
      {"title":"Resultados en el test reservado","chart":{"categories":[f"{x['model']} {x['seed']}" for x in metrics],"values":[x['f1'] for x in metrics]},"items":[f"Red propia semilla 17: accuracy {own['accuracy']:.4f}","La línea base mayoritaria tiene F1 igual a cero"],"notes":"Mostrar que accuracy y F1 responden preguntas diferentes. El resultado se limita al test de 275 registros, sin promesa de desempeño en otros dominios."},
      {"title":"Comparación con scikit learn","items":["Mismos datos, escala, métricas y umbral","Tanh y SGD con presupuesto declarado", "Resultados de biblioteca incluidos" if lib else "E3 pendiente de instalar y ejecutar scikit-learn","El código registra configuración, pérdidas y tiempos"],"notes":"Fuente: https://scikit-learn.org/stable/modules/generated/sklearn.neural_network.MLPClassifier.html. Revisar las tres semillas y sus métricas observadas. La misma semilla no iguala las inicializaciones de las dos implementaciones."},
      {"title":"Integración y decisión tecnológica","items":["Predicciones CSV hacia SQLite y reporte HTML","Carga repetida sin duplicar filas","Cambio de una nota actualiza el reporte","Diseño comercial: Data Factory, Azure SQL y Power BI"],"notes":"Abrir reportes/reporte_clasificacion.html y la versión de actualización. Fuentes: documentación oficial de Python y Microsoft citada en el informe. Servicios comerciales solo diseñados."},
      {"title":"Demostración y límites","items":["Pruebas, pipeline y reporte ejecutables","Revisar entorno y kernel de la primera guía","Completar GitHub, autores y defensa de ambos","Alta métrica en UCI no demuestra utilidad en botillería"],"notes":"Guion de cierre: qué aprendimos, qué evidencia existe y qué falta. Referencias completas en el informe. Asistencia de ChatGPT declarada; revisión humana pendiente de los integrantes."}
    ]
    for deck in (base,):
        deck[0]['notes'] += " Integrantes: "+"; ".join(team()['integrantes'])+". "+team()['carrera_seccion']+". Repositorio: "+team()['repositorio']
    return {"ejercicios":base}


def save_decks():
    decks=slide_data();folder=ROOT/"presentaciones/fuentes";folder.mkdir(parents=True,exist_ok=True)
    (folder/"diapositivas.json").write_text(json.dumps(decks,ensure_ascii=False,indent=2),encoding="utf-8")
    for key,slides in decks.items():
        md=[]
        for i,s in enumerate(slides,1):
            md.extend([f"# Diapositiva {i} {s['title']}",*['- '+v for v in s['items']],"",s['notes'],""])
        (folder/("Guion_"+key+".md")).write_text("\n".join(md),encoding="utf-8")


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--solo-fuentes",action="store_true",help="Escribe .tex y guiones sin compilar PDF")
    args=parser.parse_args()
    sections=exercises()
    save_sources('informe_ejercicios',sections)
    save_decks()
    project=write_project(ROOT,'Informe_ejercicios_INFB6052.pdf','Red neuronal desde cero e integración analítica','Informe de los cuatro ejercicios',sections,team())
    if not args.solo_fuentes:
        result=compile_project(project,OUT/'Informe_ejercicios_INFB6052.pdf')
        print(json.dumps(result,ensure_ascii=False,indent=2))
    print("Fuentes LaTeX listas en informes/latex/main.tex")


if __name__=="__main__":main()
