@echo off
chcp 65001 > nul
echo.
echo ========================================
echo   恢复优化版本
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

REM 检查优化版本是否存在
if exist "apt_ultra_fast_translation_backup_20260422_115753.py" (
    echo [2/3] 恢复优化版本...
    copy "apt_ultra_fast_translation_backup_20260422_115753.py" apt_ultra_fast_translation.py >nul 2>&1
    if %errorlevel%==0 (
        echo   ✅ 已恢复优化版本（包含快速扫描、字段选择、分页预览）
    ) else (
        echo   ❌ 恢复失败
    )
) else (
    echo [2/3] ⚠️  优化版本备份文件不存在
)

echo [3/3] 重启Web界面...
echo.

REM 提示用户
echo ========================================
echo   操作完成！
echo ========================================
echo.
echo 💡 优化版本新功能：
echo    ✅ 快速扫描全字段（< 1秒）
echo    ✅ 灵活字段选择（多选组件）
echo    ✅ 高效预览控制（行数/起始位置）
echo    ✅ 统计信息显示（非空数/唯一值）
echo.
echo 🚀 下一步：
echo    streamlit run apt_ultra_fast_translation.py
echo.
echo ========================================
echo.

pause
