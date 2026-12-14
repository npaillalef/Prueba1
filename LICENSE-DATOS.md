# Licencias y Condiciones de Uso de Datos (Sección 4.3)

## 1. UCI Banknote Authentication (PARTE 2)
- **Autoría / Fuente:** Volker Lohweg (2012), University of Applied Sciences Ostwestfalen-Lippe, alojado en UCI Machine Learning Repository (ID 267).
- **DOI:** `10.24432/C55P57`
- **URL:** https://archive.ics.uci.edu/dataset/267/banknote+authentication
- **Licencia:** Creative Commons Attribution 4.0 International (CC BY 4.0).
- **Privacidad:** No contiene datos personales ni identificadores de individuos.

## 2. UCI Online Retail (PROYECTO - Dominio Real)
- **Autoría / Fuente:** Daqing Chen (2015), School of Engineering, London South Bank University, alojado en UCI Machine Learning Repository (ID 352).
- **DOI:** `10.24432/C5BW33`
- **URL:** https://archive.ics.uci.edu/dataset/352/online+retail
- **Licencia:** Creative Commons Attribution 4.0 International (CC BY 4.0).
- **Tratamiento de privacidad:** La columna `CustomerID` no se lee ni se conserva: el pipeline ETL (`datos_ventas.py`) selecciona únicamente las columnas necesarias para el agregado diario.

## 3. Datos Simulados de Botillería (PROYECTO - Dominio Funcional `demo_daily`)
- **Origen:** Generados sintéticamente de forma reproducible (`seed=2026`) por `PROYECTO/proyecto_botilleria/datos_ventas.py` para probar el flujo operativo de inventario, panel web y reposición sin exponer boletas reales de terceros.
- **Restricción:** Se documentan explícitamente como simulación funcional y no como ventas reales de una botillería chilena.
