@echo off
chcp 65001 >nul
echo.
echo ╔══════════════════════════════════════════════╗
echo ║   🚀 超高速翻译一键启动脚本                    ║
echo ║   CPU优化版本 - 目标50-100行/s                ║
echo ╚══════════════════════════════════════════════╝
echo.

echo [1/5] 检查Python环境...
python --version
if %errorlevel% neq 0 (
    echo ❌ Python未安装，请先安装Python
    pause
    exit /b 1
)
echo ✅ Python环境正常
echo.

echo [2/5] 停止现有服务...
taskkill /F /IM python.exe /T 2>nul
timeout /t 2 /nobreak >nul
echo ✅ 旧服务已停止
echo.

echo [3/5] 启动Web服务器 (端口8899)...
start "Web服务器" cmd /k "python web_server.py"
timeout /t 3 /nobreak >nul
echo ✅ Web服务器已启动
echo.

echo [4/5] 启动超高速翻译服务 (端口8001)...
start "翻译服务" cmd /k "python ultra_fast_cpu_service.py"
timeout /t 3 /nobreak >nul
echo ✅ 翻译服务已启动
echo.

echo [5/5] 测试服务连接...
curl -s http://localhost:8001/health >nul
if %errorlevel% neq 0 (
    echo ⚠️  翻译服务启动中，请稍候...
    timeout /t 5 /nobreak >nul
)

curl -s http://localhost:8899/api/files >nul
if %errorlevel% neq 0 (
    echo ⚠️  Web服务器启动中，请稍候...
    timeout /t 3 /nobreak >nul
)

echo.
echo ╔══════════════════════════════════════════════╗
echo ║   ✅ 所有服务启动完成！                        ║
echo ╚══════════════════════════════════════════════╝
echo.
echo 🌐 Web界面: http://localhost:8899
echo 🚀 翻译API: http://localhost:8001
echo 📊 健康检查: http://localhost:8001/health
echo.
echo 💡 使用方法:
echo    方法1: 在浏览器打开 http://localhost:8899
echo    方法2: python translate_csv_ultra_fast.py <文件名.csv>
echo    方法3: python run_ultra_fast_translation.py <文件名.csv>
echo.
echo ⚡ 性能优化:
echo    - 翻译缓存: 启用
echo    - 并发线程: 20
echo    - 批量大小: 256
echo    - 目标速度: 50-100 行/s
echo.
echo 📝 注意:
echo    - 当前为CPU优化版本，适合无GPU环境
echo    - 要达到4000-5000行/s需要NVIDIA GPU
echo    - 按 Ctrl+C 可停止服务
echo.
pause
