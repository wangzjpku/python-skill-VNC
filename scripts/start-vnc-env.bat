@echo off
chcp 65001 >nul
echo ==========================================
echo   启动 Windows VNC + noVNC 环境
echo ==========================================
echo.

set TOOLS_DIR=C:\Users\fxyyserver\tools
set NOVNC_DIR=%TOOLS_DIR%\novnc
set WEBSOCKIFY_DIR=%TOOLS_DIR%\websockify

:: 检查 TightVNC 是否运行
tasklist | findstr "tvnserver" >nul
if errorlevel 1 (
    echo [*] TightVNC Server 未运行，正在启动...

    if exist "C:\Program Files\TightVNC\tvnserver.exe" (
        start "TightVNC" "C:\Program Files\TightVNC\tvnserver.exe"
        timeout /t 3 >nul
        echo     [OK] TightVNC 已启动
    ) else (
        echo [错误] 找不到 TightVNC！
        echo 请先安装 TightVNC Server:
        echo   https://www.tightvnc.com/download.php
        pause
        exit /b 1
    )
) else (
    echo [OK] TightVNC Server 正在运行
)

echo.
echo [*] 启动 Websockify (WebSocket代理)...
cd /d "%WEBSOCKIFY_DIR%"

:: 启动 websockify (端口 6080 -> 5900)
start "Websockify" cmd /c "python -m websockify --web %NOVNC_DIR% --cert self.pem 6080 localhost:5900 2>&1 || python -m websockify --web %NOVNC_DIR% 6080 localhost:5900"
timeout /t 2 >nul
echo     [OK] Websockify 已启动 (6080 -> 5900)

echo.
echo [*] 启动浏览器访问 noVNC...
timeout /t 1 >nul
start http://localhost:6080/vnc.html?host=localhost&port=6080&password=123456&autoconnect=true&reconnect=true

echo.
echo ==========================================
echo   环境启动完成！
echo ==========================================
echo.
echo 浏览器将自动打开 noVNC 页面
echo 如未自动打开，请手动访问:
echo   http://localhost:6080/vnc.html
echo.
echo [连接信息]
echo   主机: localhost
echo   端口: 6080
echo   VNC密码: 123456 (你在安装TightVNC时设置的密码)
echo.
echo [提示]
echo - 浏览器页面加载后点击 "Connect" 连接
echo - 如果显示黑屏，请确保 TightVNC 服务已启动
echo - 可以在 Claude Code 中使用 Playwright 访问上述地址
echo.
echo 按任意键关闭服务...
pause >nul

:: 关闭服务
taskkill /F /IM python.exe /FI "WINDOWTITLE eq Websockify" >nul 2>&1
echo.
echo [*] 服务已关闭
