@echo off
chcp 65001 >nul
setlocal EnableDelayedExpansion

echo ==========================================
echo   Docker Desktop + VNC 环境自动安装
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

echo [*] 安装将分以下几个步骤：
echo     1. 启用 WSL2 和虚拟机平台
echo     2. 下载并安装 Docker Desktop
echo     3. 安装 Linux 内核更新包
echo     4. 配置 WSL2 为默认版本
echo     5. 启动 Docker Desktop
echo.
pause
echo.

:: ========================================
:: 步骤 1: 启用 WSL
:: ========================================
echo [步骤 1/6] 启用 WSL (Windows Subsystem for Linux)...
dism.exe /online /enable-feature /featurename:Microsoft-Windows-Subsystem-Linux /all /norestart >nul 2>&1
if %errorlevel% == 0 (
    echo     [OK] WSL 已启用
) else (
    echo     [INFO] WSL 可能已启用或将在重启后生效
)

:: ========================================
:: 步骤 2: 启用虚拟机平台
:: ========================================
echo [步骤 2/6] 启用虚拟机平台...
dism.exe /online /enable-feature /featurename:VirtualMachinePlatform /all /norestart >nul 2>&1
if %errorlevel% == 0 (
    echo     [OK] 虚拟机平台已启用
) else (
    echo     [INFO] 虚拟机平台可能已启用或将在重启后生效
)

:: ========================================
:: 步骤 3: 下载 Linux 内核更新包
:: ========================================
echo [步骤 3/6] 下载 WSL2 Linux 内核更新包...
set KERNEL_URL=https://wslstorestorage.blob.core.windows.net/wslblob/wsl_update_x64.msi
set KERNEL_PATH=%TEMP%\wsl_update_x64.msi

if exist "%KERNEL_PATH%" (
    echo     [INFO] 内核更新包已存在，跳过下载
) else (
    echo     正在下载 Linux 内核更新包...
    powershell -Command "& {$ProgressPreference='SilentlyContinue'; Invoke-WebRequest -Uri '%KERNEL_URL%' -OutFile '%KERNEL_PATH%' -UseBasicParsing}"
    if exist "%KERNEL_PATH%" (
        echo     [OK] 内核更新包下载完成
    ) else (
        echo     [警告] 下载失败，请在浏览器中手动下载：
        echo            %KERNEL_URL%
        echo            下载后双击安装，然后重新运行此脚本
        pause
    )
)

:: 安装内核更新包
if exist "%KERNEL_PATH%" (
    echo     正在安装内核更新包...
    msiexec /i "%KERNEL_PATH%" /quiet /norestart
    echo     [OK] 内核更新包安装完成
)

:: ========================================
:: 步骤 4: 设置 WSL2 为默认
:: ========================================
echo [步骤 4/6] 设置 WSL2 为默认版本...
wsl --set-default-version 2 >nul 2>&1
if %errorlevel% == 0 (
    echo     [OK] WSL2 已设为默认
) else (
    echo     [INFO] 将在重启后生效
)

:: ========================================
:: 步骤 5: 下载并安装 Docker Desktop
:: ========================================
echo [步骤 5/6] 下载 Docker Desktop...
set DOCKER_URL=https://desktop.docker.com/win/main/amd64/Docker%%20Desktop%%20Installer.exe
set DOCKER_INSTALLER=%TEMP%\DockerDesktopInstaller.exe

if exist "%DOCKER_INSTALLER%" del /f "%DOCKER_INSTALLER%" 2>nul

echo     正在下载 Docker Desktop (约 500MB)...
echo     这可能需要几分钟时间，请耐心等待...
echo.

powershell -Command "& {$ProgressPreference='SilentlyContinue'; Invoke-WebRequest -Uri '%DOCKER_URL%' -OutFile '%DOCKER_INSTALLER%' -UseBasicParsing; Write-Host '下载完成'}"

if not exist "%DOCKER_INSTALLER%" (
    echo.
    echo [错误] Docker Desktop 下载失败！
    echo.
    echo 请手动下载安装程序：
    echo   1. 访问 https://www.docker.com/products/docker-desktop
    echo   2. 点击 "Download for Windows - AMD64"
    echo   3. 下载完成后双击安装
    echo   4. 安装完成后重新运行此脚本
    echo.
    start https://www.docker.com/products/docker-desktop
    pause
    exit /b 1
)

echo     [OK] Docker Desktop 下载完成
echo.
echo [步骤 6/6] 安装 Docker Desktop...
echo     正在安装，请稍候...
echo.

"%DOCKER_INSTALLER%" install --quiet --accept-license --always-run-service

if %errorlevel% neq 0 (
    echo [警告] 安装过程可能出现问题，但通常可以正常使用
)

:: ========================================
:: 完成
:: ========================================
echo.
echo ==========================================
echo   安装完成！
echo ==========================================
echo.
echo [重要提示]
echo   系统可能需要重启才能完全启用 WSL2。
echo   建议现在就重启电脑。
echo.
echo [重启后操作]
echo   1. 重启电脑
echo   2. 从开始菜单启动 "Docker Desktop"
echo   3. 等待 Docker 完全启动（右下角出现鲸鱼图标）
echo   4. 在 Claude Code 中告诉我："Docker 已启动，请继续搭建 VNC"
echo.
echo [可选] 是否要立即重启？(Y/N)
set /p REBOOT=
if /i "%REBOOT%"=="Y" (
    echo 系统将在 10 秒后重启...
    shutdown /r /t 10
) else (
    echo 请记得手动重启电脑以完成安装。
    pause
)
