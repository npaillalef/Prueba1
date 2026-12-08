@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo Ejecute primero INSTALAR_JUPYTER.bat.
  exit /b 1
)
".venv\Scripts\python.exe" -X utf8 reproducir_todo.py %*
exit /b %ERRORLEVEL%
