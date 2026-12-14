# Guion Completo por Diapositiva — Defensa Final INFB6052 (15 minutos)

**Equipo:** Matías Márquez (análisis, informes, presentación y revisión) · Nicolás Paillalef (código y análisis)

**Distribución oficial del tiempo (Sección 5 de la Guía):**

* **Exposición:** 7 minutos (Diapositivas 1 a 9; Diapositiva 10 es respaldo de referencias).

* **Demostración en vivo:** 3 minutos.

* **Preguntas y defensa individual:** 5 minutos.

## Parte 1 · Exposición Oral (7:00 minutos)

### Diapositiva 1 — Portada (0:00 – 0:25 · Habla Matías)

> "Buenos días profesor y presentes. Somos Nicolás Paillalef y Matías Márquez, de Ingeniería Civil en Ciencia de Datos, Sección 491. Hoy presentamos nuestro Proyecto Final de INFB6052: un sistema local reproducible para gestionar el inventario y apoyar decisiones semanales de reposición en una botillería. En 7 minutos revisaremos el contexto del problema, los datos, la arquitectura, las ecuaciones de la red neuronal y los resultados reales obtenidos, para luego pasar a 3 minutos de demostración en vivo."

### Diapositiva 2 — Contexto y Continuidad (0:25 – 1:15 · Habla Matías)

> "El problema que abordamos es concreto: en una botillería de barrio, llevar el inventario a mano provoca dos errores opuestos. Por un lado, quiebres de stock entre viernes y domingo en productos de alta rotación; por otro, exceso de capital inmovilizado en artículos que salen poco. Nuestro sistema no automatiza compras ni reemplaza el criterio del dueño, sino que responde una decisión clara: **qué productos revisar y cuántas unidades sugerir para cubrir los próximos 7 días**. Respecto del anteproyecto de la Primera Prueba, implementamos el flujo completo —base SQLite, ETL, modelado temporal y panel web—, dejando declarada con honestidad la validación en una botillería real como trabajo futuro."

### Diapositiva 3 — Datos, Trazabilidad y EDA (1:15 – 2:15 · Habla Matías)

> "Como no contamos con ventas reales de una botillería local, no inventamos datos comerciales. Separamos estrictamente dos dominios: primero, el conjunto abierto **UCI Online Retail** de comercio británico con licencia CC BY 4.0, donde limpiamos más de 541 mil filas y seleccionamos 24 productos usando solo el primer 50% del calendario para evitar fuga; segundo, una **simulación propia de 30 productos** durante 365 días para probar el flujo operativo de la botillería. No leemos ni conservamos `CustomerID`, documentamos la política explícita de ceros —entendiendo que cero ventas registradas no significa demanda nula ni stock disponible— y a partir del EDA decidimos usar transformación `log1p`, variables cíclicas semanales y la métrica WAPE."
> *(Pase de posta: "Le doy la palabra a Nicolás para explicar la arquitectura técnica y la red neuronal.")*

### Diapositiva 4 — Arquitectura Real y Libre vs. Comercial (2:15 – 3:15 · Habla Nicolás)

> "El sistema está organizado en cuatro módulos desacoplados en Python: `datos_ventas.py` ejecuta el ETL con trazabilidad SHA-256; `pronostico.py` construye las variables causales, entrena y compara modelos; `app.py` administra la base SQLite con llaves foráneas, restricciones `CHECK` y transacciones atómicas `BEGIN IMMEDIATE` para impedir stock negativo; y `app.py` inicia el servidor y `panel.py` atiende la interfaz web local en `127.0.0.1:8765` protegido con token CSRF. Al comparar este stack libre con una alternativa comercial equivalente —como Azure Data Factory, Azure SQL y Power BI—, recomendamos la solución local para una botillería única por su costo nulo de licencias y privacidad en disco, reservando la nube solo si el negocio escala a múltiples sucursales."

### Diapositiva 5 — La Red Neuronal: Base E1–E4 y MLPRegressor (3:15 – 4:15 · Habla Nicolás)

> "Para la red neuronal partimos desde la base matemática de la Primera Prueba: en `PARTE 2`, implementamos un perceptrón multicapa `4–8–1` desde cero usando solo Python estándar, con activación `tanh`, salida sigmoide, pérdida BCE calculada desde el logit para evitar `log(0)`, retropropagación exacta y actualización simultánea. Verificamos cada gradiente por diferencias finitas con un error máximo de `3.1 × 10^-12`, alcanzando `99.59%` de F1 en Banknote. Con esa base verificada, en el proyecto implementamos `MLPRegressor` de dos capas ocultas `(32, 16)` con activación `ReLU`, optimizador `Adam`, regularización L2 y objetivo transformado con `ln(1 + y)` para estabilizar la asimetría de las ventas."

### Diapositiva 6 — Validación sin Fuga Temporal y Reposición (4:15 – 5:00 · Habla Nicolás)

> "En series temporales, mezclar filas aleatoriamente filtra información del futuro hacia el pasado. Por eso `split_temporal()` corta el calendario en 60% entrenamiento, 20% validación y 20% prueba dejando una **brecha de 7 días** verificada mediante `assert`, de modo que ninguna etiqueta de entrenamiento o validación cruce la frontera del conjunto siguiente. Además, el escalador y el codificador one-hot se ajustan solo en entrenamiento. Finalmente, el modelo elegido en validación alimenta `replenishment()`, que calcula el stock objetivo según el plazo de entrega, días de revisión y stock de seguridad, descontando existencias y pedidos en tránsito."
> *(Pase de posta: "Matías presentará los resultados experimentales y las conclusiones.")*

### Diapositiva 7 — Resultados Reales Comparados (5:00 – 6:00 · Habla Matías)

> "Aquí observamos el resultado más revelador del proyecto. En UCI Online Retail, el modelo `MLP (32, 16)` ganó en validación con un MAE de `241.71` unidades, por lo que fue el candidato seleccionado. Sin embargo, al abrir el conjunto de prueba reservado, el **Promedio de 28 días** obtuvo mejor desempeño con un MAE de `292.01` y WAPE de `57.05%`, frente a `321.53` y `62.81%` de la red neuronal. Al evaluar orígenes semanales sin solapamiento, ambos quedan prácticamente empatados (`288.37` contra `290.74`). En la simulación funcional, el Promedio de 28 días ganó desde validación con MAE `5.99` en prueba. Siguiendo el protocolo científico, conservamos intactos estos resultados sin re-seleccionar en test."

### Diapositiva 8 — Hoja de Ruta de la Demostración (6:00 – 6:20 · Habla Matías)

> "En los próximos 3 minutos de demostración en vivo, Nicolás ejecutará en nuestro entorno `.venv` local: la verificación del entorno y Git, la batería de pruebas unitarias e integración HTTP con rechazo de CSRF, la ejecución del pipeline predictivo y la operación en vivo del panel web en `127.0.0.1:8765`."

### Diapositiva 9 — Discusión Crítica, Límites y Aportes (6:20 – 7:00 · Habla Matías)

> "En conclusión, ¿por qué el promedio móvil de 28 días superó al MLP en la prueba de UCI? Una posible explicación es el cambio de nivel del periodo de prueba y la escasa historia disponible. Es una hipótesis compatible con la serie; no hemos aislado el efecto de Navidad ni demostrado que cause la diferencia. El promedio utiliza observaciones recientes, pero este experimento no prueba superioridad general. Reconocemos con claridad nuestras limitaciones: faltan datos reales de una botillería chilena, registro de quiebres de stock y variables de promociones. El trabajo se repartió entre Nicolás en código y análisis técnico, y yo en análisis de resultados, informes, presentación y revisión, declarando el apoyo verificado de ChatGPT y Gemini. Muchas gracias; damos paso a la demostración."

## Parte 2 · Demostración Funcional en Vivo (3:00 minutos)

**Roles:** Nicolás opera teclado y terminal en VS Code (`.venv` ya activado); Matías va narrando en voz alta lo que aparece en pantalla para no tener silencios.

1. **0:00 – 0:40 | Entorno y Git**

   * Ejecutar `python verificar_entrega_git.py` (o `python --version`, `python -m pip check`, `git status`, `git log --oneline -n 5`).

   * **Matías narra:** *"Verificamos Python 3.14 en nuestro entorno virtual local `.venv`, dependencias limpias y la versión exacta del repositorio en GitHub."*

2. **0:40 – 1:30 | Pruebas automáticas (casos normales y de error)**

   * Desde la raíz: `Push-Location PROYECTO`; ejecutar `python -m unittest discover -s tests -v` y `python tests/probar_http.py`; volver con `Pop-Location`. Usar siempre `.venv`.

   * **Matías narra:** *"Todas las pruebas unitarias de inventario, no fuga temporal y reposición pasan, y la prueba HTTP confirma que el servidor rechaza cantidades negativas, stock insuficiente y tokens CSRF inválidos."*

3. **1:30 – 3:00 | Panel Operativo y Salidas Reales**

   * Abrir `http://127.0.0.1:8765` (lanzado con `python -m proyecto_botilleria.app --port 8765` desde `PROYECTO/`).

   * Registrar **1 venta válida** (mostrar cómo baja el stock y aparece en el historial), intentar **1 venta superior al stock** (mostrar el mensaje de rechazo controlado) y mostrar la vista de **pronóstico y sugerencia de reposición** con las métricas de `uci` y `demo`.

## Parte 3 · Preguntas de Defensa Individual (5:00 minutos · Guía rápida)

| Pregunta probable del docente | Quién responde mejor / Idea clave | 
| ----- | ----- | 
| *¿Cómo garantizan que no hay fuga de datos?* | **Ambos:** (1) selección de 24 SKU UCI solo en primer 50% del calendario, (2) brecha de 7 días con `assert` en `split_temporal()`, (3) `StandardScaler` y `OneHotEncoder` ajustados solo en `train`. | 
| *¿Por qué el Promedio 28d le ganó al MLP en test UCI?* | **Ambos:** el cambio de nivel y la historia corta son hipótesis; no se aisló una causa. Se conserva la selección de validación y se informa el resultado desfavorable. |
| *¿Cómo funciona `bce_logit` y por qué no usar `log(sigmoid(z))`?* | **Nicolás:** evita redondear la sigmoide a 0/1 y calcular log(0). Fórmula estable: `max(z,0) - y*z + log1p(exp(-abs(z)))`. Es un antecedente de E1; el proyecto usa pérdida cuadrática en escala log. |
| *¿Qué pasa si cambia `lead_days` o `pending` en reposición?* | **Nicolás:** `replenishment()` recalcula `ceil((ŷ7/7)*(lead+review)+safety) - stock - pending` acotado a `>= 0`; asume tasa diaria constante si `lead+review != 7`. | 
| *¿Por qué eligieron stack libre en vez de Azure?* | **Ambos:** para un local único el volumen actual permite ejecución local, sin licencias comerciales. Deben considerarse también respaldo, mantenimiento y seguridad; no afirmamos latencia ni capacidad que no medimos. |

**Revisión de la guía:** en la diapositiva 9, presentar el cambio estacional como hipótesis, no causa demostrada. La guía no exige repetir E1-E4. Priorizar el proyecto en los 7 minutos y conservar esos antecedentes para preguntas. Este Markdown contiene el guion corregido; el DOCX conserva el borrador recibido.
