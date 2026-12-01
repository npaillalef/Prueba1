# PARTE 2: ejercicios E1–E4

Aquí están los ejercicios resueltos. El anteproyecto y la aplicación de botillería están en la carpeta hermana **PROYECTO**.

## Pasos sencillos en Windows

1. Ejecuta **INSTALAR_WINDOWS.bat** una vez. Crea `.venv` e instala `requirements.txt` (requiere Internet).
2. Ejecuta **REPRODUCIR_TODO.bat de esta carpeta**. Repite los ejercicios, sus pruebas y sus documentos.
3. Abre el [informe](informes/Informe_ejercicios_INFB6052.pdf), la [presentación](presentaciones/Presentacion_ejercicios.pptx) y el [reporte de resultados](reportes/reporte_clasificacion.html).

Se usa Python 3.12 o 3.14 de 64 bits. Si el lanzador `py` no está disponible, abre una terminal aquí y ejecuta `python instalar.py` con una versión admitida. No hace falta activar el entorno de PowerShell.

```powershell
py -3.14 instalar.py
.\.venv\Scripts\python.exe reproducir.py --todo
```

## Qué archivo corresponde a cada ejercicio

| Ejercicio | Código | Resultado que puedes mostrar |
| --- | --- | --- |
| E1: red propia | `src/red_desde_cero.py` | Gradientes, entrenamiento, curvas y predicciones. |
| E2: preparar datos | `src/etl.py` | Datos procesados, manifiesto y gráficos exploratorios. |
| E3: comparación | `src/experimentos.py` | Métricas de la red propia y scikit-learn con tres semillas. |
| E4: integrar resultados | `src/integracion.py` | Base SQLite y reportes HTML; carga repetida y actualización. |

`ejecutar.py` ejecuta E1–E4. Para mostrar solo esa ejecución:

```powershell
.\.venv\Scripts\python.exe ejecutar.py --require-library
```

## Dónde está cada cosa

- `src/`: código de los ejercicios.
- `datos/`: copia bruta atribuida, tablas procesadas y particiones.
- `resultados/`: métricas, predicciones, pesos de la red propia y registros de entrenamiento.
- `figuras_resultados/` y `reportes/`: gráficos y HTML para mostrar.
- `informes/` y `presentaciones/`: documentos y fuentes editables.
- `tests/`: pruebas de la red y de los datos.
- `build/`: generadores de documentos y empaquetado.
- `evidencias/`: registros de ejecución y comprobaciones.

Las particiones contienen 823/274/275 registros; semilla 2026 y escalado solo en entrenamiento. Las redes usan inicializaciones 17, 29 y 43. Se incluyen siete grupos y 1.925 predicciones contando la línea base. `configuracion/referencia_resultados.json` compara IDs y clases exactamente y probabilidades con tolerancia absoluta 1e-7. Tiempos y metadatos pueden variar entre equipos.

Para verificar resultados ya incluidos sin volver a entrenar:

```powershell
.\.venv\Scripts\python.exe reproducir.py --solo-verificar
```

La reproducción completa previa se hizo en Linux. La evidencia de esa ejecución se conserva; la reorganización incorpora comprobaciones propias. Las pruebas no equivalen a una defensa humana. El workflow remoto de GitHub queda preparado para Windows y Linux.

Para cambiar nombres y sección, edita **../equipo.json**. Los textos permanentes se modifican en `build/documentos.py`; regenerar reemplaza los Markdown/JSON de salida. Las diapositivas se regeneran con `build/presentaciones.py` y las plantillas incluidas. El gráfico de PowerPoint conserva su Excel editable.

Fuente de los datos: Banknote Authentication, UCI 267. Atribución y licencia en [LICENSE-DATOS.md](LICENSE-DATOS.md). Estos datos no son ventas de una botillería.

## Informe escrito en LaTeX

El informe tiene fuentes editables en **informes/latex/main.tex**. Abre esa carpeta en el editor LaTeX de Codex o usa Overleaf. También puedes compilar localmente con Tectonic o MiKTeX/TeX Live. La aplicación y los ejercicios no requieren LaTeX para ejecutarse; se necesita para regenerar sus informes PDF.

El comando build/documentos.py genera los .tex y compila el PDF. Agrega --solo-fuentes para generar solo las fuentes sin un compilador instalado. Las presentaciones siguen siendo PPTX editables.


**Informe LaTeX compilado y verificado:** Informe_ejercicios_INFB6052.pdf. Las fuentes completas están en informes/latex/.
