# Problema y contexto de uso

Proponemos un sistema de gestión de inventario con predicción de ventas para una botillería futura. Partimos sin una empresa asociada ni registros propios. Por eso formulamos una necesidad plausible y un plan de validación, sin afirmar que hemos diagnosticado pérdidas, quiebres o hábitos de un establecimiento real. El destinatario del sistema es el encargado de ventas y reposición de un local.

La decisión que buscamos apoyar es qué productos revisar para reponer y con qué cobertura, utilizando ventas históricas, existencias y condiciones de abastecimiento. El sistema registrará movimientos y presentará información; una persona decidirá las compras. La utilidad comercial, la reducción de faltantes o el ahorro son resultados esperados que requieren observación posterior.

Un registro ordenado puede apoyar consultas de existencias, movimiento por producto y seguimiento de compras recibidas. El componente de ciencia de datos estimará unidades vendidas durante los próximos siete días. Esa estimación debe evaluarse con observaciones posteriores a las usadas para aprender y compararse con una regla sencilla.

El alcance inicial es un solo local, 30 productos ficticios para comprobar las funciones y una aplicación local. El alcance analítico se evaluará inicialmente con un conjunto real abierto de comercio. Los productos del conjunto abierto no se presentarán como ventas de alcohol en Chile. Su dominio distinto limita cualquier inferencia para una botillería.

El primer prototipo entregado registra compras recibidas y ventas, actualiza existencias y exporta el catálogo. Sus nombres y precios son ficticios. La red de regresión comercial es una etapa de desarrollo propuesta. La red clasificadora entrenada en los ejercicios acredita fundamentos técnicos, pero no demuestra capacidad para pronosticar este negocio.

La pregunta verificable es: ¿una red neuronal multicapa puede estimar ventas semanales con menor error que una regla basada en ventas recientes, bajo el mismo horizonte y evaluación temporal, y entregar esa información de forma utilizable para revisar la reposición? [1,9]

# Objetivos y alcance funcional

Objetivo general: desarrollar y evaluar un prototipo que integre registros de ventas y movimientos de inventario con una red neuronal para estimar ventas de los próximos siete días y apoyar futuras decisiones de reposición de una botillería.

Objetivos específicos: definir un esquema de datos y documentar su procedencia; construir un ETL con controles de calidad y trazabilidad; implementar el registro de productos y movimientos; entrenar una red de regresión y compararla con líneas base bajo evaluación temporal; presentar existencias, estimaciones y limitaciones en una interfaz local y evaluar tareas de uso.

| Función | Criterio verificable |
| --- | --- |
| Catálogo | Código único, categoría, formato y precio no negativo |
| Compras recibidas | Aumentan existencias una sola vez por movimiento |
| Ventas | Descuentan existencias; rechazan cantidades imposibles |
| Reporte | Conteos y exportación coinciden con la base |
| Pronóstico futuro | Incluye fecha de origen, horizonte, modelo y error observado |
| Reposición futura | Expone supuestos y permite revisión humana |

La versión académica prioriza integridad y trazabilidad. Una compra en tránsito se distinguirá de una compra recibida: las unidades pendientes no incrementan existencias físicas. Los errores de captura se corregirán con movimientos trazables en una evolución del prototipo.

El alcance de esta etapa no incluye venta por Internet, pagos, emisión tributaria, operación de múltiples sucursales ni integración con hardware comercial. Esas ampliaciones requieren requisitos y validaciones propias. Las tareas seleccionadas permiten concentrar el trabajo de dos integrantes en un flujo demostrable y una evaluación predictiva defendible.

# Fuentes y estrategia de datos

Usaremos dos fuentes con funciones separadas. Un catálogo ficticio y movimientos simulados servirán para probar el programa, sus reglas y sus reportes. Para explorar la red de regresión, proponemos Online Retail de UCI: transacciones reales de un comercio británico, disponibles bajo CC BY 4.0. La ficha informa 541.909 registros y variables como código, fecha, cantidad y precio [8]. Su descarga y limpieza corresponden a una etapa futura del anteproyecto.

Los datos abiertos no contienen un inventario confiable de una botillería local ni permiten reconstruir por sí solos tiempos de proveedor o ventas perdidas. No mezclaremos existencias simuladas con ventas reales para afirmar eficacia comercial. Los experimentos con simulación se identificarán y se reportarán separados de los experimentos con datos observados.

| Campo | Unidad y función | Disponibilidad prevista |
| --- | --- | --- |
| codigo_producto | ID estable por presentación | Fuente abierta o catálogo |
| fecha_venta | Fecha y hora de la transacción | Fuente abierta |
| cantidad | Unidades del producto | Fuente abierta |
| precio_unitario | Moneda de la fuente; CLP en demo | Fuente abierta o demo |
| tipo_movimiento | Venta, devolución, compra, ajuste | Negocio futuro |
| stock_disponible | Unidades físicas por fecha | Negocio futuro |
| promocion | Condición conocida al pronosticar | Negocio futuro |
| fecha_recepcion | Fecha real de recepción | Negocio futuro |
| plazo_proveedor | Días entre pedido y recepción | Negocio futuro |

Se documentarán fuente, licencia, fecha de obtención, archivo, versión, hash, diccionario y reglas de exclusión. Las cancelaciones, devoluciones y cantidades negativas se separarán de ventas válidas con conteos explícitos. Un precio ausente o una fecha inválida generará una incidencia; no se imputará en silencio.

Para una futura botillería acordaremos autorización para exportar transacciones y movimientos. El análisis requiere producto, tiempo y cantidad; no necesita nombres, RUT ni contactos de clientes. Comenzaremos con el historial que exista y evaluaremos si permite el horizonte elegido. Un historial corto no acredita estacionalidad anual.

# Adquisición ETL y arquitectura

La adquisición conservará los archivos recibidos en un directorio bruto. El ETL validará esquema, codificación, fechas, cantidades, claves, duplicados y monedas. Guardará los incidentes y producirá tablas limpias con IDs trazables al origen. La carga será idempotente mediante claves de fuente y política documentada.

La tabla analítica tendrá una fila por producto y día abierto con información disponible al cierre de ese día. Un día sin registro no se considerará automáticamente una venta cero: primero se revisará si el local estaba abierto, si faltó una carga o si el producto estaba agotado. Las devoluciones se mantendrán identificadas para evitar confundir ventas brutas y netas.

| Capa | Responsabilidad | Herramienta propuesta |
| --- | --- | --- |
| Captura | Productos y movimientos | Interfaz Python local |
| Operación | Persistencia e integridad | SQLite |
| Preparación | Validación y agregación | Python, Pandas y NumPy |
| Modelado | Red y referencias comparables | MLPRegressor y métodos base |
| Entrega | Existencias, reportes y estimaciones | Interfaz local y CSV |
| Trazabilidad | Versiones, configuración y evidencias | Git, manifiestos y logs |

Elegimos ETL porque las transformaciones se realizan en Python antes de persistir las tablas analíticas. Para un local y un equipo de dos personas reduce componentes operativos. SQLite permite comenzar con almacenamiento en disco sin un servidor separado [4]. Las conexiones y parámetros se mantendrán configurables para una evolución posterior.

El esquema futuro distingue productos, proveedores, ventas, detalle de ventas, compras, detalle de compras y movimientos. Las claves foráneas conectan los detalles con sus cabeceras y productos. El inventario deberá reconciliarse con movimientos y conteos físicos; las operaciones que afectan stock deben ser transaccionales.

Una alternativa comercial puede utilizar almacenamiento de objetos, Data Factory para ingesta, un proceso Python para el modelo, Azure SQL para tablas y Power BI para reportes [5-7]. Se evaluaría cuando los usuarios y la operación justifiquen sus costos. Esta alternativa es un diseño documental, sin contratación de servicios.

# Diseño de la red neuronal

La tarea será regresión supervisada. Para cada producto y fecha de origen t, la referencia será la suma de unidades vendidas entre t+1 y t+7. Al pronosticar al cierre de t solo se usarán observaciones anteriores o conocidas en ese momento. La red aprenderá a estimar ventas observadas, que pueden estar limitadas por disponibilidad; no se confundirá esta etiqueta con demanda no atendida.

Las entradas candidatas son ventas de los últimos 7 y 28 días, ventas del mismo día de semanas previas, variabilidad reciente, calendario y una codificación del producto o categoría. El precio o promoción futura solo se incorporará si está planificado y disponible al emitir el pronóstico. El stock posterior y las ventas del horizonte objetivo quedan excluidos para prevenir fuga.

Proponemos una MLP compartida entre productos, inicialmente con una capa oculta pequeña de 8 o 16 neuronas. La cantidad de entradas dependerá de la codificación final. La salida tendrá una neurona para la cantidad semanal. MLPRegressor permite este tipo de tarea con datos tabulares [10]. No fijamos como necesaria una arquitectura profunda, una LSTM o una GPU.

Estandarizaremos las entradas con estadísticas de entrenamiento. Se podrá escalar también la etiqueta, ajustando e invirtiendo la transformación dentro del protocolo. Una configuración inicial comparará tamaños pequeños, regularización y tasas de aprendizaje con un presupuesto acotado. El optimizador y la semilla quedarán registrados. La selección se hará con validación temporal.

La salida numérica podrá ser fraccional como valor esperado de ventas. Si se impone un límite inferior de cero se declarará y aplicará antes de calcular las métricas de todos los modelos comparables. El redondeo a cajas o unidades de compra se realizará en una etapa posterior y no se confundirá con la evaluación del pronóstico.

La estimación será una entrada del módulo de reposición. Para calcular una compra harán falta cobertura de revisión, plazo de entrega, stock de seguridad, existencias y pedidos que llegarán dentro del horizonte. No se supondrá que un pronóstico de siete días cubre cualquier plazo de proveedor. Esos parámetros se acordarán con el negocio futuro.

# Validación y criterios de éxito

La primera línea base repetirá las unidades de los últimos siete días para el horizonte siguiente. Una segunda usará el promedio de ventanas semanales anteriores disponibles. Ambas se calcularán para los mismos productos, fechas y horizonte que la red. El objetivo es comprobar si la complejidad adicional reduce un error relevante, no presuponer que una red siempre supera una regla sencilla.

Separaremos entrenamiento, validación y test por fecha de origen, usando aproximadamente 60/20/20 cuando el historial lo permita. Las fechas finales se justificarán según disponibilidad y patrones. Como las etiquetas abarcan siete días futuros, se excluirán orígenes de entrenamiento cuyos días objetivo alcancen validación o test. Se aplicará una separación de al menos siete días en los límites correspondientes.

Antes de abrir el test final, se realizará validación con ventanas temporales que avanzan. Transformaciones, selección de productos y parámetros se ajustarán solo con información anterior a cada origen. El test permanecerá reservado hasta fijar el método. Este diseño respeta que una decisión real no conoce observaciones futuras [9].

| Dimensión | Medición prevista |
| --- | --- |
| Error principal | MAE en unidades por producto y horizonte |
| Errores grandes | RMSE como complemento |
| Escala del negocio | Error absoluto agregado y, si hay ventas positivas, WAPE |
| Variabilidad | Resultados por producto, ventana y varias inicializaciones |
| Integridad | Casos de venta, compra, rechazo y persistencia |
| Uso | Éxito y tiempo de tareas acordadas con un usuario futuro |

Criterio predictivo propuesto: MAE inferior a la línea base en las mismas ventanas reservadas, acompañado de revisión por producto y de los errores de mayor impacto. El margen económicamente relevante se definirá antes de una evaluación comercial con los costos del negocio. Si no se supera la referencia, se conservará el método sencillo y se documentará el resultado.

Los datos simulados solo acreditarán funcionalidad y escenarios bajo sus supuestos. Para demostrar menos quiebres o una mejor política de compras se necesitarán inventario, entregas y una evaluación operativa; las ventas por sí solas no bastan. La generalización al negocio futuro continuará siendo una pregunta abierta.

# Planificación para dos integrantes

El cronograma propone ocho semanas desde el inicio autorizado del desarrollo. Es una estimación de trabajo, no una fecha oficial de evaluación. La disponibilidad de datos reales, permisos y tiempo académico puede obligar a ajustar etapas. Ambos integrantes revisarán y explicarán las decisiones de todas las capas.

| Semanas | Actividad y dependencia | Entregable |
| --- | --- | --- |
| 1 | Requisitos, fuente y diccionario | Alcance, esquema y plan de datos |
| 2 | ETL después de definir esquema | Tablas limpias y reporte de calidad |
| 3 | Gestión de catálogo y movimientos | Prototipo operativo y pruebas |
| 4 | EDA y líneas base con datos limpios | Variables y evaluación inicial |
| 5 y 6 | Red y selección temporal | Configuraciones y resultados de validación |
| 7 | Test fijado e integración | Resultados finales y reporte |
| 8 | Revisión conjunta y documentación | Entrega reproducible y demostración |

| Responsable propuesto | Trabajo principal | Revisión compartida |
| --- | --- | --- |
| Integrante 1 | Datos, ETL y experimentos | Modelo de datos e interfaz |
| Integrante 2 | Persistencia, interfaz y pruebas | Preparación y evaluación del modelo |
| Ambos | Integración, informe y presentación | Reproducibilidad y defensa completa |

Se requiere un computador capaz de ejecutar Python en CPU, espacio para datos y copias, un editor, Git y acceso a la fuente abierta. No se presupuestan servicios de pago para el prototipo. Las dependencias se fijarán tras verificar compatibilidad. Se conservarán semillas, configuraciones y procedimientos para reconstruir resultados.

La fase actual entrega diseño, fuentes de código y una base funcional de inventario. Las etapas de obtención de transacciones minoristas, entrenamiento de regresión y prueba en un negocio corresponden al desarrollo futuro. El conjunto Banknote usado en los ejercicios no alimenta el inventario ni se presenta como historial de ventas.

# Riesgos trazabilidad y resultados esperados

| Riesgo | Consecuencia | Mitigación prevista |
| --- | --- | --- |
| No hay negocio asociado | Sin validación local | Evaluación abierta inicial; buscar colaboración posterior |
| Poco historial | Estimación inestable | Baselines y recopilación progresiva |
| Fuente de otro dominio | Transferencia incierta | Reportar límites y reentrenar con datos locales |
| Agotamientos | Ventas subestiman demanda | Registrar disponibilidad y analizar periodos afectados |
| Fuga temporal | Error artificialmente bajo | Ventanas anteriores y separación de horizontes |
| Simulación demasiado simple | Optimismo engañoso | Separar evidencia simulada y observada |
| Fallo de captura o stock | Sugerencias incorrectas | Validaciones, transacciones y conciliación |

Esperamos obtener un flujo reproducible de registros a reportes y una comparación entre una red y referencias sencillas. La aceptación comercial requiere posteriormente un usuario, datos propios y una evaluación de errores y costos. No declaramos aumento de ventas, ahorros ni exactitudes que no se hayan medido.

| Aprendizaje de la prueba | Aplicación al proyecto |
| --- | --- |
| E1 Red propia y backprop | Comprender y comprobar el aprendizaje |
| E2 ETL y trazabilidad | Preparar transacciones y variables sin fuga |
| E3 Biblioteca y protocolo | Implementar y comparar regresión de forma controlada |
| E4 Persistencia y reporte | Conectar datos y estimaciones con decisiones |

Se documentarán supuestos, licencias y cambios de versión. La asistencia de ChatGPT comprendió la formulación, programación y redacción inicial. Las pruebas automáticas acreditadas se adjuntan por separado; los estudiantes completarán nombres, aportes reales, revisión humana y correcciones antes de defender. Los resultados futuros no se presentan como hallazgos actuales.

# Referencias

[1] Miranda Sandoval, M. (2026). Primera Prueba y Anteproyecto. INFB6052 Herramientas para Ciencia de Datos. Universidad Tecnológica Metropolitana. Guía facilitada por el estudiante.

[4] Python Software Foundation. sqlite3. https://docs.python.org/3/library/sqlite3.html. Consulta: 30 de noviembre de 2026.

[5] Microsoft. Introduction to Azure Data Factory. https://learn.microsoft.com/en-us/azure/data-factory/introduction. Consulta: 30 de noviembre de 2026.

[6] Microsoft. Azure SQL Database overview. https://learn.microsoft.com/en-us/azure/azure-sql/database/sql-database-paas-overview. Consulta: 30 de noviembre de 2026.

[7] Microsoft. Power BI overview y guía de licenciamiento. https://learn.microsoft.com/en-us/power-bi/fundamentals/power-bi-overview y https://learn.microsoft.com/en-us/power-bi/enterprise/service-admin-licensing-organization. Consulta: 30 de noviembre de 2026.

[8] Chen, D. (2015). Online Retail [conjunto de datos]. UCI Machine Learning Repository. DOI: 10.24432/C5BW33. https://archive.ics.uci.edu/dataset/352/online+retail. Licencia CC BY 4.0. Consulta: 30 de noviembre de 2026.

[9] Hyndman, R. J., y Athanasopoulos, G. Forecasting Principles and Practice, 3.ª edición. Capítulo 5. https://otexts.com/fpp3/toolbox.html. Consulta: 30 de noviembre de 2026.

[10] scikit-learn. MLPRegressor. https://scikit-learn.org/stable/modules/generated/sklearn.neural_network.MLPRegressor.html. Consulta: 30 de noviembre de 2026.
