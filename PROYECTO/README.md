# PROYECTO: anteproyecto de botillería

**Esta parte es una propuesta con un avance inicial, no un sistema terminado.** Partimos sin una botillería asociada ni registros propios.

## Qué debes presentar

- [Anteproyecto en PDF](informes/Anteproyecto_botilleria_red_neuronal.pdf): problema, objetivos, fuentes, diseño de la red, evaluación futura y planificación.
- [Presentación editable](presentaciones/Presentacion_anteproyecto_botilleria.pptx) y [PDF](presentaciones/Presentacion_anteproyecto_botilleria.pdf).
- [Guion](presentaciones/fuentes/Guion_anteproyecto.md) y [demostración del código](DEMOSTRACION.md).

## Avance ya preparado

En `proyecto_botilleria/app.py` hay un prototipo que muestra 30 productos y precios ficticios, registra compras recibidas y ventas, actualiza existencias y exporta CSV. Es una base para desarrollar el proyecto después.

### Para abrirlo en Windows

1. Ejecuta **INICIAR_BOTILLERIA.bat**.
2. Abre **http://127.0.0.1:8765**.
3. Registra una compra y una venta ficticias. Detén la aplicación con Ctrl+C en su terminal.

El botón usa el entorno de PARTE 2 si está instalado; en caso contrario intenta usar Python 3.14 del equipo. La aplicación utiliza solo Python estándar y SQLite, sin bibliotecas externas. También puedes ejecutarla desde una terminal abierta en esta carpeta:

```powershell
py -3.14 -m proyecto_botilleria.app
```

Si el puerto está ocupado, agrega `--port 8766` y abre la URL con ese puerto. Los movimientos se conservan en `datos/botilleria/demo.sqlite`, que se crea al iniciar y se excluye de GitHub. Las pruebas usan bases temporales y no modifican esa base.

## Qué se hará más adelante

Se propone una red neuronal de regresión para estimar unidades vendidas durante los próximos siete días. Faltan la recopilación y preparación de ventas, el entrenamiento, la comparación contra una referencia sencilla y la evaluación temporal. El beneficio comercial requiere después datos y usuarios de un negocio real.

Las redes que clasifican billetes en **PARTE 2** son los ejercicios académicos. No se presentan como el predictor de ventas de esta propuesta.

## Código y pruebas

- `proyecto_botilleria/app.py`: catálogo, base de datos, movimientos y aplicación local.
- `tests/test_inventario.py`: comprueba compras, ventas y rechazo de cantidades inválidas.
- `tests/probar_http.py`: prueba la aplicación real en localhost con una base temporal.
- `build/documentos.py` y `build/presentaciones.py`: regeneran solo los documentos de PROYECTO.
- `ARQUITECTURA.md`: diseño futuro.

El botón **COMPROBAR_PROTOTIPO.bat** ejecuta las pruebas de inventario. Desde la terminal también puedes usar `py -3.14 -m unittest discover -s tests -v`. La prueba HTTP adicional se ejecuta con `py -3.14 tests/probar_http.py`.

Para regenerar sus PDF y PPTX, usa **REPRODUCIR_TODO.bat de la raíz** después de instalar las dependencias de PARTE 2. Los generadores de esta carpeta tienen fuentes propias; no requieren los resultados de los clasificadores de los ejercicios. Los nombres y la sección se leen de **../equipo.json**.

## Informe escrito en LaTeX

El informe tiene fuentes editables en **informes/latex/main.tex**. Abre esa carpeta en el editor LaTeX de Codex o usa Overleaf. También puedes compilar localmente con Tectonic o MiKTeX/TeX Live. La aplicación y los ejercicios no requieren LaTeX para ejecutarse; se necesita para regenerar sus informes PDF.

El comando build/documentos.py genera los .tex y compila el PDF. Agrega --solo-fuentes para generar solo las fuentes sin un compilador instalado. Las presentaciones siguen siendo PPTX editables.


**Informe LaTeX compilado y verificado:** Anteproyecto_botilleria_red_neuronal.pdf. Las fuentes completas están en informes/latex/.
