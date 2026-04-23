@echo off
chcp 65001 > nul
echo.
echo ========================================
echo   恢复基础版本
echo ========================================
echo.

REM 备份当前版本
echo [1/3] 备份当前版本...
copy apt_ultra_fast_translation.py apt_ultra_fast_translation_backup_latest.py >nul 2>&1
if %errorlevel%==0 (
    echo   ✅ 已备份到 apt_ultra_fast_translation_backup_latest.py
) else (
    echo   ⚠️  备份失败或文件不存在
)

REM 检查基础版本是否存在
if exist "apt_translation_app.py" (
    echo [2/3] 恢复基础版本...
    copy apt_translation_app.py apt_ultra_fast_translation.py >nul 2>&1
    if %errorlevel%==0 (
        echo   ✅ 已恢复基础版本（简单稳定）
    ) else (
        echo   ❌ 恢复失败
    )
) else (
    echo [2/3] ⚠️  基础版本文件不存在
)

echo [3/3] 重启Web界面...
echo.

REM 提示用户
echo ========================================
echo   操作完成！
echo ========================================
echo.
echo 💡 基础版本特点：
echo    ✅ 简单稳定
echo    ✅ 4个标签页：预览、过滤、处理、翻译
echo    ✅ 无额外依赖
echo.
echo 🚀 下一步：
echo    streamlit run apt_ultra_fast_translation.py
echo.
echo ========================================
echo.

pause
