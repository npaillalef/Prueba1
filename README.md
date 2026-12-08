# INFB6052 · Presentación en Jupyter y proyecto de botillería

**Empieza por [00_COMENZAR.ipynb](00_COMENZAR.ipynb). Python 3.14 de 64 bits; un único entorno `.venv` en la raíz.**

## Preparar VS Code
1. Ejecuta `INSTALAR_JUPYTER.bat` una vez. Alternativa: `py -3.14 instalar.py`.
2. Abre esta carpeta completa en VS Code. Extensiones: Python y Jupyter.
3. Abre el notebook inicial y elige **.venv (Python 3.14)**. Si no aparece, selecciona el intérprete `.venv/Scripts/python.exe` desde el selector de kernels.
4. Usa Restart Kernel / Run All. Cada notebook funciona de forma independiente; los resultados ya están guardados.

| Notebook | Qué demuestra |
|---|---|
| [E1](PARTE%202/notebooks/E1_Red_desde_cero.ipynb) | Red propia, gradientes, XOR y entrenamiento |
| [E2](PARTE%202/notebooks/E2_Datos_ETL.ipynb) | Calidad, ETL, particiones y gráficos |
| [E3](PARTE%202/notebooks/E3_Comparacion.ipynb) | Comparación común con scikit-learn y tres semillas |
| [E4](PARTE%202/notebooks/E4_Integracion.ipynb) | SQLite, idempotencia y reporte actualizable |
| [Proyecto](PROYECTO/notebooks/Proyecto_Botilleria.ipynb) | Datos, regresión, test temporal y reposición |

Orden de exposición sugerido: E2 → E1 → E3 → E4 → Proyecto. Cada ejercicio identifica desarrollo, ejecución, análisis y justificación.

## Ejecutar y comprobar
Desde la raíz, sin activar PowerShell:
```powershell
.\.venv\Scripts\python.exe ejecutar_notebooks.py
.\.venv\Scripts\python.exe reproducir_todo.py --sin-pdf
```
`REPRODUCIR_JUPYTER.bat` ejecuta los seis notebooks y guarda HTML para ensayo en `vista_presentacion/` (no se versiona). `REPRODUCIR_TODO.bat` añade la regeneración de los informes y presentaciones de la propuesta original; necesita Tectonic/LaTeX. Sus documentos originales se conservan como antecedentes; el estado actual está en notebooks y PROYECTO/AVANCE_ACTUAL.md.

## Proyecto operativo
Ejecuta `PROYECTO/INICIAR_BOTILLERIA.bat` y abre http://127.0.0.1:8765. Si el puerto está ocupado, agrega `--port 8766` al lanzador.
Incluye inventario, compras/ventas, historial, exportación, importación de ventas diarias, entrenamiento local, pronóstico, evaluación y sugerencia de reposición.

**Dos fuentes separadas:** la botillería utiliza historial simulado de productos ficticios; el experimento UCI utiliza ventas abiertas de comercio británico. Ninguno acredita eficacia comercial de una botillería real. El método se selecciona con validación antes de test; se conserva la comparación aunque una referencia supere a la red.

## Datos y privacidad
Los CSV agregados UCI incluidos permiten ejecutar sin volver a descargar el Excel. La receta, licencia y hash están en PROYECTO/datos/uci/fuente.json y PROYECTO/DATOS.md. No se leen identificadores de clientes. Los datos aportados y sus modelos se guardan en carpetas privadas excluidas de Git. `.venv`, cachés y base personal de demo también se excluyen.

## Documentación y entrega
Autores y URL están en `equipo.json`; asignatura Herramientas de Ciencias de Datos y sección 491 confirmadas; carrera no informada. Repositorio: https://github.com/npaillalef/Prueba1. Las nuevas comprobaciones se guardan en `evidencias/`. Los registros anteriores describen la versión inicial y no sustituyen los nuevos.
La asistencia de ChatGPT está declarada. Ambos integrantes deben revisar el código, declarar sus aportes y ensayar la defensa.
