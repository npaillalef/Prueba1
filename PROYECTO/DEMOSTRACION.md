# Demostración del avance del PROYECTO

1. Explica: “Nuestro proyecto es una propuesta para gestionar una futura botillería. Tenemos un prototipo inicial y el plan para incorporar una red neuronal después”.
2. Abre `proyecto_botilleria/app.py` en VS Code.
3. Busca `initialize`: crea las tablas y el catálogo ficticio. Busca `movement`: valida la operación y actualiza las existencias.
4. Ejecuta `INICIAR_BOTILLERIA.bat` y abre http://127.0.0.1:8765.
5. Elige un producto y anota sus existencias. Registra una compra de 5 unidades; deben aumentar en 5. Registra una venta de 2; deben disminuir en 2.
6. Intenta vender más unidades de las disponibles: debe rechazarlo y conservar las existencias.
7. Descarga el inventario CSV. Cierra la aplicación con Ctrl+C y vuelve a abrirla: los movimientos deben conservarse.
8. Cierra diciendo: “Este avance registra los datos necesarios. La preparación de ventas y la red predictiva de siete días son etapas futuras”.

Las pruebas de `tests/test_inventario.py` comprueban las reglas con una base temporal. La demostración no acredita resultados comerciales ni una red de ventas ya entrenada.
