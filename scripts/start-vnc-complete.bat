@echo off
chcp 65001 >nul
echo ==========================================
echo   启动完整 VNC 环境 (用户模式)
echo ==========================================
echo.

set TVNC_PATH=C:\Program Files\TightVNC
set TOOLS_DIR=C:\Users\fxyyserver\tools

:: 停止服务模式的VNC
echo [*] 停止服务模式VNC...
taskkill /F /IM tvnserver.exe 2>nul
net stop tvnserver 2>nul

echo.
echo [*] 启动用户模式 VNC Server...
start "TightVNC" "%TVNC_PATH%\tvnserver.exe" -controlapp -sharefull

timeout /t 3 >nul

echo [*] 检查VNC是否运行...
tasklist | findstr "tvnserver" >nul
if errorlevel 1 (
    echo [错误] VNC启动失败
    pause
    exit /b 1
)

echo [OK] VNC Server已启动(用户模式)
echo.

:: 启动websockify
echo [*] 启动Websockify代理...
cd /d "%TOOLS_DIR%\websockify"
start "Websockify" cmd /c "python -m websockify --web %TOOLS_DIR%\novnc 6080 localhost:5900"

timeout /t 3 >nul

echo [OK] Websockify已启动
echo.
echo ==========================================
echo   环境启动完成！
echo ==========================================
echo.
echo 现在可以:
echo   1. 打开浏览器访问: http://localhost:6080/vnc.html
echo   2. 输入密码: 123456
echo   3. 应该能看到Windows桌面
echo.
echo 按任意键停止服务...
pause >nul

taskkill /F /IM python.exe /FI "WINDOWTITLE eq Websockify" 2>nul
taskkill /F /IM tvnserver.exe 2>nul
echo [*] 服务已停止
