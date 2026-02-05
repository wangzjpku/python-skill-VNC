@echo off
chcp 65001 >nul
echo ==========================================
echo   启动 Windows VNC + noVNC 环境
echo ==========================================
echo.

set TOOLS_DIR=%USERPROFILE%\tools
set NOVNC_DIR=%TOOLS_DIR%\novnc
set WEBSOCKIFY_DIR=%TOOLS_DIR%\websockify

:: 检查 TightVNC 是否运行
tasklist | findstr "tvnserver" >nul
if errorlevel 1 (
    echo [警告] TightVNC Server 未运行！
    echo.
    echo 请按以下步骤启动：
    echo 1. 开始菜单 ^> TightVNC ^> TightVNC Server
    echo 2. 或运行: "C:\Program Files\TightVNC\tvnserver.exe" -controlservice -start
    echo.
    choice /C YN /M "是否现在尝试启动 TightVNC"
    if errorlevel 2 goto :skip_vnc
    if errorlevel 1 (
        if exist "C:\Program Files\TightVNC\tvnserver.exe" (
            start "TightVNC" "C:\Program Files\TightVNC\tvnserver.exe"
            timeout /t 3 >nul
            echo [OK] TightVNC 已启动
        ) else (
            echo [错误] 找不到 TightVNC，请先安装
            pause
            exit /b 1
        )
    )
) else (
    echo [OK] TightVNC Server 正在运行
)

:skip_vnc
echo.
echo [1/2] 启动 Websockify (VNC->WebSocket 转换)...
cd /d "%WEBSOCKIFY_DIR%"

:: 检查 Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未找到 Python，请先安装 Python
    pause
    exit /b 1
)

:: 安装 websockify 依赖
echo     检查依赖...
python -c "import websockify" 2>nul
if errorlevel 1 (
    echo     安装 websockify 包...
    cd /d "%WEBSOCKIFY_DIR%"
    pip install -e . 2>nul
    if errorlevel 1 (
        pip install websockify
    )
)

:: 启动 websockify (端口 6080 -> 5900)
echo     启动 WebSocket 代理 6080 -> 5900...
start "Websockify" cmd /c "cd /d %WEBSOCKIFY_DIR% && python -m websockify --web %NOVNC_DIR% 6080 localhost:5900"
timeout /t 2 >nul
echo     [OK] Websockify 已启动

echo.
echo [2/2] 启动浏览器...
timeout /t 1 >nul
start http://localhost:6080/vnc.html?host=localhost&port=6080&password=123456&autoconnect=true&reconnect=true

echo.
echo ==========================================
echo   环境启动完成！
echo ==========================================
echo.
echo VNC Web 地址: http://localhost:6080/vnc.html
echo VNC 密码: 123456
echo.
echo [提示]
echo - 浏览器中点击 ^"Connect^" 连接 VNC
echo - 如果显示黑屏，请确认 TightVNC 服务已启动
echo - 在 Claude Code 中使用 Playwright 访问以上地址
echo.
echo 按任意键关闭服务...
pause >nul

:: 关闭服务
taskkill /F /IM python.exe /FI "WINDOWTITLE eq Websockify" >nul 2>&1
echo 服务已关闭
