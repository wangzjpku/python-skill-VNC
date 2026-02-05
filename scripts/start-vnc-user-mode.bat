@echo off
chcp 65001 >nul
echo ==========================================
echo   启动 VNC 用户模式 (解决黑屏问题)
echo ==========================================
echo.

set TVNC_PATH=C:\Program Files\TightVNC
set TOOLS_DIR=C:\Users\fxyyserver\tools

:: 停止服务模式的 VNC
echo [*] 停止服务模式 VNC...
taskkill /F /IM tvnserver.exe 2>nul
net stop tvnserver 2>nul

:: 启动用户模式的 VNC Server
echo [*] 启动用户模式 VNC Server...
"%TVNC_PATH%\tvnserver.exe" -controlapp -sharefull

timeout /t 3 >nul

:: 检查 VNC 是否运行
tasklist | findstr "tvnserver" >nul
if errorlevel 1 (
    echo [错误] VNC 启动失败
    pause
    exit /b 1
)

echo [OK] VNC Server 已启动 (用户模式)
echo.

:: 启动 websockify
echo [*] 启动 Websockify...
cd /d "%TOOLS_DIR%\websockify"
start "Websockify" cmd /c "python -m websockify --web %TOOLS_DIR%\novnc 6080 localhost:5900"

timeout /t 3 >nul

echo [OK] Websockify 已启动
echo.
echo ==========================================
echo   环境启动完成！
echo ==========================================
echo.
echo 请打开浏览器访问:
echo   http://localhost:6080/vnc.html
echo.
echo 点击 Connect 连接，密码: 123456
echo.
echo [重要提示]
echo 用户模式下的 VNC 可以正确显示桌面
echo 如需停止，请关闭此窗口
echo.
pause

taskkill /F /IM python.exe /FI "WINDOWTITLE eq Websockify" 2>nul
taskkill /F /IM tvnserver.exe 2>nul
