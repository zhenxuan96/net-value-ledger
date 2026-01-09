@echo off
chcp 65001 >nul
title 净值台账系统启动器

echo.
echo ========================================
echo   净值台账系统 v2.0
echo   正在启动服务...
echo ========================================
echo.

REM 切换到脚本所在目录并保存路径
cd /d "%~dp0"
set "BASE_DIR=%CD%"

echo [1/4] 检查Python环境...
if not exist "C:\Users\Lenovo\AppData\Local\Python\bin\python.exe" (
    echo [错误] 未找到Python 3.14
    pause
    exit /b 1
)
echo Python环境: OK
echo.

echo [2/4] 检查后端虚拟环境...
cd backend
if not exist "venv\Scripts\python.exe" (
    echo 创建虚拟环境...
    "C:\Users\Lenovo\AppData\Local\Python\bin\python.exe" -m venv venv
)

echo 激活虚拟环境...
call venv\Scripts\activate.bat

echo 检查依赖...
pip show fastapi >nul 2>&1
if errorlevel 1 (
    echo 安装依赖中...
    pip install -q -r requirements.txt
)
cd ..

echo.
echo [3/4] 启动后端服务...
start "净值台账-后端" cmd /k "cd /d "%BASE_DIR%\backend" && call venv\Scripts\activate.bat && python main.py"

timeout /t 2 >nul

echo.
echo [4/4] 启动前端服务...
cd frontend
if not exist "node_modules\vite" (
    echo 安装前端依赖...
    call npm install
)
start "净值台账-前端" cmd /k "cd /d "%BASE_DIR%\frontend" && npm run dev"
cd ..

timeout /t 2 >nul

echo.
echo ========================================
echo   系统启动完成！
echo ========================================
echo.
echo   前端页面: http://localhost:5173
echo   后端API: http://localhost:8001
echo   API文档: http://localhost:8001/docs
echo.
pause
