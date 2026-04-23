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
start "NLLB Web界面" cmd /k "python web_server_with_pipeline.py"
timeout /t 2 /nobreak >nul

echo.
echo ============================================================
echo ✅ 启动完成！
echo ============================================================
echo.
echo 🌐 Web界面地址: http://localhost:3000
echo 📡 翻译服务: http://localhost:8001
echo.
echo 功能说明:
echo   1. 打开浏览器访问 http://localhost:3000
echo   2. 选择CSV文件并预览
echo   3. 选择要处理的字段
echo   4. 配置过滤和裁剪选项
echo   5. 选择翻译模式: "全部翻译"（确保所有内容翻译成中文）
echo   6. 点击"启动任务管线"
echo   7. 等待处理完成
echo.
echo 优化特性:
echo   ✅ 本地字典 - 高频词汇极速响应
echo   ✅ 智能缓存 - 避免重复翻译
echo   ✅ 中文跳过 - 自动识别并跳过中文内容
echo   ✅ 并发处理 - 20个并发线程
echo   ✅ 批量优化 - 提升吞吐量10-100倍
echo.
echo 💡 提示:
echo   - 选择"全部翻译"模式确保所有内容翻译成中文
echo   - 翻译服务会自动跳过已翻译的中文内容
echo   - 缓存会加速重复内容的翻译
echo.
echo 按任意键打开浏览器...
pause >nul
start http://localhost:3000

echo.
echo ============================================================
echo 系统已启动，请在浏览器中使用
echo 关闭时请关闭这两个命令行窗口
echo ============================================================
pause