@echo off
chcp 65001 >nul
cd /d "%~dp0frontend"

echo ============================================
echo 净值台账系统 v2.0 - 前端服务
echo ============================================
echo.

REM 检查Node.js是否安装
node --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未找到Node.js，请先安装Node.js
    pause
    exit /b 1
)

REM 检查依赖
if not exist "node_modules" (
    echo [信息] 安装前端依赖...
    call npm install
)

REM 启动开发服务器
echo [信息] 启动前端服务...
echo.
npm run dev

pause
