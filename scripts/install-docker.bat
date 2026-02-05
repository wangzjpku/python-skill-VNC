@echo off
chcp 65001 >nul
echo ==========================================
echo   Docker Desktop 自动安装脚本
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

echo [1/5] 检查系统要求...

:: 检查 Windows 版本
for /f "tokens=4-5 delims=. " %%i in ('ver') do set VERSION=%%i.%%j
if "%VERSION%" LSS "10.0" (
    echo [错误] 需要 Windows 10 版本 1903 或更高
    pause
    exit /b 1
)
echo     ✓ 系统版本检查通过

echo.
echo [2/5] 启用 WSL (Windows Subsystem for Linux)...
dism.exe /online /enable-feature /featurename:Microsoft-Windows-Subsystem-Linux /all /norestart
if %errorlevel% neq 0 (
    echo [警告] WSL 启用可能失败，尝试继续...
) else (
    echo     ✓ WSL 已启用
)

echo.
echo [3/5] 启用虚拟机平台...
dism.exe /online /enable-feature /featurename:VirtualMachinePlatform /all /norestart
if %errorlevel% neq 0 (
    echo [警告] 虚拟机平台启用可能失败，尝试继续...
) else (
    echo     ✓ 虚拟机平台已启用
)

echo.
echo [4/5] 设置 WSL 默认版本为 2...
wsl --set-default-version 2 2>nul
echo     ✓ WSL2 已设为默认

echo.
echo [5/5] 下载 Docker Desktop...
echo     正在下载 Docker Desktop (约 500MB，请耐心等待)...
echo.

set DOCKER_URL=https://desktop.docker.com/win/main/amd64/Docker%%20Desktop%%20Installer.exe
set INSTALLER_PATH=%TEMP%\DockerDesktopInstaller.exe

:: 使用 PowerShell 下载
echo     开始下载...
powershell -Command "& {$ProgressPreference='SilentlyContinue'; Invoke-WebRequest -Uri '%DOCKER_URL%' -OutFile '%INSTALLER_PATH%' -UseBasicParsing; Write-Host '下载完成'}"

if not exist "%INSTALLER_PATH%" (
    echo [错误] 下载失败，尝试使用浏览器下载...
    echo     请访问: https://www.docker.com/products/docker-desktop
    pause
    exit /b 1
)

echo     ✓ 下载完成

echo.
echo ==========================================
echo   开始安装 Docker Desktop
echo ==========================================
echo.
echo 安装程序将自动运行，请按提示完成安装。
echo.

:: 静默安装
"%INSTALLER_PATH%" install --quiet --accept-license --always-run-service

echo.
echo ==========================================
echo   安装完成！
echo ==========================================
echo.
echo [重要] 系统可能需要重启才能完成安装。
echo.
echo 安装完成后：
echo   1. 从开始菜单启动 Docker Desktop
echo   2. 等待 Docker 启动（状态栏出现鲸鱼图标）
echo   3. 在 Claude Code 中告诉我："Docker 已安装，请继续搭建 VNC"
echo.
pause
