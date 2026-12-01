# Arquitecturas del flujo

## Prototipo libre de los ejercicios

```mermaid
flowchart TD
    A["Contenido UCI preservado"] --> B["ETL y calidad"]
    B --> C["Particiones y escala de train"]
    C --> D["MLP propia"]
    C --> E["MLP scikit learn"]
    D --> F["Predicciones y métricas"]
    E --> F
    F --> G["Validación y SQLite"]
    F --> H["Gráficos y comparación"]
    G --> I["Reporte HTML"]
```

Los scripts ejecutan las etapas. E3 incluye las tres inicializaciones de scikit-learn. E4 integra la línea base y las tres inicializaciones de cada red: 1.925 predicciones y siete grupos. El manifiesto determina IDs y transformaciones compartidos.

## Diseño comercial equivalente

```mermaid
flowchart TD
    A["Archivos de entrada"] --> B["Almacenamiento de objetos"]
    B --> C["Proceso Python del modelo"]
    C --> D["Predicciones versionadas"]
    B --> E["Data Factory"]
    D --> E
    E --> F["Azure SQL"]
    F --> G["Power BI"]
    H["Permisos y monitoreo"] -.-> B
    H -.-> E
    H -.-> F
    H -.-> G
```

Es un diseño documental por responsabilidades. El proceso Python requiere un entorno de ejecución elegido y configurado; no se afirma que Data Factory entrene por sí solo la red. No se ejecutaron ni contrataron servicios comerciales. Fuentes oficiales en los informes.

