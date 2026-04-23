@echo off
cd /d "%~dp0"
chcp 65001 >nul

echo [INFO] 正在启动 CSV Pipeline WebUI...

:: 1. 检查 Python 基础环境
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] 未找到 Python，请先安装 Python 并添加到系统变量 PATH 中。
    pause
    exit /b 1
)

:: 2. 创建虚拟环境
if not exist "venv" (
    echo [INFO] 正在创建虚拟环境 (venv)...
    python -m venv venv
)

:: 3. 安装依赖
echo [INFO] 正在同步依赖项 (requirements.txt)...
call venv\Scripts\activate.bat
python -m pip install -r requirements.txt

:: 4. 启动
echo [INFO] 正在启动 Web 服务...
start "" "http://localhost:8000"

:: 显式使用虚拟环境中的 python 运行脚本
venv\Scripts\python.exe web_server.py

if errorlevel 1 (
    echo [ERROR] 程序异常退出。
    pause
)
