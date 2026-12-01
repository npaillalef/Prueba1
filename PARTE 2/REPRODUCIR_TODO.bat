@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo Ejecute primero INSTALAR_WINDOWS.bat.
  pause
  exit /b 1
)
".venv\Scripts\python.exe" reproducir.py --todo
if errorlevel 1 echo La reproduccion se detuvo. Revise evidencias y el mensaje anterior.
pause
