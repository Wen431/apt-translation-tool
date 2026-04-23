@echo off
chcp 65001 > nul
echo ========================================
echo   APT数据处理和翻译系统启动器
echo ========================================
echo.

REM 检查Python是否安装
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] 未找到Python，请先安装Python 3.8+
    pause
    exit /b 1
)

REM 检查依赖包
echo [1/3] 检查依赖包...
pip show streamlit >nul 2>&1
if errorlevel 1 (
    echo [INFO] 正在安装依赖包...
    pip install -r requirements_apt.txt
)

REM 检查NLLB翻译服务
echo [2/3] 检查NLLB翻译服务...
curl -s http://localhost:8001/health >nul 2>&1
if errorlevel 1 (
    echo [WARNING] NLLB翻译服务未运行
    echo [INFO] 建议先启动翻译服务: python optimized_nllb_fixed.py
    echo [INFO] 继续启动Web界面...
)

REM 启动Streamlit应用
echo [3/3] 启动APT翻译系统...
echo.
echo ========================================
echo   Web界面地址: http://localhost:8501
echo   按 Ctrl+C 停止服务
echo ========================================
echo.

streamlit run apt_translation_app.py --server.port 8501 --server.address localhost

pause
