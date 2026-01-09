@echo off
cd /d "%~dp0"
start "Backend" /d "%~dp0backend" venv\Scripts\python.exe main.py
start "Frontend" /d "%~dp0frontend" npm run dev
