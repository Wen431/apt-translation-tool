@echo off
chcp 65001 > nul
echo.
echo ========================================
echo   APT数据处理和翻译系统 - 新手版
echo ========================================
echo.
echo [INFO] 启动新手友好版Web界面...
echo.
echo [OK] 翻译服务: http://localhost:8001
echo [OK] Web界面: http://localhost:8501
echo.
echo ========================================
echo.

streamlit run apt_newbie_friendly.py --server.port 8501 --server.address localhost --server.headless true

pause
