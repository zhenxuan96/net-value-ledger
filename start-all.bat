@echo off
chcp 65001 >nul

echo ============================================
echo 净值台账系统 v2.0
echo ============================================
echo.
echo 正在启动后端和前端服务...
echo.

REM 启动后端（新窗口）
start "净值台账系统-后端" cmd /k "cd /d "%~dp0backend" && call venv\Scripts\activate.bat && python main.py"

REM 等待后端启动
timeout /t 3 >nul

REM 启动前端（新窗口）
start "净值台账系统-前端" cmd /k "cd /d "%~dp0frontend" && npm run dev"

REM 打开浏览器
timeout /t 3 >nul
start http://localhost:5173

echo.
echo ============================================
echo 系统启动完成！
echo 后端API: http://localhost:8000
echo 前端页面: http://localhost:5173
echo API文档: http://localhost:8000/docs
echo ============================================
echo.
