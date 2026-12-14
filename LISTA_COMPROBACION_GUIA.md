# Lista de Comprobación Completa — Guía Proyecto Final INFB6052

**Integrantes:** Nicolás Paillalef (Código y Análisis) · Matías Márquez (Análisis, Informes, Presentación y Revisión)  
**Repositorio:** https://github.com/npaillalef/Prueba1  
**Entrega:** Martes 15 de diciembre de 2026 (hasta 23:59) a `michael.miranda@utem.cl`  
**Defensa:** Miércoles 16 de diciembre de 2026 (09:00–11:00, máx. 15 min: 7 expo + 3 demo + 5 preguntas)

## Verificación de los 12 Puntos (Sección 8 de la Guía)

| # | Requisito de la Guía | Estado | Evidencia en el Paquete / Repositorio |
|---|---|---|---|
| 1 | Objetivos y cambios respecto del anteproyecto documentados | Completo | `informes/proyecto_final.pdf` (Sección 2, Matriz de Continuidad) |
| 2 | Fuentes autorizadas, datos y licencias identificados | Completo | `LICENSE-DATOS.md` y `informes/proyecto_final.pdf` (Sección 4) |
| 3 | Pipeline ejecutable, arquitectura coherente y salidas verificables | Completo | `PROYECTO/ARQUITECTURA.md`, `PROYECTO/proyecto_botilleria/*.py` |
| 4 | Algoritmo y decisiones matemáticas justificados | Completo | `informes/proyecto_final.pdf` (Sección 3, Cuadro 1), `PARTE 2/src/red_desde_cero.py` |
| 5 | Baseline, protocolo, métricas y resultados reales registrados | Completo | `informes/proyecto_final.pdf` (Secciones 6–7), `PROYECTO/evidencias/` |
| 6 | Pruebas y comandos de reproducción disponibles | Completo | `README.md`, `verificar_entrega_git.py`, `PROYECTO/tests/` |
| 7 | Informe PDF y fuente editable disponibles en GitHub | Completo | `informes/proyecto_final.pdf` (17 págs.) + `informes/fuente_editable/proyecto_final.tex` |
| 8 | Presentación PDF y fuente editable disponibles en GitHub | Completo | `presentaciones/proyecto_final.pdf` + `presentaciones/fuente_editable/proyecto_final.pptx` (+ versión interactiva HTML) |
| 9 | README, dependencias, versión entregada y permisos comprobados | Completo | `README.md`, `requirements.txt`, `verificar_entrega_git.py` |
| 10 | Aportes individuales y asistencia de IA declarados | Declarados; confirmar que reflejan el trabajo real de ambos | `equipo.json`, `README.md`, `informes/proyecto_final.pdf` (Sección 9) |
| 11 | Demostración preparada y evidencias sin secretos ni datos restringidos | Completo | `GUION_DEFENSA_FINAL.md` (Parte 2), `presentaciones/guion_exposicion_matias_nicolas.docx` |
| 12 | Integrantes preparados para defender dentro de los 15 minutos | Pendiente de ensayo y confirmación humana | `GUION_DEFENSA_FINAL.md` + `presentaciones/guion_exposicion_matias_nicolas.docx` |

## Pasos Finales en tu Computador antes de Enviar el Correo

1. Descomprimir este paquete en la raíz de tu repositorio local `Prueba1` (reemplazando los archivos actualizados).
2. Activar `.venv` y ejecutar la verificación:
   ```powershell
   .\.venv\Scripts\python.exe verificar_entrega_git.py
   Push-Location PROYECTO
   ..\.venv\Scripts\python.exe -m unittest discover -s tests -v
   ..\.venv\Scripts\python.exe tests/probar_http.py
   Pop-Location
   ```
3. Subir a GitHub y copiar el hash del commit:
   ```powershell
   git add README.md LICENSE-DATOS.md LISTA_COMPROBACION_GUIA.md GUION_DEFENSA_FINAL.md equipo.json verificar_entrega_git.py PROYECTO/ARQUITECTURA.md informes/ presentaciones/
   git commit -m "Entrega proyecto final INFB6052: informe, presentacion, guion y trazabilidad"
   git push origin main
   git rev-parse --short HEAD
   ```
4. Enviar correo a `michael.miranda@utem.cl` con los enlaces directos en GitHub al repositorio, `informes/proyecto_final.pdf`, `presentaciones/proyecto_final.pdf` y el commit final.

La revisión automática acredita archivos y ejecuciones, no la preparación individual ni el envío del correo. Usar el guion Markdown actualizado y la etiqueta indicada en VERSION_ENTREGA.txt.
