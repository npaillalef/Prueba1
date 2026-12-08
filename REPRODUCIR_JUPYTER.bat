@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo Instale primero con INSTALAR_JUPYTER.bat.
  exit /b 1
)
".venv\Scripts\python.exe" -X utf8 ejecutar_notebooks.py
exit /b %ERRORLEVEL%
