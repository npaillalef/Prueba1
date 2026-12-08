@echo off
cd /d "%~dp0"
if not exist "..\.venv\Scripts\python.exe" (
  echo Ejecute INSTALAR_JUPYTER.bat desde la carpeta raiz.
  exit /b 1
)
"..\.venv\Scripts\python.exe" -X utf8 -m proyecto_botilleria.app %*
exit /b %ERRORLEVEL%
