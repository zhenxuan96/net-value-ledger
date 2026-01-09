@echo off
cd /d "%~dp0backend"
start /B venv\Scripts\pythonw.exe main.py
cd ..\frontend
start npm run dev
