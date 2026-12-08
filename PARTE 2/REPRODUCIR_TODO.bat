@echo off
cd /d "%~dp0.."
".venv\Scripts\python.exe" -X utf8 ejecutar_notebooks.py --solo "PARTE 2"
exit /b %ERRORLEVEL%
