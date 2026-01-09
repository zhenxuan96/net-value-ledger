@echo off
chcp 65001 >nul
echo ============================================
echo 净值台账系统 - 配置防火墙规则
echo ============================================
echo.

echo 正在添加防火墙入站规则...
echo.

REM 添加前端端口规则 (5173)
netsh advfirewall firewall add rule name="净值台账-前端" dir=in action=allow protocol=TCP localport=5173 >nul 2>&1
if errorlevel 1 (
    echo [信息] 前端端口规则已存在或创建失败
) else (
    echo [成功] 前端端口 (5173) 已允许
)

REM 添加后端端口规则 (8001)
netsh advfirewall firewall add rule name="净值台账-后端" dir=in action=allow protocol=TCP localport=8001 >nul 2>&1
if errorlevel 1 (
    echo [信息] 后端端口规则已存在或创建失败
) else (
    echo [成功] 后端端口 (8001) 已允许
)

echo.
echo ============================================
echo 防火墙规则配置完成！
echo ============================================
echo.
echo 其他人现在可以访问：
echo http://192.168.155.102:5173
echo ============================================
echo.
pause
