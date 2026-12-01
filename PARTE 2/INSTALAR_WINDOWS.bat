@echo off
cd /d "%~dp0"
py instalar.py
if errorlevel 1 echo No se completo la instalacion. Revise el mensaje anterior.
pause
