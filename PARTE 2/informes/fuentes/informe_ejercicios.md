# Problema experimental y reproducibilidad

Construimos un clasificador binario para estudiar una red neuronal multicapa, preparar datos trazables e integrar sus predicciones en un reporte persistente. La pregunta es si una implementación propia aprende una separación entre las clases de UCI 267 y cómo se compara con una biblioteca bajo el mismo protocolo. Este experimento es independiente del anteproyecto comercial de botillería [1].

La unidad de observación es una fila con cuatro características de imágenes y una clase. Adoptamos clase positiva 1 sin atribuirle un significado de autenticidad que la ficha no verifica. Las características son varianza, asimetría, curtosis y entropía; sus unidades no se informan. No trabajamos con las imágenes originales [2].

La copia textual contiene 1372 filas, clases {'0': 762, '1': 610}, cero ausentes y cero no finitos. Su SHA-256 es 50573e4d341c0c211668136a8b83b592b8dda436520785c3cc3d536fe407a157. Se materializó el contenido textual oficial y se normalizaron los saltos de línea; el hash identifica esta copia local, no se afirma identidad binaria con un archivo remoto.

| Componente | Archivo o comando |
| --- | --- |
| Datos y particiones | datos/brutos/ y datos/particiones/manifiesto.json |
| Flujo completo | python reproducir.py --todo (dentro de .venv) |
| Pruebas | python -m unittest discover -s tests -v |
| Entorno verificado | Python 3.14.4; NumPy 2.3.5 |
| Estado de E3 | ejecutado |

La evidencia del entorno está en evidencias/entorno.json, paquetes_entorno.txt y registros de terminal. Se debe comprobar además en el equipo de defensa la instalación de VS Code, extensiones y kernel de la primera guía. Esta entrega no acredita acciones de los estudiantes que aún no hayan realizado.

# E2 Desarrollo y ejecución del ETL

El script src/etl.py extrae la copia bruta, asigna IDs estables por posición y valida tipos, finitud y clase. Conserva los registros brutos. Las transformaciones y las particiones quedan persistidas en CSV y JSON; el pipeline puede repetirse sin añadir filas duplicadas.

Detectamos 24 filas repetidas después de la primera y 1348 grupos distintos. Conservamos esas filas porque no tenemos evidencia para descartarlas. Cada grupo idéntico se asigna a una única partición para impedir que una copia exacta aparezca a la vez en entrenamiento y test.

Dentro de cada clase se barajan los grupos con semilla 2026 y se asignan por déficit respecto de cuotas de 60/20/20. La regla de redondeo es round(0,6*n), round(0,2*n) y resto. La preservación de grupos puede producir pequeñas diferencias con las proporciones ideales. Resultado: train: 823 registros; validation: 274 registros; test: 275 registros.

Calculamos media y desviación estándar poblacional únicamente en entrenamiento. Aplicamos z=(x-media_train)/escala_train a validación y test sin reajustar. Una variable constante usaría escala 1 y quedaría registrada; en esta ejecución no fue necesario. Se verifican IDs disjuntos y cobertura de todas las filas.

| Salida | Propósito |
| --- | --- |
| train.csv, validation.csv, test.csv | Entradas comunes para E1 y E3 |
| manifiesto.json | IDs, semilla, estadísticas de entrenamiento y conteos |
| calidad.json | Procedencia, incidencias, licencia y hash |
| estadisticas.csv y correlaciones.csv | Exploración numérica reproducible |

Elegimos ETL porque el cálculo y la validación ocurren en Python antes de cargar la tabla analítica. En ELT cargaríamos primero los datos y transformaríamos en el motor de destino. El tamaño del caso permite un flujo local sencillo; no justifica instalar un orquestador empresarial.

# E2 Análisis exploratorio y límites

![Figura](../../figuras_resultados/e2_distribuciones.png)

Los histogramas muestran escalas y formas diferentes entre características y clases. La separación marginal es incompleta: observar una variable por sí sola no equivale a evaluar un clasificador. La estandarización coloca las entradas en escalas comparables sin alterar las etiquetas ni el orden de los registros.

![Figura](../../figuras_resultados/e2_clases.png)

La clase mayoritaria es 0. Usarla como predicción constante produce una referencia que puede acertar muchos ejemplos sin identificar ningún positivo. Los gráficos exploratorios son descriptivos y no se utilizan para escoger hiperparámetros ni umbrales después de consultar el test.

# E2 Relaciones y evidencia por ejercicio

![Figura](../../figuras_resultados/e2_relaciones.png)

La correlación más intensa en magnitud es la relación inversa entre asimetría y curtosis, aproximadamente -0,787. No demuestra causalidad ni vuelve innecesaria una de las variables. La dispersión muestra solapamiento y relaciones entre entradas; una correlación global tampoco equivale a una evaluación predictiva independiente.

| Tarea | Desarrollo | Ejecución | Análisis | Justificación |
| --- | --- | --- | --- | --- |
| E1 | MLP y backprop propios | Gradientes, XOR y UCI | Pérdida, errores y semillas | Activaciones, BCE y protocolo |
| E2 | Validación y transformaciones | CSV, manifiesto y EDA | Calidad y relaciones | Escala train, grupos y ETL |
| E3 | MLPClassifier y protocolo | Tres semillas y validación | Métricas y tiempos | Mismos datos y diferencias internas |
| E4 | SQLite y reporte | Carga y actualización | Recuentos y límites | Diseño libre y comercial |

Los comandos reproducibles y enlaces relativos están en README.md. ARQUITECTURAS.md contiene diagramas propios del flujo libre, el diseño comercial y el proyecto de botillería. Las fuentes y los resultados se conservan separados.

# E1 Desarrollo matemático de la red propia

La red seleccionada tiene arquitectura 4-8-1: 32 pesos y 8 sesgos en la capa oculta, 8 pesos y 1 sesgo en salida, en total 49 parámetros. Para cada neurona oculta calculamos z_j=sum_k(w_jk*x_k)+b_j y a_j=tanh(z_j). La salida calcula z=sum_j(v_j*a_j)+b y p=sigmoid(z).

La tangente hiperbólica aporta no linealidad y entradas centradas. Su derivada es 1-a_j². La sigmoide transforma el logit en un valor entre 0 y 1; no demuestra calibración probabilística. La decisión se fija en p>=0,5 para ambos modelos.

Utilizamos BCE desde el logit: max(z,0)-y*z+log(1+exp(-abs(z))). Esta forma evita log(0) y exponenciales de magnitud positiva extrema. La sigmoide también utiliza dos ramas para evitar desbordamiento. La pérdida media del lote no es la proporción de aciertos.

En salida, delta2=p-y. Para cada neurona oculta, delta1_j=delta2*v_j*(1-a_j²). Los gradientes de salida son delta2*a_j y delta2; los de la capa oculta son delta1_j*x_k y delta1_j. Se promedian por el tamaño real del lote. Primero se calculan todos los gradientes con los pesos anteriores y solo después se actualiza cada parámetro con theta=theta-tasa*gradiente.

La implementación de src/red_desde_cero.py utiliza math, random, listas y bucles. No llama a NumPy ni a una biblioteca de aprendizaje para propagación, derivadas, actualización o inferencia. La inicialización usa pesos distintos con límites dependientes de dimensiones y semilla fija; los sesgos comienzan en cero.

| Configuración | Decisión |
| --- | --- |
| Capas ocultas candidatas | 4 y 8 neuronas |
| Tasa de aprendizaje | 0,1; SGD por mini-lotes sin momentum |
| Lote | 64; el último lote usa su tamaño real |
| Presupuesto | Máximo 200 épocas; paciencia 25 |
| Selección | Menor BCE de validación con semilla 17 |
| Variabilidad | Inicializaciones 17, 29 y 43; partición fija |

# E1 Verificación y resultados observados

Verificamos todos los pesos y sesgos de una red 2-3-1 con diferencias centrales. Epsilon=1e-05; tolerancia absoluta=1e-07 y relativa=1e-05. El criterio combina ambas tolerancias para no amplificar diferencias cerca de cero. Error absoluto máximo observado: 7.590e-12. Todas las comprobaciones pasaron.

En la prueba sintética XOR se obtuvieron las clases [0, 1, 1, 0] para referencias [0, 1, 1, 0], con BCE 0.001281. Esto comprueba funcionalidad no lineal en un caso pequeño; no sustituye la evaluación real ni demuestra que toda configuración converja.

La arquitectura se eligió con validación y la configuración quedó fijada antes del test. La red 4-8-1 obtuvo menor BCE de validación que 4-4-1 con la semilla de selección. No se utilizó el resultado de test para cambiarla.

![Figura](../../figuras_resultados/curvas_perdida.png)

La pérdida disminuye durante el entrenamiento y se conserva el estado con menor BCE de validación. El registro de todas las épocas permite revisar oscilaciones. La alta exactitud en este conjunto tabular no implica que el método funcione en imágenes nuevas, otros dispositivos o un negocio minorista.

# E1 y E3 Comparación e interpretación

| Modelo | Semilla | Accuracy | Precisión | Recall | F1 |
| --- | --- | --- | --- | --- | --- |
| mayoritaria | 0 | 0.5564 | 0.0000 | 0.0000 | 0.0000 |
| propia | 17 | 1.0000 | 1.0000 | 1.0000 | 1.0000 |
| propia | 29 | 0.9964 | 1.0000 | 0.9918 | 0.9959 |
| propia | 43 | 0.9927 | 1.0000 | 0.9836 | 0.9917 |
| sklearn | 17 | 0.9964 | 1.0000 | 0.9918 | 0.9959 |
| sklearn | 29 | 0.9927 | 1.0000 | 0.9836 | 0.9917 |
| sklearn | 43 | 0.9964 | 1.0000 | 0.9918 | 0.9959 |

La matriz usa filas reales y columnas predichas, en orden 0/1. Accuracy=(TP+TN)/N; precisión=TP/(TP+FP); recall=TP/(TP+FN); F1=2TP/(2TP+FP+FN). Si un denominador es cero se informa 0 y se registra advertencia. La línea base mayoritaria tiene F1=0 para clase positiva 1.

![Figura](../../figuras_resultados/propia_confusion.png)

Con semilla 17 se observaron TN=153, FP=0, FN=0 y TP=122 en 275 registros. Las otras inicializaciones cambian algunos errores; no se presenta la mejor semilla como si fuera el rendimiento universal.

El código de E3 utiliza MLPClassifier con tanh, SGD, alpha=0, momentum=0, lote 64 y el mismo manifiesto. La parada externa conserva el mejor estado por BCE de validación, evitando crear otra partición interna. Misma función de métricas y umbral. Las inicializaciones y el orden interno de operaciones de la biblioteca pueden diferir; no se afirma identidad algorítmica [3].

E3 fue ejecutado: F1 medio 0.9945, desviación muestral 0.0024, frente a 0.9959 y 0.0041 de la red propia. Las dos aprenden este conjunto; tres inicializaciones sobre una sola partición no demuestran una diferencia general de rendimiento. Los tiempos se informan por separado.

# E4 Integración y arquitectura comercial

src/integracion.py lee predicciones_test.csv, valida columnas, IDs del test, rangos de probabilidad, umbral y coherencia de la clase. La clave primaria es modelo-semilla-record_id. Carga una instantánea completa en una transacción SQLite y genera un reporte HTML consultable sin servicios de pago [4].

La ejecución integró 1925 predicciones en 7 grupos. La segunda carga conservó el número de filas y el hash del reporte. Una copia modificó únicamente la nota de una fila; el hash del reporte cambió y las predicciones se mantuvieron. Esto demuestra actualización sin adulterar el experimento.

| Responsabilidad | Prototipo libre | Diseño comercial |
| --- | --- | --- |
| Entrada | CSV y validación Python | Almacenamiento de objetos y conectores |
| Transformación y ejecución | Scripts Python locales | Data Factory y ejecución Python separada |
| Persistencia | SQLite | Azure SQL Database |
| Reporte | HTML y gráficos | Power BI |
| Operación | Comandos, logs y copias locales | Permisos, monitoreo y recursos administrados |

Data Factory organiza movimientos y transformaciones; no se le atribuye entrenar por sí solo nuestra red. Azure SQL aporta almacenamiento administrado y Power BI la consulta visual [5-7]. La equivalencia se establece por funciones del flujo. El diseño comercial es documental y no se contrataron ni ejecutaron servicios de pago.

Para este tamaño recomendamos el flujo local. El diseño comercial podría convenir con múltiples usuarios, fuentes o necesidades operativas que justifiquen su configuración. Se deben estimar almacenamiento, ejecución, conectividad, licencias de publicación, mantenimiento y capacitación. No se incluyen precios ni se supone que toda modalidad de compartir reportes sea gratuita.

| Modelo | Semilla | Entrenamiento s | Inferencia test s |
| --- | --- | --- | --- |
| propia | 17 | 3.4439 | 0.001930 |
| propia | 29 | 3.4427 | 0.001893 |
| propia | 43 | 3.4050 | 0.001905 |
| sklearn | 17 | 0.7956 | 0.000198 |
| sklearn | 29 | 0.7995 | 0.000198 |
| sklearn | 43 | 0.7981 | 0.000199 |

# Defensa y estado de la entrega

El tiempo de preparación se registra por separado en evidencias/ejecucion.json. Los tiempos por red corresponden a una ejecución por inicialización en este computador, no a un benchmark universal. El procesador, sistema, intérprete y dependencias están registrados. Las repeticiones cambian la inicialización, no la partición.

Los registros idénticos se mantienen agrupados, pero el conjunto puede contener dependencia adicional o patrones del procedimiento de captura. No contamos con IDs de ejemplares o dispositivos para evaluar una separación por esos factores. Un test de este dataset no estima transferencia a nuevos contextos. Tampoco se garantiza que una red sea mejor que todos los modelos sencillos posibles.

En la defensa ambos integrantes deben poder explicar forward, BCE, backprop, normalización, separación de datos, matriz de confusión y actualización del reporte. La demostración sugerida es: mostrar el entorno; ejecutar pruebas; correr el pipeline; revisar un caso de test; abrir reportes; demostrar la actualización del metadato.

| Elemento | Situación |
| --- | --- |
| E1, E2 y E4 | Ejecutados; resultados, figuras y evidencias incluidos |
| E3 | ejecutado |
| Repositorio GitHub | Paquete listo para subir; URL y acceso del profesor por completar |
| Autores y sección | Completar nombres reales, sección y reparto efectivamente realizado |
| Entorno de primera guía | Verificar extensiones y kernel en el equipo de defensa |
| Fecha y ponderación | Confirmar con docente: la guía tiene fecha anterior y pesos internos inconsistentes |

Transparencia de asistencia: ChatGPT asistió la propuesta, programación, documentación y pruebas automáticas. Se incluyen evidencias de ejecución. Los integrantes deben revisar los resultados, corregir lo necesario, declarar sus aportes reales y comprender el código; no se atribuyen revisiones humanas que aún no han realizado.

La red clasificadora de estos ejercicios no se reutiliza directamente como predictor de cantidades. El anteproyecto propone adaptar los conceptos a una tarea de regresión con registros comerciales y validación temporal.

# Referencias

[1] Miranda Sandoval, M. (2026). Primera Prueba y Anteproyecto. INFB6052 Herramientas para Ciencia de Datos. Universidad Tecnológica Metropolitana. Guía facilitada por el estudiante.

[2] Lohweg, V. (2012). Banknote Authentication [conjunto de datos]. UCI Machine Learning Repository. DOI: 10.24432/C55P57. https://archive.ics.uci.edu/dataset/267/banknote+authentication. Licencia CC BY 4.0. Consulta: 30 de noviembre de 2026.

[3] scikit-learn. MLPClassifier y modelos de redes neuronales supervisadas. https://scikit-learn.org/stable/modules/generated/sklearn.neural_network.MLPClassifier.html. Consulta: 30 de noviembre de 2026.

[4] Python Software Foundation. sqlite3. https://docs.python.org/3/library/sqlite3.html. Consulta: 30 de noviembre de 2026.

[5] Microsoft. Introduction to Azure Data Factory. https://learn.microsoft.com/en-us/azure/data-factory/introduction. Consulta: 30 de noviembre de 2026.

[6] Microsoft. Azure SQL Database overview. https://learn.microsoft.com/en-us/azure/azure-sql/database/sql-database-paas-overview. Consulta: 30 de noviembre de 2026.

[7] Microsoft. Power BI overview y guía de licenciamiento. https://learn.microsoft.com/en-us/power-bi/fundamentals/power-bi-overview y https://learn.microsoft.com/en-us/power-bi/enterprise/service-admin-licensing-organization. Consulta: 30 de noviembre de 2026.

La guía declara 35 % para ejercicios en un encabezado, pero E1-E4 suman 25 % y el cierre indica 45 % para ejercicios más anteproyecto. Se deja constancia de la inconsistencia sin inventar una conversión a nota.
