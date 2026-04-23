@echo off
chcp 65001 > nul
echo ========================================
echo   APT超高速翻译系统启动器
echo ========================================
echo.

REM 检查Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] 未找到Python
    pause
    exit /b 1
)

REM 检查依赖
echo [1/4] 检查依赖包...
pip show streamlit >nul 2>&1
if errorlevel 1 (
    echo [INFO] 安装依赖...
    pip install streamlit pandas numpy requests -q
)

REM 启动翻译服务
echo [2/4] 启动NLLB翻译服务...
start "NLLB翻译服务" cmd /k "python optimized_nllb_fixed.py"

timeout /t 5 > nul

REM 检查翻译服务
echo [3/4] 检查翻译服务...
curl -s http://localhost:8001/health >nul 2>&1
if errorlevel 1 (
    echo [WARNING] 翻译服务可能未启动
    echo [INFO] 请手动启动: python optimized_nllb_fixed.py
)

REM 启动Web界面
echo [4/4] 启动超高速翻译系统...
echo.
echo ========================================
echo   Web界面: http://localhost:8501
echo   翻译服务: http://localhost:8001
echo ========================================
echo.

streamlit run apt_ultra_fast_translation.py --server.port 8501 --server.address localhost --server.headless true

pause
