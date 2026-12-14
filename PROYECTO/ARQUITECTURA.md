# Arquitectura Real del Proyecto de Botillería

El sistema está completamente implementado en `PROYECTO/proyecto_botilleria/` y persiste sus artefactos de forma reproducible y trazable.

```mermaid
flowchart TD
    A["Fuentes: UCI Excel/CSV, demo_daily(), CSV negocio"] --> B["datos_ventas.py: ETL, limpieza y SHA-256"]
    B --> C["pronostico.py: validate_daily() y make_features()"]
    C --> D["split_temporal(): corte 60/20/20 con brecha 7d"]
    D --> E["train_forecast(): MLPRegressor (log1p) vs. Baselines"]
    E --> F["Artefactos: modelo.joblib, metricas.json, pronostico.csv"]
    G["app.py: SQLite (productos, movimientos) con CHECK y atomicidad"] --> H["panel.py: Web local 127.0.0.1:8765 con CSRF"]
    F --> H
    H -->|"Compras, ventas e importación CSV"| G
```

## Responsabilidades implementadas
1. **`datos_ventas.py`:** prepara el agregado diario de UCI Online Retail (24 productos seleccionados solo en el primer 50% del calendario, sin `CustomerID`) y genera el conjunto simulado (`demo_daily`, 30 productos, 365 días) con registro de calidad en `fuente.json`.
2. **`pronostico.py`:** construye variables estrictamente causales (`suma7`, `media28`, `std28`, `semana_anterior`, codificación cíclica y one-hot), aplica `split_temporal()` con aserciones de no solapamiento, entrena `MLPRegressor` `(16,)` y `(32, 16)` sobre `log1p(y)`, selecciona por MAE de validación, evalúa una sola vez en test diario y semanal, y calcula sugerencias con `replenishment()`.
3. **`app.py`:** gestiona la base SQLite con `PRAGMA foreign_keys=ON`, restricciones de integridad y transacciones `BEGIN IMMEDIATE`, exponiendo un servidor HTTP solo en `127.0.0.1` con token CSRF de 32 bytes.
4. **`panel.py`:** renderiza el panel operativo local en HTML/SVG (escapado con `html.escape`) para administrar inventario, registrar ventas/compras, exportar/importar CSV y consultar pronósticos y sugerencias de reposición.
