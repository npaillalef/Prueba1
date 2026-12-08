# Avance del 7 de diciembre de 2026
Se implementaron notebooks E1-E4, kernel .venv con Python 3.14 y un flujo de inventario, importación, regresión temporal y reposición.

| Fuente | Método | MAE test (unidades) | Elegido por validación |
|---|---|---:|---|
| Simulado | Ultimos 7 dias | 7.38 | No |
| Simulado | Promedio 28 dias | 5.99 | Sí |
| Simulado | MLP (32, 16) | 7.96 | No |
| UCI | Ultimos 7 dias | 338.49 | No |
| UCI | Promedio 28 dias | 292.01 | No |
| UCI | MLP (32, 16) | 321.53 | Sí |

El modelo UCI elegido por validación no supera al promedio de 28 días en test. Se conserva ese resultado: no se vuelve a seleccionar usando test ni se afirma superioridad neuronal.
En la demostración se utiliza la referencia elegida por validación. El objetivo logrado es un flujo funcional evaluable; falta validar con una botillería real.

## Semana de cierre
1. Revisar los notebooks y explicar las celdas clave de E1-E4.
2. Ensayar la operación del panel y el significado de las métricas.
3. Revisar ceros, agotamientos y disponibilidad de datos del negocio, cuando existan.
4. Confirmar carrera/sección y las instrucciones finales del profesor.
5. Declarar aportes reales y revisar informes y fuentes antes de entregar.
