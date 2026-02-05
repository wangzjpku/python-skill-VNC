@echo off
chcp 65001 >nul
echo ==========================================
echo   手动启动 VNC 环境 (管理员模式)
echo ==========================================
echo.
echo 此脚本需要管理员权限运行
echo 请右键点击此文件，选择"以管理员身份运行"
echo.

:: 检查管理员权限
net session >nul 2>&1
if errorlevel 1 (
    echo [错误] 需要管理员权限!
    echo 请右键以管理员身份运行此脚本
    pause
    exit /b 1
)

echo [OK] 已获得管理员权限
echo.

set TIGHTVNC_PATH=D:\Program Files\TightVNC

:: 步骤 1: 启动 TightVNC Server
echo ==========================================
echo 步骤 1: 启动 TightVNC Server
echo ==========================================
echo.

if exist "%TIGHTVNC_PATH%\tvnserver.exe" (
    echo [*] 启动 TightVNC Server...
    start "" "%TIGHTVNC_PATH%\tvnserver.exe"
    echo     [OK] TightVNC Server 已启动
) else (
    echo [错误] 找不到 TightVNC: %TIGHTVNC_PATH%
    pause
    exit /b 1
)

timeout /t 5 >nul

:: 检查端口
netstat -an | findstr ":5900.*LISTENING" >nul
if errorlevel 1 (
    echo     [警告] 端口 5900 未监听，可能需要手动配置
) else (
    echo     [OK] VNC 端口 5900 已监听
)

echo.

:: 步骤 2: 启动 Websockify
echo ==========================================
echo 步骤 2: 启动 Websockify
echo ==========================================
echo.

tasklist | findstr /i "python" | findstr "websockify" >nul
if errorlevel 1 (
    echo [*] 启动 Websockify...
    cd /d C:\Users\fxyyserver\tools\websockify
    start "Websockify" cmd /c "python -m websockify --web C:\Users\fxyyserver\tools\novnc 6080 localhost:5900"
    timeout /t 3 >nul
    echo     [OK] Websockify 已启动
) else (
    echo     [OK] Websockify 已在运行
)

echo.

:: 步骤 3: 打开浏览器
echo ==========================================
echo 步骤 3: 打开 noVNC 页面
echo ==========================================
echo.

timeout /t 2 >nul
start http://localhost:6080/vnc.html

echo.
echo ==========================================
echo   VNC 环境启动完成!
echo ==========================================
echo.
echo 访问地址: http://localhost:6080/vnc.html
echo VNC 密码: 123456 (如果您设置过)
echo.
echo 如果看不到桌面:
echo   1. 检查 TightVNC 是否在系统托盘运行
echo   2. 点击页面上的 "Connect" 按钮
echo   3. 输入 VNC 密码
echo.
pause
