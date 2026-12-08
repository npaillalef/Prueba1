@echo off
cd /d "%~dp0"
py -3.14 instalar.py
exit /b %ERRORLEVEL%
