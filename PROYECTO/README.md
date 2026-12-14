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

## Entrega final revisada
El informe final y su fuente están en [informes/](../informes/), y la presentación PDF/PowerPoint está en [presentaciones/](../presentaciones/) de la raíz. El guion actualizado es [GUION_DEFENSA_FINAL.md](../GUION_DEFENSA_FINAL.md); los documentos del anteproyecto se conservan como antecedentes.
El notebook final incorpora EDA del proyecto y se ejecutó con el kernel `.venv (Python 3.14)`. Desde esta carpeta, `../.venv/Scripts/python.exe verificar_resultados.py` comprueba etiquetas, métricas y modelos persistidos sin reentrenar. El EDA se reproduce con `../.venv/Scripts/python.exe -m proyecto_botilleria.eda`.
La simulación conserva el corte fijo del 7 de diciembre de 2026 para repetir el experimento; sus fechas de pronóstico deben mostrarse explícitamente y no se presentan como ventas actuales de un negocio.
