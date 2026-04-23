@echo off
chcp 65001 > nul
echo.
echo ========================================
echo   启动3000端口Web服务
echo ========================================
echo.
echo [INFO] 正在启动Web服务器...
echo.

cd /d "%~dp0"
python web_server_3000.py

pause
