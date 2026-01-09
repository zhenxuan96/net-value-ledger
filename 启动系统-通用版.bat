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

echo [1/5] 自动检测Python环境...
set "PYTHON_CMD="

REM 依次尝试多个可能的Python路径
for %%P in (
    "%LOCALAPPDATA%\Python\bin\python.exe"
    "%LOCALAPPDATA%\Programs\Python\python.exe"
    "%APPDATA%\Python\Python314\python.exe"
    "%APPDATA%\Python\Python313\python.exe"
    "%APPDATA%\Python\Python312\python.exe"
    "C:\Python314\python.exe"
    "C:\Python313\python.exe"
    "C:\Python312\python.exe"
    python.exe
    python3.exe
) do (
    if exist %%~P (
        set "PYTHON_CMD=%%~P"
        echo [找到] %%~P
        goto :python_found
    )
)

echo [错误] 未找到Python 3.12+
echo 请安装Python 3.12或更高版本
echo 下载地址: https://www.python.org/downloads/
pause
exit /b 1

:python_found
echo Python版本:
"%PYTHON_CMD%" --version
echo.

echo [2/5] 检查后端虚拟环境...
cd backend
if not exist "venv\Scripts\python.exe" (
    echo 创建虚拟环境...
    "%PYTHON_CMD%" -m venv venv
    if errorlevel 1 (
        echo [错误] 虚拟环境创建失败
        pause
        exit /b 1
    )
)

echo 激活虚拟环境...
call venv\Scripts\activate.bat
if errorlevel 1 (
    echo [错误] 虚拟环境激活失败
    pause
    exit /b 1
)

echo 检查依赖...
pip show fastapi >nul 2>&1
if errorlevel 1 (
    echo 安装依赖中...
    pip install -r requirements.txt
    if errorlevel 1 (
        echo [错误] 依赖安装失败
        pause
        exit /b 1
    )
)
cd ..

echo.
echo [3/5] 启动后端服务...
start "净值台账-后端" cmd /k "cd /d "%BASE_DIR%\backend" && call venv\Scripts\activate.bat && echo 后端服务启动中... && python main.py"

REM 等待后端启动
echo 等待后端服务就绪...
ping 127.0.0.1 -n 4 >nul

echo.
echo [4/5] 启动前端服务...
cd frontend
if not exist "node_modules\vite" (
    echo 首次运行，安装前端依赖...
    call npm install
    if errorlevel 1 (
        echo [错误] 前端依赖安装失败
        pause
        exit /b 1
    )
)
start "净值台账-前端" cmd /k "cd /d "%BASE_DIR%\frontend" && echo 前端服务启动中... && npm run dev"
cd ..

ping 127.0.0.1 -n 3 >nul

echo.
echo ========================================
echo   系统启动完成！
echo ========================================
echo.
echo   前端页面: http://localhost:5173
echo   后端API: http://localhost:8001
echo   API文档: http://localhost:8001/docs
echo.
echo   按任意键关闭此窗口（服务将继续运行）
pause >nul
