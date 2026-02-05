@echo off
chcp 65001 >nul
echo ==========================================
echo   修复 VNC 并运行测试
echo ==========================================
echo.

:: 停止服务模式的 VNC
echo [*] 停止服务模式 VNC...
taskkill /F /IM tvnserver.exe 2>nul
net stop tvnserver 2>nul
sc stop tvnserver 2>nul
timeout /t 2 >nul

echo.
echo [*] 查找 TightVNC...
set TVNC_PATH=

if exist "C:\Program Files\TightVNC\tvnserver.exe" (
    set TVNC_PATH=C:\Program Files\TightVNC
)
if exist "C:\Program Files (x86)\TightVNC\tvnserver.exe" (
    set TVNC_PATH=C:\Program Files (x86)\TightVNC
)

if "%TVNC_PATH%"=="" (
    echo [错误] 未找到 TightVNC
    echo 请手动运行 TightVNC Server
    pause
    exit /b 1
)

echo [OK] 找到 TightVNC: %TVNC_PATH%
echo.

:: 启动用户模式 VNC
echo [*] 启动用户模式 VNC...
start "TightVNC User Mode" "%TVNC_PATH%\tvnserver.exe" -controlapp -sharefull

timeout /t 3 >nul

:: 检查是否运行
tasklist | findstr "tvnserver" >nul
if errorlevel 1 (
    echo [错误] VNC 启动失败
    echo 请手动启动 TightVNC Server (Application Mode)
    pause
    exit /b 1
)

echo [OK] VNC 用户模式已启动
echo.

:: 启动 websockify
echo [*] 启动 Websockify...
cd /d "C:\Users\fxyyserver\tools\websockify"
start "Websockify" cmd /c "python -m websockify --web C:\Users\fxyyserver\tools\novnc 6080 localhost:5900"

timeout /t 3 >nul

echo [OK] Websockify 已启动
echo.
echo ==========================================
echo   VNC 环境已就绪！
echo ==========================================
echo.
echo 现在可以：
echo   1. 打开浏览器访问 http://localhost:6080/vnc.html
echo   2. 输入密码: 123456
echo   3. 应该能看到 Windows 桌面
echo.
echo 按任意键停止服务...
pause >nul

taskkill /F /IM tvnserver.exe 2>nul
taskkill /F /IM python.exe /FI "WINDOWTITLE eq Websockify" 2>nul
echo [*] 服务已停止
