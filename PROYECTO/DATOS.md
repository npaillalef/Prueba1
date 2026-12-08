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
