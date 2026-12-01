# Entrega INFB6052: dos partes

## Elige la carpeta que necesitas

| Carpeta principal | Qué contiene | Por dónde empezar |
| --- | --- | --- |
| **[PARTE 2](PARTE%202/README.md)** | Ejercicios E1, E2, E3 y E4: código, datos, resultados, informe y presentación. | Abrir su README y el informe de ejercicios. |
| **[PROYECTO](PROYECTO/README.md)** | Anteproyecto de botillería y un prototipo inicial de compras, ventas e inventario. | Abrir su README y el PDF del anteproyecto. |

**El proyecto es una propuesta con un avance inicial.** La red para pronosticar ventas se desarrollará después. Las redes ya entrenadas sobre datos de billetes pertenecen a los ejercicios de PARTE 2.

## Para mostrarlo al profesor

1. Abre esta carpeta completa en VS Code.
2. Para los ejercicios, entra en **PARTE 2**. Instala una vez con `INSTALAR_WINDOWS.bat` y luego usa `REPRODUCIR_TODO.bat`.
3. Para el avance de la botillería, entra en **PROYECTO** y usa `INICIAR_BOTILLERIA.bat`. Abre http://127.0.0.1:8765 y registra una compra y una venta ficticias.
4. Cada carpeta incluye **DEMOSTRACION.md** con pasos para explicar el código.

Python admitido para los ejercicios: 3.12 o 3.14 de 64 bits. La instalación de sus dependencias requiere Internet; los datos abiertos ya están incluidos.

## Nombres y GitHub

Completa **equipo.json**, aquí en la raíz: nombres de ambos integrantes, carrera/sección y URL del repositorio. Es la configuración común de las dos partes. Al regenerar los documentos se actualizan las portadas y los guiones.

Sube a GitHub el contenido completo de esta carpeta, conservando **PARTE 2**, **PROYECTO** y este README. Las carpetas que comienzan con punto contienen ajustes de GitHub y VS Code. Los entornos virtuales y la base personal de la demostración se excluyen con `.gitignore`.

Con un repositorio remoto vacío, desde una terminal en esta carpeta:

```powershell
git init
git branch -M main
git add .
git status
git commit -m "Entrega inicial organizada en PARTE 2 y PROYECTO"
git remote add origin https://github.com/npaillalef/Prueba1.git
git push -u origin main
```

Si el repositorio es privado, concede acceso al profesor según las indicaciones del curso. El workflow de GitHub está preparado para ambas carpetas; no se ha ejecutado remotamente.

## Regenerar todo, opcional

Tras instalar las dependencias en PARTE 2, el botón **REPRODUCIR_TODO.bat de la raíz** ejecuta los ejercicios, las pruebas del prototipo y los generadores de los dos informes y las dos presentaciones. Los informes se generan desde fuentes LaTeX; las presentaciones PDF mantienen su generador Python. Para compilar los informes localmente se necesita Tectonic o una distribución LaTeX. No hace falta Office.

En Linux/macOS, con Python 3.12 o 3.14:

```bash
python3 "PARTE 2/instalar.py"
"PARTE 2/.venv/bin/python" reproducir_todo.py
```

Para crear otro ZIP después de sus cambios:

```powershell
& ".\PARTE 2\.venv\Scripts\python.exe" ".\PARTE 2\build\empaquetar.py"
```

El ZIP se guarda al lado de esta carpeta y conserva las dos partes. La asistencia de ChatGPT está declarada en los informes; ambos integrantes deben revisar y comprender lo que presentan.

## Informes en LaTeX

Cada parte tiene su propio proyecto en informes/latex/. Abre main.tex para editar y compilar; portada.tex, contenido.tex y referencias.tex son sus archivos de apoyo. Las imágenes se incluyen dentro de la carpeta, para poder subir el proyecto a Overleaf. Los dos informes PDF se compilaron desde sus fuentes LaTeX y se verificaron. Están en informes/ de cada parte.

Las portadas incluyen Nicolas Paillalef y Matias Marquez, la asignatura Herramientas de Ciencias de Datos 491 y https://github.com/npaillalef/Prueba1.


**Estado actual:** informes LaTeX compilados y verificados con los nombres, asignatura y URL del repositorio. La validación del PDF está en evidencias/latex_verificacion_pdf.json de cada parte.
