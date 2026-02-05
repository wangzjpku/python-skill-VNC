@echo off
chcp 65001 >nul
echo ==========================================
echo   修复 VNC 安装
echo ==========================================
echo.

:: 下载 TightVNC
echo [*] 下载 TightVNC...
set INSTALLER=%TEMP%\tightvnc-setup.msi
powershell -Command "Invoke-WebRequest -Uri 'https://www.tightvnc.com/download/2.8.85/tightvnc-2.8.85-gpl-setup-64bit.msi' -OutFile '%INSTALLER%'"

if not exist "%INSTALLER%" (
    echo [错误] 下载失败
    echo 请手动下载: https://www.tightvnc.com/download.php
    pause
    exit /b 1
)

echo [*] 安装 TightVNC...
msiexec /i "%INSTALLER%" /passive /norestart

echo.
echo [*] 等待安装完成...
timeout /t 5

if exist "C:\Program Files\TightVNC\tvnserver.exe" (
    echo [OK] 安装成功！
    echo.
    echo [*] 启动 VNC Server...
    "C:\Program Files\TightVNC\tvnserver.exe" -controlapp -sharefull
    echo [OK] VNC 已启动
) else (
    echo [错误] 安装失败
)

echo.
pause
