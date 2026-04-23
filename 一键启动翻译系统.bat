@echo off
chcp 65001 >nul
echo ============================================================
echo NLLB翻译系统 - 一键启动
echo ============================================================
echo.

echo [1/3] 检查Python环境...
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python未安装
    pause
    exit /b 1
)
echo ✅ Python已安装

echo.
echo [2/3] 启动翻译服务（端口8001）...
start "NLLB翻译服务" cmd /k "python optimized_nllb_speed_service.py"
timeout /t 3 /nobreak >nul

echo.
echo [3/3] 启动Web界面（端口3000）...
start "NLLB Web界面" cmd /k "python web_server_final_complete.py"
timeout /t 2 /nobreak >nul

echo.
echo ============================================================
echo ✅ 启动完成！
echo ============================================================
echo.
echo 🌐 Web界面地址: http://localhost:3000
echo 📡 翻译服务: http://localhost:8001
echo.
echo 📝 使用步骤:
echo    1. 打开浏览器访问 http://localhost:3000
echo    2. 选择小文件测试（避免处理大文件卡住）
echo    3. 预览文件
echo    4. 选择字段和翻译模式
echo    5. 启动翻译任务
echo    6. 查看进度和结果
echo.
echo 💡 提示:
echo    - 使用小文件测试（test_small.csv, test_new_english.csv）
echo    - 翻译模式: 新建列(_zh) 或 原字段追加
echo    - 后端: NLLB（本地）
echo.
echo 按任意键打开浏览器...
pause >nul
start http://localhost:3000

echo.
echo ============================================================
echo 系统已启动
echo 关闭时请关闭对应的命令行窗口
echo ============================================================
pause