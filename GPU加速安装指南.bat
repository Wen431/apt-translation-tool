@echo off
chcp 65001 > nul
echo ========================================
echo   GPU加速翻译系统快速配置
echo ========================================
echo.

REM 检查GPU
echo [1/5] 检查GPU...
nvidia-smi >nul 2>&1
if errorlevel 1 (
    echo [WARNING] NVIDIA GPU未检测到
    echo [INFO] 请确保已安装NVIDIA驱动
    echo [INFO] 继续尝试安装...
) else (
    echo [OK] NVIDIA GPU已检测到
    nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
)

REM 检查Python
echo.
echo [2/5] 检查Python...
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python未安装
    pause
    exit /b 1
)
echo [OK] Python已安装

REM 检查PyTorch
echo.
echo [3/5] 检查PyTorch...
python -c "import torch" >nul 2>&1
if errorlevel 1 (
    echo [INFO] PyTorch未安装
    echo [INFO] 正在安装PyTorch GPU版本...
    pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
) else (
    echo [OK] PyTorch已安装
    python -c "import torch; print(f'PyTorch版本: {torch.__version__}'); print(f'CUDA可用: {torch.cuda.is_available()}')"
)

REM 检查transformers
echo.
echo [4/5] 检查transformers...
python -c "import transformers" >nul 2>&1
if errorlevel 1 (
    echo [INFO] transformers未安装
    echo [INFO] 正在安装transformers...
    pip install transformers accelerate
) else (
    echo [OK] transformers已安装
)

REM 检查CUDA
echo.
echo [5/5] 检查CUDA...
python -c "import torch; cuda = torch.cuda.is_available(); print(f'CUDA可用: {cuda}');" >nul 2>&1
if errorlevel 1 (
    echo [WARNING] CUDA不可用
    echo [INFO] 可能需要安装CUDA Toolkit
    echo [INFO] 下载地址: https://developer.nvidia.com/cuda-downloads
) else (
    python -c "import torch; print(f'CUDA版本: {torch.version.cuda}')"
)

echo.
echo ========================================
echo   配置检查完成
echo ========================================
echo.
echo GPU加速选项:
echo   1. 使用GPU加速翻译（推荐） - 需要NVIDIA GPU
echo   2. 使用CPU本地模型 - 速度较慢
echo   3. 使用当前API服务 - 最慢
echo.
echo 启动选项:
echo   1. 启动GPU加速服务
echo   2. 启动Web界面
echo   3. 测试翻译速度
echo   4. 退出
echo.

set /p choice=请选择操作 (1-4): 

if "%choice%"=="1" (
    echo.
    echo [INFO] 启动GPU加速服务（端口8002）...
    echo [INFO] 按 Ctrl+C 停止服务
    echo.
    python ultra_fast_nllb_engine.py
)

if "%choice%"=="2" (
    echo.
    echo [INFO] 启动Web界面（端口8501）...
    echo [INFO] 按 Ctrl+C 停止服务
    echo.
    streamlit run apt_ultra_fast_translation.py
)

if "%choice%"=="3" (
    echo.
    echo [INFO] 测试翻译速度...
    python test_translation_speed.py
)

if "%choice%"=="4" (
    echo.
    echo [INFO] 退出
    exit /b 0
)

pause
