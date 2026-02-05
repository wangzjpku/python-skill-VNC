@echo off
chcp 65001 >nul
color 0A
title VNC 环境完整启动脚本
echo.
echo ================================================
echo    VNC 环境完整启动脚本
echo ================================================
echo.
echo 此脚本将:
echo   1. 启动 TightVNC Server (端口 5900)
echo   2. 启动 Websockify (端口 6080)
echo   3. 打开 noVNC 页面
echo.
echo ================================================
echo.

:: ============================================
:: 配置
:: ============================================
set TIGHTVNC_PATH=D:\Program Files\TightVNC
set NOVNC_PATH=C:\Users\fxyyserver\tools\novnc
set WEBSOCKIFY_PATH=C:\Users\fxyyserver\tools\websockify
set VNC_PORT=5900
set WEB_PORT=6080

:: ============================================
:: 步骤 1: 检查并启动 TightVNC
:: ============================================
echo [步骤 1/4] 检查 TightVNC Server...
echo ----------------------------------------

if not exist "%TIGHTVNC_PATH%\tvnserver.exe" (
    echo [X] 错误: 找不到 TightVNC Server
    echo    路径: %TIGHTVNC_PATH%\tvnserver.exe
    echo.
    goto :error_exit
)

:: 检查是否已运行
tasklist | findstr /i "tvnserver" >nul 2>&1
if errorlevel 1 (
    echo [*] TightVNC 未运行，正在启动...
    echo [*] 路径: %TIGHTVNC_PATH%\tvnserver.exe

    :: 尝试启动 TightVNC
    start "" "%TIGHTVNC_PATH%\tvnserver.exe"

    echo [*] 等待 TightVNC 启动...
    timeout /t 5 >nul

    :: 再次检查
    tasklist | findstr /i "tvnserver" >nul 2>&1
    if errorlevel 1 (
        echo [!] 警告: TightVNC 可能未启动
        echo [!] 请检查系统托盘是否有 VNC 图标
    ) else (
        echo [OK] TightVNC Server 已启动
    )
) else (
    echo [OK] TightVNC Server 已在运行
)

echo.

:: ============================================
:: 步骤 2: 检查端口
:: ============================================
echo [步骤 2/4] 检查 VNC 端口...
echo ----------------------------------------

netstat -an | findstr ":%VNC_PORT%.*LISTENING" >nul 2>&1
if errorlevel 1 (
    echo [!] 警告: 端口 %VNC_PORT% 未监听
    echo [!] TightVNC 可能需要手动配置
    echo [!] 如果您是用户模式启动，请运行 TightVNC 手动设置密码
) else (
    echo [OK] VNC 端口 %VNC_PORT% 已监听
)

echo.

:: ============================================
:: 步骤 3: 启动 Websockify
:: ============================================
echo [步骤 3/4] 检查 Websockify...
echo ----------------------------------------

if not exist "%WEBSOCKIFY_PATH%" (
    echo [X] 错误: 找不到 websockify
    echo    路径: %WEBSOCKIFY_PATH%
    echo.
    goto :error_exit
)

:: 检查是否已有 websockify 运行
tasklist | findstr /i "python" >nul 2>&1
netstat -ano | findstr ":%WEB_PORT%.*LISTENING" | findstr "4464" >nul 2>&1
if errorlevel 1 (
    echo [*] 启动 Websockify...
    echo [*] 端口: %WEB_PORT% -^> %VNC_PORT%
    echo [*] noVNC: %NOVNC_PATH%

    cd /d "%WEBSOCKIFY_PATH%"

    :: 启动 websockify (后台)
    start "Websockify VNC Proxy" cmd /c "python -m websockify --web %NOVNC_PATH% %WEB_PORT% localhost:%VNC_PORT% 2>&1 || pause"

    echo [*] 等待 Websockify 启动...
    timeout /t 3 >nul

    netstat -an | findstr ":%WEB_PORT%.*LISTENING" >nul 2>&1
    if errorlevel 1 (
        echo [!] 警告: 端口 %WEB_PORT% 未监听
    ) else (
        echo [OK] Websockify 已启动 (端口 %WEB_PORT%)
    )
) else (
    echo [OK] Websockify 已在运行 (端口 %WEB_PORT%)
)

echo.

:: ============================================
:: 步骤 4: 打开浏览器
:: ============================================
echo [步骤 4/4] 打开 noVNC 页面...
echo ----------------------------------------

timeout /t 2 >nul
start http://localhost:%WEB_PORT%/vnc.html

echo [OK] 浏览器已打开
echo.

:: ============================================
:: 完成
:: ============================================
echo ================================================
echo    VNC 环境启动完成!
echo ================================================
echo.
echo 连接信息:
echo   noVNC URL: http://localhost:%WEB_PORT%/vnc.html
echo   VNC 端口: %VNC_PORT%
echo   Web 端口: %WEB_PORT%
echo.
echo 默认密码: 123456 (或您设置的密码)
echo.
echo 故障排除:
echo   1. 如果看不到桌面，检查 TightVNC 是否运行
echo   2. 点击页面上的 "Connect" 按钮
echo   3. 输入 VNC 密码
echo   4. 如果显示黑屏，按 Ctrl+Alt+Del 解锁屏幕
echo.
echo 按任意键关闭此窗口...
echo (VNC 服务将继续运行)
pause >nul

exit /b 0

:error_exit
echo.
echo ================================================
echo    启动失败!
echo ================================================
echo.
echo 请检查:
echo   1. TightVNC 是否已正确安装
echo   2. 安装路径是否正确
echo   3. 是否有管理员权限
echo.
pause
exit /b 1
