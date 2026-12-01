@echo off
cd /d "%~dp0"
if exist "..\PARTE 2\.venv\Scripts\python.exe" (
  "..\PARTE 2\.venv\Scripts\python.exe" -X utf8 -m proyecto_botilleria.app
) else (
  py -3.14 -X utf8 -m proyecto_botilleria.app
)
set "BOTILLERIA_EXIT=%ERRORLEVEL%"
pause
exit /b %BOTILLERIA_EXIT%
