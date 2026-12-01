# Arquitectura del proyecto

## Proyecto futuro de botillería

```mermaid
flowchart TD
    A["Registro de compras y ventas"] --> B["Base operativa"]
    B --> C["Existencias y reportes"]
    B --> D["ETL de transacciones"]
    D --> E["Variables con datos anteriores"]
    E --> F["MLP de regresión y referencias"]
    F --> G["Evaluación temporal"]
    G --> H["Estimación de ventas"]
    H --> I["Revisión de reposición"]
    B --> I
```

El inventario inicial está implementado con datos ficticios. La regresión comercial y su validación se proponen como trabajo futuro del anteproyecto. Las cantidades de compra dependerán además de plazo de proveedor, pedidos pendientes y política de cobertura.
