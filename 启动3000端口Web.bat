@echo off
chcp 65001 > nul
echo.
echo ========================================
echo   启动3000端口Web界面
echo ========================================
echo.
echo [INFO] 正在启动Web服务器...
echo.

REM 使用Python的HTTP服务器
cd /d "%~dp0"
python -m http.server 3000

pause
