@echo off
echo 请确认您正在使用的服务器文件名（检查运行的Python进程）
echo.
echo 正在运行Python进程的服务器文件：
tasklist /FI "IMAGENAME eq python.exe" /FO TABLE /NH
echo.
echo 请检查运行中的服务器是否使用了以下文件之一：
echo - ultimate_fixed_server_v2.py
echo - minimal_server.py
echo - safe_server.py
echo - web_server_final_v2.py
echo - server_9000.py
echo.
pause
