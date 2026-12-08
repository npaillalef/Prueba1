"""Aplica ajustes de compatibilidad a los lanzadores y actualiza la guía del repositorio."""
from pathlib import Path
import json
import re

ROOT=Path(__file__).resolve().parent


def write(relative,text):
    path=ROOT/relative;path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(text.strip()+'\n',encoding='utf-8')


write('reproducir_todo.py','from flujo_jupyter import main\nif __name__=="__main__":raise SystemExit(main())')
write('REPRODUCIR_TODO.bat',r'''
@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo Ejecute primero INSTALAR_JUPYTER.bat.
  exit /b 1
)
".venv\Scripts\python.exe" -X utf8 reproducir_todo.py %*
exit /b %ERRORLEVEL%
''')
write('PROYECTO/INICIAR_BOTILLERIA.bat',r'''
@echo off
cd /d "%~dp0"
if not exist "..\.venv\Scripts\python.exe" (
  echo Ejecute INSTALAR_JUPYTER.bat desde la carpeta raiz.
  exit /b 1
)
"..\.venv\Scripts\python.exe" -X utf8 -m proyecto_botilleria.app %*
exit /b %ERRORLEVEL%
''')
write('PROYECTO/COMPROBAR_PROTOTIPO.bat',r'''
@echo off
cd /d "%~dp0"
"..\.venv\Scripts\python.exe" -X utf8 -m unittest discover -s tests -v
exit /b %ERRORLEVEL%
''')
write('PARTE 2/INSTALAR_WINDOWS.bat',r'@echo off'+'\n'+r'cd /d "%~dp0.."'+'\n'+r'call INSTALAR_JUPYTER.bat')
write('PARTE 2/REPRODUCIR_TODO.bat',r'@echo off'+'\n'+r'cd /d "%~dp0.."'+'\n'+r'".venv\Scripts\python.exe" -X utf8 ejecutar_notebooks.py --solo "PARTE 2"'+'\n'+r'exit /b %ERRORLEVEL%')
write('PARTE 2/instalar.py','from pathlib import Path\nimport runpy\nrunpy.run_path(str(Path(__file__).resolve().parents[1]/"instalar.py"),run_name="__main__")')
app=ROOT/'PROYECTO/proyecto_botilleria/app.py'
text=app.read_text(encoding='utf-8')
text=re.sub(r'\A""".*?"""', '"""Aplicación local de inventario y pronóstico. Ejecute con el entorno .venv de la raíz."""',text,count=1,flags=re.S)
start,end=text.index('def page('),text.index('def serve(')
text=text[:start]+'''def page(message="",db=DB,token=""):
    from .panel import render
    return render(db,token,message)


def make_server(port=8765,db=DB,quiet=False):
    from .panel import build_handler
    db=Path(db)
    initialize(db)
    token=secrets.token_urlsafe(32)
    return HTTPServer(("127.0.0.1",port),build_handler(db,token,quiet))


'''+text[end:]
app.write_text(text,encoding='utf-8')
write('.github/workflows/reproducible.yml','''
name: Jupyter y proyecto - Python 3.14
on: [push, pull_request, workflow_dispatch]
permissions:
  contents: read
jobs:
  reproducir:
    strategy:
      fail-fast: false
      matrix:
        os: [ubuntu-latest, windows-latest]
    runs-on: ${{ matrix.os }}
    steps:
      - uses: actions/checkout@v7
      - uses: actions/setup-python@v7
        with:
          python-version: '3.14'
          cache: pip
          cache-dependency-path: requirements.txt
      - run: python instalar.py
      - name: Pruebas y notebooks desde cero
        shell: bash
        run: |
          if [ "$RUNNER_OS" = "Windows" ]; then
            .venv/Scripts/python.exe -X utf8 reproducir_todo.py --sin-pdf
          else
            .venv/bin/python -X utf8 reproducir_todo.py --sin-pdf
          fi
''')
write('README.md',r'''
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
Autores y URL están en `equipo.json`; falta confirmar carrera/sección real. Repositorio: https://github.com/npaillalef/Prueba1. Las nuevas comprobaciones se guardan en `evidencias/`. Los registros anteriores describen la versión inicial y no sustituyen los nuevos.
La asistencia de ChatGPT está declarada. Ambos integrantes deben revisar el código, declarar sus aportes y ensayar la defensa.
''')
write('PARTE 2/README.md','''
# PARTE 2 · E1-E4 en Jupyter
Abra `../00_COMENZAR.ipynb` o los cuatro notebooks de `notebooks/` en VS Code.
Kernel: `.venv (Python 3.14)` de la raíz. Cada notebook tiene desarrollo, ejecución, análisis y justificación y puede ejecutarse desde cero.
La red de E1 continúa construida con operaciones propias de Python; Jupyter organiza sus celdas, demostraciones y gráficos. E2/E3 usan las bibliotecas correspondientes.
La instalación común se realiza con `../INSTALAR_JUPYTER.bat`. Los scripts en `src/` se conservan como implementación reusable y referencia verificable.
Los informes/PPTX iniciales están en `informes/` y `presentaciones/`. Para la defensa actual use los notebooks y sus resultados ejecutados.
''')
write('PROYECTO/README.md','''
# PROYECTO · Inventario, pronóstico y evaluación
Empieza en `notebooks/Proyecto_Botilleria.ipynb`, con el kernel `.venv (Python 3.14)` de la raíz.

## Panel local
`INICIAR_BOTILLERIA.bat`: http://127.0.0.1:8765. Alternativa desde esta carpeta: `../.venv/Scripts/python.exe -m proyecto_botilleria.app --port 8766`.
Vistas: inventario, movimientos, pronóstico/reposición, evaluación, experimento UCI e importación CSV.

## Modelos y datos
Se entrenan dos MLP y se comparan con repetir últimos 7 días y promedio de 28 días. Se ajusta el preprocesamiento en train, se selecciona por validación temporal y se consulta test al final. Las etiquetas de siete días no cruzan particiones.
`datos/demo/`: simulación funcional del catálogo P001-P030. `datos/uci/`: ventas diarias agregadas de 24 productos de comercio británico. Cada fuente y su evaluación están separadas. `resultados/` contiene manifiestos, métricas, curvas, predicciones y modelos regenerables.

## CSV propio
Formato diario `fecha,codigo,cantidad`, una fila por producto y día. Fechas ISO, cantidades no negativas y calendario completo. Registre en el catálogo cualquier código nuevo. El formulario valida antes de conservar el archivo. Los datos privados y resultados privados no se suben a GitHub.
La simulación no se utiliza como evidencia de desempeño real. Falta la validación con datos y usuarios de una botillería asociada.

## Pruebas
Desde esta carpeta: `../.venv/Scripts/python.exe -m unittest discover -s tests -v` y `../.venv/Scripts/python.exe tests/probar_http.py`.
Los informes y presentaciones previos describen el anteproyecto inicial. El notebook y AVANCE_ACTUAL.md registran el avance posterior.
''')
write('PROYECTO/DATOS.md','''
# Fuentes de ventas y reproducción
## Datos públicos
Online Retail, Daqing Chen (2015), UCI Machine Learning Repository, DOI 10.24432/C5BW33. Fuente: https://archive.ics.uci.edu/dataset/352/online+retail. Licencia CC BY 4.0: https://creativecommons.org/licenses/by/4.0/.
Descarga oficial: https://archive.ics.uci.edu/static/public/352/online%2Bretail.zip. El Excel bruto se guarda en datos/brutos/ y no se versiona. Para reconstruir el agregado: llamar a `proyecto_botilleria.datos_ventas.prepare_uci` con su ruta.
Se conservan ventas UK de cantidad y precio positivos, no canceladas, códigos de producto válidos y fecha informada. Se contabilizan exclusiones y duplicados. No se leen CustomerID ni otros identificadores de clientes. Se excluye la última fecha potencialmente incompleta.
Los 24 productos se eligen por volumen y actividad usando solo el primer 50% del calendario, dentro de train. El agregado diario incluido permite trabajo offline. Completar días sin transacción con cero es una política explícita de ventas registradas: no demuestra demanda cero ni disponibilidad de stock.
## Simulación
`demo_daily(seed=2026)` genera 365 días para 30 productos ficticios, con patrón semanal, tendencia y ruido de conteo. Sirve para integración funcional y no equivale a datos de una empresa.
## CSV del negocio
El importador requiere calendario diario completo y código ya registrado en catálogo. Revisar ceros, devoluciones y periodos de agotamiento antes de importar. Los archivos y modelos privados quedan excluidos del repositorio.
''')
demo=json.loads((ROOT/'PROYECTO/resultados/demo/metricas.json').read_text(encoding='utf-8'))
uci=json.loads((ROOT/'PROYECTO/resultados/uci/metricas.json').read_text(encoding='utf-8'))
rows='\n'.join(f'| {domain} | {r["modelo"]} | {r["mae"]:.2f} | {"Sí" if r["seleccionado"] else "No"} |' for domain,items in [('Simulado',demo),('UCI',uci)] for r in items)
write('PROYECTO/AVANCE_ACTUAL.md','''# Avance del 7 de diciembre de 2026
Se implementaron notebooks E1-E4, kernel .venv con Python 3.14 y un flujo de inventario, importación, regresión temporal y reposición.

| Fuente | Método | MAE test (unidades) | Elegido por validación |
|---|---|---:|---|
'''+rows+'''

El modelo UCI elegido por validación no supera al promedio de 28 días en test. Se conserva ese resultado: no se vuelve a seleccionar usando test ni se afirma superioridad neuronal.
En la demostración se utiliza la referencia elegida por validación. El objetivo logrado es un flujo funcional evaluable; falta validar con una botillería real.

## Semana de cierre
1. Revisar los notebooks y explicar las celdas clave de E1-E4.
2. Ensayar la operación del panel y el significado de las métricas.
3. Revisar ceros, agotamientos y disponibilidad de datos del negocio, cuando existan.
4. Confirmar carrera/sección y las instrucciones finales del profesor.
5. Declarar aportes reales y revisar informes y fuentes antes de entregar.
''')
print('Configuración y documentación actualizadas')
