@echo off
chcp 65001 >nul
title 净值台账系统启动器-调试模式

echo.
echo ========================================
echo   净值台账系统 v2.0 - 调试模式
echo ========================================
echo.

REM 切换到脚本所在目录并保存路径
cd /d "%~dp0"
set "BASE_DIR=%CD%"
echo 当前工作目录: %BASE_DIR%
echo.

echo [步骤 1/5] 检查Python环境...
echo.

REM 依次尝试多个可能的Python路径
set "PYTHON_CMD="

echo 检查路径1: %%LOCALAPPDATA%%\Python\bin\python.exe
if exist "%LOCALAPPDATA%\Python\bin\python.exe" (
    set "PYTHON_CMD=%LOCALAPPDATA%\Python\bin\python.exe"
    echo [FOUND] %PYTHON_CMD%
    goto :python_found
)

echo 检查路径2: %%LOCALAPPDATA%%\Programs\Python\python.exe
if exist "%LOCALAPPDATA%\Programs\Python\python.exe" (
    set "PYTHON_CMD=%LOCALAPPDATA%\Programs\Python\python.exe"
    echo [FOUND] %PYTHON_CMD%
    goto :python_found
)

echo 检查路径3: C:\Python314\python.exe
if exist "C:\Python314\python.exe" (
    set "PYTHON_CMD=C:\Python314\python.exe"
    echo [FOUND] %PYTHON_CMD%
    goto :python_found
)

echo 检查路径4: python.exe (PATH环境变量)
where python.exe >nul 2>&1
if not errorlevel 1 (
    set "PYTHON_CMD=python.exe"
    echo [FOUND] python.exe from PATH
    goto :python_found
)

echo [ERROR] 未找到Python!
echo 请安装Python 3.12或更高版本
echo.
pause
exit /b 1

:python_found
echo.
echo 测试Python可执行性...
"%PYTHON_CMD%" --version
if errorlevel 1 (
    echo [ERROR] Python无法执行
    pause
    exit /b 1
)
echo [OK] Python可执行
echo.
pause

echo [步骤 2/5] 进入后端目录...
cd backend
echo 当前目录: %CD%
echo.

echo [步骤 3/5] 检查虚拟环境...
if exist "venv\Scripts\python.exe" (
    echo [OK] 虚拟环境已存在
) else (
    echo [INFO] 虚拟环境不存在，正在创建...
    "%PYTHON_CMD%" -m venv venv
    if errorlevel 1 (
        echo [ERROR] 虚拟环境创建失败
        pause
        exit /b 1
    )
    echo [OK] 虚拟环境创建成功
)
echo.
pause

echo [步骤 4/5] 激活虚拟环境...
call venv\Scripts\activate.bat
if errorlevel 1 (
    echo [ERROR] 虚拟环境激活失败
    pause
    exit /b 1
)
echo [OK] 虚拟环境已激活
echo.

echo 检查FastAPI安装...
pip show fastapi >nul 2>&1
if errorlevel 1 (
    echo [INFO] FastAPI未安装，正在安装依赖...
    pip install -r requirements.txt
    if errorlevel 1 (
        echo [ERROR] 依赖安装失败
        pause
        exit /b 1
    )
) else (
    echo [OK] FastAPI已安装
)
echo.
cd ..
pause

echo [步骤 5/5] 测试后端启动...
cd backend
echo 执行: python main.py
echo.
echo ================================================
echo 如果后端成功启动，你将看到服务运行信息
echo 按 Ctrl+C 可停止服务
echo ================================================
echo.

call venv\Scripts\activate.bat
python main.py

echo.
echo ================================================
echo 后端服务已停止
echo ================================================
pause
