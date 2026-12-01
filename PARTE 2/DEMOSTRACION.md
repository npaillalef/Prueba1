# Demostración de PARTE 2 al profesor

1. Abre esta carpeta en VS Code. Antes de la presentación instala con `INSTALAR_WINDOWS.bat`.
2. Abre `src/etl.py`: explica que prepara los datos y ajusta la escala solo en entrenamiento.
3. Abre `src/red_desde_cero.py`: muestra `forward`, `gradients` y `step`. Explica qué calcula cada función.
4. Abre `src/experimentos.py`: muestra la comparación con scikit-learn y las tres semillas.
5. Ejecuta en la terminal de esta carpeta:

```powershell
.\.venv\Scripts\python.exe ejecutar.py --require-library
```

6. Muestra `figuras_resultados/curvas_perdida.png` y `resultados/metricas.json`.
7. Abre `src/integracion.py` y luego `reportes/reporte_clasificacion.html`: conecta el código con el reporte.
8. Explica que estas redes clasifican datos de billetes. El pronóstico de ventas de la botillería corresponde a la propuesta de PROYECTO.

Para una demostración completa con pruebas y documentos, usa `REPRODUCIR_TODO.bat` de esta carpeta. Ambos integrantes deben poder explicar el código mostrado y declarar sus aportes reales.
