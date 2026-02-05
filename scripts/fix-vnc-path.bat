@echo off
chcp 65001 >nul
echo ==========================================
echo   修复 VNC 环境
echo ==========================================
echo.

set TIGHTVNC_PATH=D:\Program Files\TightVNC
set TVNSERVER=%TIGHTVNC_PATH%\tvnserver.exe

echo [*] 检查 TightVNC 安装...
if not exist "%TVNSERVER%" (
    echo [错误] 找不到 TightVNC Server!
    echo 路径: %TVNSERVER%
    pause
    exit /b 1
)
echo     [OK] 找到 TightVNC: %TVNSERVER%

echo.
echo [*] 检查 TightVNC 进程...
tasklist | findstr /i "tvnserver" >nul
if errorlevel 1 (
    echo     [*] TightVNC 未运行，正在启动...
    start "" "%TVNSERVER%"
    timeout /t 3 >nul
    echo     [OK] TightVNC 已启动
) else (
    echo     [OK] TightVNC 正在运行
)

echo.
echo [*] 检查端口 5900...
netstat -an | findstr ":5900.*LISTENING" >nul
if errorlevel 1 (
    echo     [警告] 端口 5900 未监听，等待启动...
    timeout /t 5 >nul
    netstat -an | findstr ":5900.*LISTENING" >nul
    if errorlevel 1 (
        echo     [错误] 端口 5900 仍未监听!
        echo     请手动启动 TightVNC Server
    ) else (
        echo     [OK] 端口 5900 已监听
    )
) else (
    echo     [OK] 端口 5900 已监听
)

echo.
echo [*] 检查 Websockify...
tasklist | findstr /i "python" >nul
if errorlevel 1 (
    echo     [警告] Websockify 未运行
    echo     请运行: scripts\start-vnc-env.bat
) else (
    echo     [OK] Websockify 正在运行
)

echo.
echo ==========================================
echo   修复完成!
echo ==========================================
echo.
echo 现在可以访问 noVNC:
echo   http://localhost:6080/vnc.html
echo.
pause
