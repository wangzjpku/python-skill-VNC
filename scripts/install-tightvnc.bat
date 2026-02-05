@echo off
chcp 65001 >nul
echo ==========================================
echo   TightVNC Server 自动安装
echo ==========================================
echo.

:: 检查管理员权限
net session >nul 2>&1
if %errorlevel% neq 0 (
    echo [错误] 需要管理员权限！
    echo 请右键点击此脚本，选择"以管理员身份运行"
    pause
    exit /b 1
)

set INSTALLER=%USERPROFILE%\Downloads\tightvnc-setup.msi

if not exist "%INSTALLER%" (
    echo [下载] 正在下载 TightVNC...
    powershell -Command "Invoke-WebRequest -Uri 'https://www.tightvnc.com/download/2.8.85/tightvnc-2.8.85-gpl-setup-64bit.msi' -OutFile '%INSTALLER%'"
)

if not exist "%INSTALLER%" (
    echo [错误] 下载失败！
    pause
    exit /b 1
)

echo [*] 正在安装 TightVNC...
echo     安装路径: C:\Program Files\TightVNC\
echo     设置密码: 123456
echo.

:: 静默安装 (设置密码为 123456)
msiexec /i "%INSTALLER%" /quiet /norestart SET_USECONTROLAUTHENTICATION=1 VALUE_OF_USECONTROLAUTHENTICATION=1 SET_CONTROLPASSWORD=1 VALUE_OF_CONTROLPASSWORD=123456 SET_USEVNCAUTHENTICATION=1 VALUE_OF_USEVNCAUTHENTICATION=1 SET_VNCPASSWORD=1 VALUE_OF_VNCPASSWORD=123456

if %errorlevel% neq 0 (
    echo [警告] 静默安装可能失败，尝试普通安装...
    msiexec /i "%INSTALLER%" /passive /norestart
)

echo.
echo [*] 等待安装完成...
timeout /t 5 >nul

:: 检查是否安装成功
if exist "C:\Program Files\TightVNC\tvnserver.exe" (
    echo [OK] TightVNC 安装成功！
    echo.
    echo [*] 正在启动 TightVNC Server...
    "C:\Program Files\TightVNC\tvnserver.exe" -service
    timeout /t 2 >nul
    echo [OK] TightVNC Server 已启动
    echo.
    echo ==========================================
    echo   安装完成！
    echo ==========================================
    echo.
    echo [配置信息]
    echo   安装路径: C:\Program Files\TightVNC\
    echo   VNC 密码: 123456
    echo   端口: 5900
    echo.
    echo [下一步]
    echo   现在可以运行 start-vnc-env.bat 启动环境了
    echo.
) else (
    echo [错误] 安装失败！
    echo 请手动安装:
    echo   %INSTALLER%
)

pause
