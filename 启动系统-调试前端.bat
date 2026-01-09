@echo off
chcp 65001 >nul
title 净值台账系统前端调试

echo.
echo ========================================
echo   前端启动调试
echo ========================================
echo.

cd /d "%~dp0"
set "BASE_DIR=%CD%"

echo [当前目录] %BASE_DIR%
echo.

echo [步骤1] 检查前端目录...
cd frontend
if errorlevel 1 (
    echo [错误] 无法进入frontend目录
    pause
    exit /b 1
)
echo 当前目录: %CD%
echo.

echo [步骤2] 检查package.json...
if exist "package.json" (
    echo [OK] package.json存在
) else (
    echo [错误] package.json不存在
    pause
    exit /b 1
)
echo.

echo [步骤3] 检查node_modules...
if exist "node_modules" (
    echo [OK] node_modules存在
) else (
    echo [错误] node_modules不存在，需要运行npm install
    pause
    exit /b 1
)
echo.

echo [步骤4] 检查vite...
if exist "node_modules\vite" (
    echo [OK] vite存在
) else (
    echo [错误] vite不存在
    pause
    exit /b 1
)
echo.

echo [步骤5] 检查npm命令...
where npm
if errorlevel 1 (
    echo [错误] npm不在PATH中
    pause
    exit /b 1
)
echo.

echo [步骤6] 测试npm run dev命令...
echo 正在启动前端，按Ctrl+C停止...
echo.
npm run dev
pause
