# Procedencia y condiciones de los datos

## Banknote Authentication

Autor: Volker Lohweg. Año de referencia UCI: 2012. DOI: https://doi.org/10.24432/C55P57.

Ficha oficial: https://archive.ics.uci.edu/dataset/267/banknote+authentication

Contenido textual: https://archive.ics.uci.edu/ml/machine-learning-databases/00267/data_banknote_authentication.txt

Licencia indicada por UCI: Creative Commons Attribution 4.0 International, https://creativecommons.org/licenses/by/4.0/.

Se atribuye la fuente. La copia local se materializó desde el contenido textual oficial y normalizó saltos de línea. No se alteraron deliberadamente valores ni se eliminaron filas. Las tablas procesadas agregan IDs, separan particiones y estandarizan características usando entrenamiento. Los duplicados se mantienen agrupados. Los detalles y el hash están en `resultados/calidad.json`.

Las características derivan de imágenes mediante wavelets. Las unidades y la semántica específica de 0/1 no están verificadas en la ficha consultada y no se inventan. No se incluyen las imágenes originales.

## Online Retail como fuente prevista

Chen, D. (2015). Online Retail. DOI: https://doi.org/10.24432/C5BW33. Ficha: https://archive.ics.uci.edu/dataset/352/online+retail. UCI indica CC BY 4.0.

Sus datos no se descargaron ni se incluyeron en esta entrega. Se propone estudiarlos en una etapa futura del anteproyecto. Son de un comercio británico de regalos y no de una botillería chilena. Se deberán revisar las cancelaciones, devoluciones, ausentes y condiciones del archivo al obtenerlo.

## Catálogo de demostración

Los 30 nombres de productos, precios y existencias iniciales de `proyecto_botilleria/app.py` son ficticios y sirven para pruebas funcionales. No representan una empresa ni observaciones comerciales reales. No son evidencia de la precisión de una red de ventas.
