# INFB6052 · Proyecto Final: Gestión de Inventario y Pronóstico Semanal de Ventas

**Universidad Tecnológica Metropolitana (UTEM)** · Carrera: **Ingeniería Civil en Ciencia de Datos** · Sección **491**  
**Docente:** Dr. Ing. Michael Miranda Sandoval  
**Integrantes:** Nicolás Paillalef (código y análisis) · Matías Márquez (análisis, informes, presentación y revisión)  
**Repositorio:** https://github.com/npaillalef/Prueba1

---

## 1. Finalidad y alcance
Sistema local reproducible en Python y SQLite para apoyar decisiones semanales de reposición de inventario en una botillería pequeña. Integra registro transaccional de catálogo, compras y ventas, un pipeline ETL sin fuga temporal, comparación de redes neuronales (`MLPRegressor`) contra líneas base sencillas (*Últimos 7 días* y *Promedio 28 días*) y una regla parametrizable de sugerencia de reposición.

El repositorio conserva además la base metodológica de la Primera Prueba (`PARTE 2/`): red MLP programada en Python estándar puro con verificación por diferencias finitas (E1), ETL trazable sobre UCI Banknote (E2), comparación pareada con `scikit-learn` (E3) e integración idempotente en SQLite (E4).

## 2. Entregables principales
- **Informe técnico final (PDF):** `informes/proyecto_final.pdf`
- **Informe técnico final (LaTeX editable):** `informes/fuente_editable/proyecto_final.tex`
- **Presentación final (PDF):** `presentaciones/proyecto_final.pdf`
- **Presentación final (PowerPoint editable):** `presentaciones/fuente_editable/proyecto_final.pptx`
- **Guion de defensa (15 min):** `GUION_DEFENSA_FINAL.md`
- **Arquitectura real del proyecto:** `PROYECTO/ARQUITECTURA.md`

## 3. Arquitectura del proyecto (`PROYECTO/proyecto_botilleria/`)
- `datos_ventas.py`: ETL trazable para UCI Online Retail (DOI `10.24432/C5BW33`, CC BY 4.0) y generador de datos simulados (`demo_daily`, semilla 2026) con metadatos SHA-256.
- `pronostico.py`: validación diaria, ingeniería de características causales, partición temporal 60/20/20 con brecha de 7 días sin fuga, transformación `log1p`, comparación `MLPRegressor` vs. baselines, persistencia (`modelo.joblib`) y cálculo `replenishment()`.
- `app.py`: base operativa SQLite (`PRAGMA foreign_keys=ON`, restricciones `CHECK`, transacciones `BEGIN IMMEDIATE`) y servidor HTTP local (`127.0.0.1:8765`) con token CSRF.
- `panel.py`: interfaz web local de inventario, movimientos, importación/exportación CSV, evaluación y reposición.

## 4. Instalación y entorno reproducible
Entorno verificado: **Python 3.14.4** en entorno virtual `.venv` local (VS Code + extensiones Python y Jupyter; no se usa Google Colab). Dependencias fijadas en `requirements.txt` (`numpy 2.3.5`, `pandas 2.3.3`, `scikit-learn 1.8.0`, `matplotlib 3.10.8`, `joblib 1.6.0`).

```powershell
# Windows (desde la raíz del repositorio)
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## 5. Ejecución completa, pruebas y evidencias de entorno
```powershell
# 1. Guardar verificación de entorno y Git en evidencias/verificacion_entorno_git.txt
.\.venv\Scripts\python.exe verificar_entrega_git.py

# 2. Pruebas unitarias e integración
Push-Location PROYECTO
..\.venv\Scripts\python.exe -m unittest discover -s tests -v
..\.venv\Scripts\python.exe tests/probar_http.py
..\.venv\Scripts\python.exe -m proyecto_botilleria.eda
..\.venv\Scripts\python.exe verificar_resultados.py
Pop-Location

# 3. Reproducir experimentos y abrir panel local
.\.venv\Scripts\python.exe PROYECTO/ejecutar_avance.py
.\.venv\Scripts\python.exe ejecutar_notebooks.py
cd PROYECTO && ..\.venv\Scripts\python.exe -m proyecto_botilleria.app --port 8765
```

## 6. Resumen de resultados reales y limitaciones
- **UCI Online Retail (24 productos, test diario n=1.632 / semanal n=240):** `MLP (32, 16)` ganó en validación (MAE `241,71`), pero en test fue superado por *Promedio 28 días* (MAE `292,01` y WAPE `57,05%` vs. MAE `321,53` y WAPE `62,81%`; en test semanal: `288,37` vs. `290,74`). Se conserva el resultado sin re-seleccionar en test.
- **Simulación funcional (30 productos, 365 días):** *Promedio 28 días* ganó en validación (MAE `5,15`) y test (MAE `5,99`, WAPE `15,06%` vs. MLP `7,96`).
- **Limitaciones:** UCI proviene de comercio británico de otro dominio sin datos de quiebre de stock; la simulación es solo prueba funcional; la validación en terreno con una botillería chilena real queda como trabajo futuro.

## 7. Transparencia y declaración de IA
Se declara asistencia de **ChatGPT** y **Gemini** para estructuración modular de código, plantillas de pruebas, diseño de vistas/presentación y maquetación inicial en LaTeX. Ambos integrantes revisaron y ejecutaron localmente el código en `.venv`, validaron particiones sin fuga, métricas y pruebas automáticas, y asumen responsabilidad integral por la autoría y defensa individual.

## 8. Proyecto en Jupyter y antecedentes
Abre [Proyecto_Botilleria.ipynb](PROYECTO/notebooks/Proyecto_Botilleria.ipynb) en VS Code y selecciona el kernel **.venv (Python 3.14)**. Para registrar el kernel y preparar el entorno común usa `INSTALAR_JUPYTER.bat` desde la raíz.
El índice [00_COMENZAR.ipynb](00_COMENZAR.ipynb) conserva el acceso a los ejercicios E1-E4 como antecedentes. La entrega final se centra en el proyecto y en los documentos de las carpetas `informes/` y `presentaciones/` de la raíz.

## 9. Versión evaluada y cierre
La versión evaluada se identifica con la etiqueta Git `proyecto-final-2026-12-14`. Las cifras del informe se contrastan con `PROYECTO/resultados/`; el EDA reproducible del proyecto está en `PROYECTO/resultados/uci/eda.json` y `PROYECTO/figuras_resultados/`.
`verificar_entrega_git.py` guarda texto y JSON de entorno, dependencias y Git, informa fallos con código de salida y registra el intérprete `.venv`. En GitHub Actions también se ejecuta esta verificación.
El guion actualizado es `GUION_DEFENSA_FINAL.md`; el DOCX se conserva como borrador recibido. Ambos deben confirmar sus aportes y revisión humana, ensayar 7 min de exposición + 3 min de demo + 5 min de preguntas, y enviar personalmente los enlaces al docente. Ninguna prueba automática acredita el ensayo ni el envío del correo.
