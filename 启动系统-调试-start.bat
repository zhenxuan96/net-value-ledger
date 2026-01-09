@echo off
chcp 65001 >nul
title 测试start命令

cd /d "%~dp0"
set "BASE_DIR=%CD%"

echo ========================================
echo   测试start命令
echo ========================================
echo.

echo [BASE_DIR] %BASE_DIR%
echo.

echo [测试1] 启动后端窗口...
echo 命令: start "净值台账-后端" cmd /k "cd /d "%BASE_DIR%\backend" && call venv\Scripts\activate.bat && python main.py"
echo.
start "净值台账-后端" cmd /k "cd /d "%BASE_DIR%\backend" && call venv\Scripts\activate.bat && python main.py"

if errorlevel 1 (
    echo [错误] start命令失败，errorlevel=%errorlevel%
    pause
    exit /b 1
) else (
    echo [OK] start命令成功
)
echo.

echo 等待2秒...
timeout /t 2 >nul
echo.

echo [测试2] 启动前端窗口...
echo 命令: start "净值台账-前端" cmd /k "cd /d "%BASE_DIR%\frontend" && npm run dev"
echo.
start "净值台账-前端" cmd /k "cd /d "%BASE_DIR%\frontend" && npm run dev"

if errorlevel 1 (
    echo [错误] start命令失败，errorlevel=%errorlevel%
) else (
    echo [OK] start命令成功
)
echo.

echo ========================================
echo   测试完成！
echo   应该已打开两个新窗口
echo ========================================
echo.
pause
