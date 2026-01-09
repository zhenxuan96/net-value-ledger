@echo off
chcp 65001 >nul
title 净值台账系统启动器(调试版)

echo.
echo ========================================
echo   净值台账系统 - 调试模式
echo ========================================
echo.

echo [步骤0] 切换到脚本目录...
cd /d "%~dp0"
set "BASE_DIR=%CD%"
echo 当前目录: %BASE_DIR%
echo.
pause

echo [步骤1] 检查Python环境...
if exist "C:\Users\Lenovo\AppData\Local\Python\bin\python.exe" (
    echo [OK] Python存在
) else (
    echo [错误] Python不存在
)
echo.
pause

echo [步骤2] 进入后端目录...
cd backend
echo 当前目录: %CD%
echo.
pause

echo [步骤3] 检查虚拟环境...
if exist "venv\Scripts\python.exe" (
    echo [OK] 虚拟环境存在
) else (
    echo [错误] 虚拟环境不存在
)
echo.
pause

echo [步骤4] 激活虚拟环境...
call venv\Scripts\activate.bat
echo 虚拟环境已激活
echo.
pause

echo [步骤5] 测试后端启动...
python main.py
pause
