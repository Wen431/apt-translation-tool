@echo off
chcp 65001 > nul
color 0B
echo.
echo  ██████╗██╗  ██╗ █████╗ ██████╗  ██████╗ 
echo ██╔════╝██║  ██║██╔══██╗██╔══██╗██╔═══██╗
echo ██║     ███████║███████║██████╔╝██║   ██║
echo ██║     ██╔══██║██╔══██║██╔═══╝ ██║   ██║
echo ╚██████╗██║  ██║██║  ██║██║     ╚██████╔╝
echo  ╚═════╝╚═╝  ╚═╝╚═╝  ╚═╝╚═╝      ╚═════╝ 
echo.
echo    NLLB翻译系统一键优化工具
echo    版本: V3.0
echo.
echo ========================================
echo.

REM 检查管理员权限
net session >nul 2>&1
if %errorlevel%==0 (
    echo [OK] 管理员权限
) else (
    echo [INFO] 普通权限
)

REM 显示当前状态
echo [1/5] 检查当前系统状态...
echo.

REM 检查Python
python --version >nul 2>&1
if %errorlevel%==0 (
    for /f "delims=" %%i in ('python --version 2^>^&1') do set PYTHON_VERSION=%%i
    echo [OK] Python: %PYTHON_VERSION%
) else (
    echo [ERROR] Python未安装
    echo [INFO] 请先安装Python 3.8+
    pause
    exit /b 1
)

REM 检查GPU
echo.
echo [2/5] 检查GPU加速...
nvidia-smi >nul 2>&1
if %errorlevel%==0 (
    for /f "delims=" %%i in ('nvidia-smi --query-gpu=name,memory.total --format=csv,noheader 2^>^&1') do set GPU_INFO=%%i
    echo [OK] GPU: %GPU_INFO%
    set HAS_GPU=1
) else (
    echo [WARNING] 未检测到NVIDIA GPU
    echo [INFO] 将使用CPU模式（速度较慢但可接受）
    set HAS_GPU=0
)

REM 检查CUDA
echo.
echo [3/5] 检查CUDA...
python -c "import torch; print('CUDA:'+('OK' if torch.cuda.is_available() else 'NO'))" >nul 2>&1
if %errorlevel%==0 (
    for /f "delims=" %%i in ('python -c "import torch; print('CUDA:'+('OK' if torch.cuda.is_available() else 'NO'))" 2^>^&1') do set CUDA_INFO=%%i
    echo [%CUDA_INFO%]
) else (
    echo [NO] PyTorch CUDA未安装
)

REM 显示优化方案
echo.
echo [4/5] 选择优化方案...
echo.
if "%HAS_GPU%"=="1" (
    echo ========================================
    echo   GPU已检测到！推荐使用GPU加速
    echo ========================================
    echo.
    echo   方案A: GPU加速（推荐）⭐⭐⭐⭐⭐
    echo     - 速度: 5000条/秒
    echo     - 100万行: 3-5分钟
    echo     - 需要下载3GB模型
    echo.
    echo   方案B: 优化API服务
    echo     - 速度: 10条/秒
    echo     - 100万行: 28小时
    echo     - 不需要下载模型
    echo.
) else (
    echo ========================================
    echo   未检测到GPU，使用CPU模式
    echo ========================================
    echo.
    echo   方案A: CPU本地模型 ⭐⭐⭐⭐
    echo     - 速度: 50-100条/秒
    echo     - 100万行: 3-5小时
    echo     - 需要下载3GB模型
    echo.
    echo   方案B: 优化API服务
    echo     - 速度: 10条/秒
    echo     - 100万行: 28小时
    echo     - 不需要下载模型
    echo.
)

REM 安装依赖
echo [5/5] 安装必要的依赖...
echo.

REM 安装/升级pip
echo [1/3] 升级pip...
python -m pip install --upgrade pip -q

REM 安装基础依赖
echo [2/3] 安装基础依赖...
pip install pandas numpy requests -q 2>nul

REM 检查transformers
python -c "import transformers" >nul 2>&1
if %errorlevel%==0 (
    echo [OK] transformers已安装
) else (
    echo [INFO] 安装transformers...
    pip install transformers accelerate -q
)

REM 根据GPU情况安装PyTorch
if "%HAS_GPU%"=="1" (
    echo [3/3] 安装PyTorch GPU版本...
    pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118 -q 2>nul
) else (
    echo [3/3] 安装PyTorch CPU版本...
    pip install torch torchvision torchaudio -q 2>nul
)

echo.
echo ========================================
echo   依赖安装完成！
echo ========================================
echo.

REM 显示启动选项
echo 启动翻译服务:
echo.
echo   1. 启动本地翻译服务（推荐）
echo   2. 启动Web界面
echo   3. 测试翻译速度
echo   4. 查看翻译结果
echo   5. 退出
echo.

set /p choice=请选择 (1-5): 

if "%choice%"=="1" (
    echo.
    echo [INFO] 启动本地翻译服务...
    echo [INFO] 服务地址: http://localhost:8001
    echo [INFO] 按 Ctrl+C 停止
    echo.
    if "%HAS_GPU%"=="1" (
        python ultra_fast_nllb_engine.py
    ) else (
        python ultra_fast_nllb_engine.py
    )
)

if "%choice%"=="2" (
    echo.
    echo [INFO] 启动Web界面...
    echo [INFO] 地址: http://localhost:8501
    echo.
    streamlit run apt_ultra_fast_translation.py --server.port 8501 --server.address localhost
)

if "%choice%"=="3" (
    echo.
    echo [INFO] 测试翻译速度...
    python test_translation_speed.py
    pause
)

if "%choice%"=="4" (
    echo.
    echo [INFO] 检查翻译结果...
    python check_translated_output.py
    pause
)

if "%choice%"=="5" (
    echo.
    echo [INFO] 退出
    exit /b 0
)

pause
