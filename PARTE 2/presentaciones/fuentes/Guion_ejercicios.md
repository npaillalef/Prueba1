# Diapositiva 1 Red neuronal desde cero e integración analítica
- Nicolas Paillalef
- Matias Marquez
- Profesor Dr Ing Michael Miranda Sandoval

Presentamos un experimento de clasificación y un flujo de datos ejecutable. No es el predictor de ventas de la botillería. Fuente: guía del curso [1]. Integrantes: Nicolas Paillalef; Matias Marquez. Herramientas de Ciencias de Datos 491. Repositorio: https://github.com/npaillalef/Prueba1

# Diapositiva 2 Datos y pregunta experimental
- UCI 267 Banknote Authentication
- 1.372 registros y cuatro características numéricas
- Clase positiva 1 sin presumir su significado
- Pregunta: aprendizaje propio y comparación con biblioteca

Explicar la diferencia entre variable, etiqueta, predicción y decisión. Fuente: https://archive.ics.uci.edu/dataset/267/banknote+authentication. Lohweg (2012), CC BY 4.0.

# Diapositiva 3 Calidad y particiones
- 762 registros clase 0 y 610 clase 1
- 24 duplicados conservados en grupos
- Filas idénticas siempre en una sola partición
- train: 823; validation: 274; test: 275

La regla estratifica por clase y asigna grupos por déficit de cuota. Explicar por qué no se eliminan registros sin justificar. Datos y manifiesto de la ejecución incluida.

# Diapositiva 4 ETL y prevención de fuga
- Copia bruta y IDs estables
- Validación y tablas persistidas
- Media y escala ajustadas solo en entrenamiento
- Mismo manifiesto para las dos redes

ETL transforma antes de cargar la tabla analítica. En ELT cambia el orden y lugar. Mostrar el manifiesto y las tres visualizaciones de E2.

# Diapositiva 5 Arquitectura 4 8 1
- Cuatro entradas y ocho neuronas ocultas tanh
- Un logit de salida y sigmoide
- 49 parámetros entrenables
- Umbral común fijado en 0,5

Defender tanh, escalado e inicialización. La biblioteca puede usar otra inicialización aun con la misma semilla. Fórmulas y código en src/red_desde_cero.py.

# Diapositiva 6 Retropropagación y estabilidad
- BCE estable calculada desde el logit
- Error de salida: p menos y
- Error oculto: error de salida por peso y derivada tanh
- Calcular todos los gradientes antes de actualizar

Explicar la regla de la cadena. El último lote usa su tamaño real. E1 solo usa operaciones de Python estándar.

# Diapositiva 7 Comprobaciones matemáticas
- Diferencias finitas con epsilon 1e-05
- Error absoluto máximo 7.59e-12
- Comprobación de todos los pesos y sesgos
- Prueba XOR correcta; no acredita generalización

Distinguir una prueba de corrección de una prueba predictiva. Revisar una derivada concreta en resultados/gradientes.json.

# Diapositiva 8 Entrenamiento y selección
- Selección por BCE de validación
- Máximo 200 épocas y lote 64

Se comparan 4 y 8 neuronas con semilla 17. Se fija la configuración antes de abrir test. Las semillas 29 y 43 evalúan variabilidad.

# Diapositiva 9 Resultados en el test reservado
- Red propia semilla 17: accuracy 1.0000
- La línea base mayoritaria tiene F1 igual a cero

Mostrar que accuracy y F1 responden preguntas diferentes. El resultado se limita al test de 275 registros, sin promesa de desempeño en otros dominios.

# Diapositiva 10 Comparación con scikit learn
- Mismos datos, escala, métricas y umbral
- Tanh y SGD con presupuesto declarado
- Resultados de biblioteca incluidos
- El código registra configuración, pérdidas y tiempos

Fuente: https://scikit-learn.org/stable/modules/generated/sklearn.neural_network.MLPClassifier.html. Revisar las tres semillas y sus métricas observadas. La misma semilla no iguala las inicializaciones de las dos implementaciones.

# Diapositiva 11 Integración y decisión tecnológica
- Predicciones CSV hacia SQLite y reporte HTML
- Carga repetida sin duplicar filas
- Cambio de una nota actualiza el reporte
- Diseño comercial: Data Factory, Azure SQL y Power BI

Abrir reportes/reporte_clasificacion.html y la versión de actualización. Fuentes: documentación oficial de Python y Microsoft citada en el informe. Servicios comerciales solo diseñados.

# Diapositiva 12 Demostración y límites
- Pruebas, pipeline y reporte ejecutables
- Revisar entorno y kernel de la primera guía
- Completar GitHub, autores y defensa de ambos
- Alta métrica en UCI no demuestra utilidad en botillería

Guion de cierre: qué aprendimos, qué evidencia existe y qué falta. Referencias completas en el informe. Asistencia de ChatGPT declarada; revisión humana pendiente de los integrantes.
