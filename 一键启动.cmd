@echo off
cd /d "%~dp0"
start "净值-后端" cmd /k "cd /d "%~dp0backend" && venv\Scripts\python.exe main.py"
timeout /t 2 >nul
start "净值-前端" cmd /k "cd /d "%~dp0frontend" && npm run dev"
exit
