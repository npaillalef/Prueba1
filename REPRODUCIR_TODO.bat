@echo off
cd /d "%~dp0"
if not exist "PARTE 2\.venv\Scripts\python.exe" (
  echo Abra PARTE 2 y ejecute INSTALAR_WINDOWS.bat primero.
  pause
  exit /b 1
)
"PARTE 2\.venv\Scripts\python.exe" -X utf8 reproducir_todo.py
set "BOTILLERIA_EXIT=%ERRORLEVEL%"
pause
exit /b %BOTILLERIA_EXIT%
