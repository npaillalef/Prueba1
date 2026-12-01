# Diapositiva 1 Gestión de inventario con predicción de ventas
- Nicolas Paillalef
- Matias Marquez
- Herramientas de Ciencias de Datos 491

Presentar la idea como anteproyecto. No existe una botillería asociada ni datos propios. No declarar resultados comerciales. Integrantes: Nicolas Paillalef; Matias Marquez. Herramientas de Ciencias de Datos 491. Repositorio: https://github.com/npaillalef/Prueba1

# Diapositiva 2 Problema y decisión
- Necesidad plausible de ordenar ventas e inventario
- Usuario: encargado del local
- Decisión: revisar qué reponer y con qué cobertura
- El encargado mantiene la decisión de compra

Distinguir necesidad plausible de diagnóstico realizado en una empresa. Fuente: guía de anteproyecto [1].

# Diapositiva 3 Objetivo y alcance
- Integrar registros, existencias y estimaciones de ventas
- Un local y 30 productos ficticios para pruebas
- Registrar compras recibidas y ventas
- Evaluar un método predictivo frente a reglas sencillas

El sistema inicial registra movimientos. El entrenamiento de regresión corresponde al desarrollo futuro. No confundir con E1 clasificador.

# Diapositiva 4 Datos para comenzar desde cero
- Simulados: funcionalidad del inventario
- Reales abiertos: primera evaluación analítica
- Online Retail de UCI es de otro dominio
- Datos propios: etapa posterior con autorización

Fuente: Chen (2015), https://archive.ics.uci.edu/dataset/352/online+retail, CC BY 4.0. No atribuir datos británicos de regalos a una botillería chilena.

# Diapositiva 5 Registros necesarios
- Producto, fecha, cantidad y precio
- Compras, recepciones y existencias
- Promociones conocidas y plazo de entrega
- Distinguir ventas cero, falta de carga y agotamiento

Las ventas observadas pueden estar limitadas por stock. Sin inventario no se reconstruye toda la demanda ni las ventas perdidas.

# Diapositiva 6 Arquitectura propuesta
- Captura local y SQLite
- ETL trazable y tabla producto por día
- Red de regresión y líneas base
- Reportes de existencias y ventas previstas

Fuentes: Python sqlite3 y MLPRegressor. Comparación comercial por responsabilidades en el informe. No se contrataron servicios de pago.

# Diapositiva 7 La tarea de la red neuronal
- Entradas: ventas anteriores, calendario y producto
- MLP pequeña compartida entre productos
- Salida: unidades vendidas en los próximos siete días
- Solo información disponible al emitir la predicción

Fuente: https://scikit-learn.org/stable/modules/generated/sklearn.neural_network.MLPRegressor.html. La salida de regresión es distinta de la clase binaria de E1.

# Diapositiva 8 Evaluación temporal
- Entrenar con el pasado y evaluar fechas posteriores
- Separar horizontes futuros entre particiones
- Referencia: repetir ventas de los últimos siete días
- MAE en unidades y revisión por producto

Fuente: Hyndman y Athanasopoulos, https://otexts.com/fpp3/toolbox.html. Excluir orígenes cuyas etiquetas de siete días crucen al siguiente bloque.

# Diapositiva 9 Criterios de aceptación
- Movimientos correctos y persistentes
- Comparación en los mismos productos y fechas
- MAE inferior al baseline para justificar la red
- Beneficio comercial exige prueba en un negocio real

No prometer porcentajes de exactitud ni ahorros. Si no mejora la referencia, se conserva el modelo sencillo y se documenta.

# Diapositiva 10 Plan para dos integrantes
- Semanas 1 y 2: requisitos y datos
- Semanas 3 y 4: gestión, EDA y referencias
- Semanas 5 a 7: red, evaluación e integración
- Semana 8: revisión y defensa conjunta

Cronograma estimado desde un inicio autorizado, no una fecha oficial. Integrante 1: datos y modelo. Integrante 2: base e interfaz. Ambos revisan y defienden todo.

# Diapositiva 11 Riesgos y mitigaciones
- Sin datos locales: validación abierta y posterior adaptación
- Historial corto: método base y recopilación progresiva
- Fuga temporal: ventanas y separación de horizontes
- Errores de inventario: validaciones y transacciones

Separar simulación y observaciones. No usar datos personales de clientes cuando producto, fecha y cantidad bastan. Revisar riesgo de decisiones de compra incorrectas.

# Diapositiva 12 Entregables y desarrollo futuro
- Anteproyecto y fuentes editables
- Base funcional de ventas e inventario
- Plan reproducible para la red de regresión
- Validación local pendiente de un negocio y sus datos

Fuentes completas en el anteproyecto. Asistencia de ChatGPT declarada. Completar nombres, aportes reales, URL de GitHub y revisión humana. La propuesta no presenta resultados comerciales como obtenidos.
