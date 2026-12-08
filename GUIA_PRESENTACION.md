# Ensayo de la presentación final

## Abrir y preparar
Abra 00_COMENZAR.ipynb en VS Code. Kernel: .venv (Python 3.14), ubicado en la raíz. Las celdas de configuración y la implementación larga de E1 se dejan plegadas para una lectura cómoda; pueden expandirse al explicar el código. Antes del ensayo use Restart Kernel / Run All o REPRODUCIR_JUPYTER.bat.

## Recorrido sugerido: 12-15 minutos
1. **Contexto (1 min):** ejercicios de clasificación y proyecto de ventas son tareas diferentes.
2. **E2 (2 min):** fuente, tres particiones, duplicados y escalado solo en entrenamiento. Muestre gráficos y una comprobación de integridad.
3. **E1 (3 min):** ecuaciones, gradientes, XOR y curvas. Abra forward, gradients y step cuando le pidan el código.
4. **E3 (2 min):** tres semillas, mismo test y métricas. Explique por qué una semilla igual no produce pesos idénticos entre implementaciones.
5. **E4 (1 min):** muestre que la repetición no duplica filas y que una nota modificada actualiza el reporte.
6. **Proyecto (4 min):** compra +5, venta -2, historial, pronóstico y sugerencia de reposición. Muestre una tabla de test y explique qué modelo eligió validación.
7. **Cierre (1 min):** flujo implementado, resultado observado y validación real pendiente.

## Resultados del proyecto que deben reconocer
La simulación sirve para demostrar integración, no ventas de un negocio. UCI contiene comercio británico; el experimento se mantiene separado del catálogo y los precios CLP.
La red entrenada no supera al promedio de 28 días en el test UCI actual. Su selección se hizo previamente con validación. Se conserva el resultado y no se cambia la configuración después de mirar test para aparentar una mejora.
En la simulación, el método seleccionado es el promedio de 28 días. Una referencia sencilla puede ser una decisión técnica adecuada.

## Preguntas para ambos
- ¿Por qué el escalador se ajusta solo con train?
- ¿Qué deriva la retropropagación y cómo comprobaron las derivadas?
- ¿Qué diferencia pérdida BCE de accuracy?
- ¿Qué garantiza la idempotencia en E4?
- ¿Dónde empiezan y terminan las etiquetas de siete días?
- ¿Por qué faltas de registro, agotamientos y ventas cero deben distinguirse?
- ¿Por qué el test no se reutiliza para elegir el modelo?
- ¿Qué supuestos necesita la sugerencia de reposición?

Declaren los aportes reales y la asistencia de IA. Ambos deben comprender las cinco áreas; el reparto de exposición no reemplaza la revisión conjunta.
