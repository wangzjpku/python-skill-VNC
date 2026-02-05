@echo off
chcp 65001 >nul
echo ==========================================
echo   Windows VNC + noVNC 自动化环境搭建
echo ==========================================
echo.

:: 创建工具目录
set TOOLS_DIR=%USERPROFILE%\tools
set NOVNC_DIR=%TOOLS_DIR%\novnc
set WEBSOCKIFY_DIR=%TOOLS_DIR%\websockify
mkdir "%TOOLS_DIR%" 2>nul

echo [1/4] 检查依赖...
echo     需要手动安装 TightVNC Server
echo.

:: 检查是否已安装 TightVNC
if exist "C:\Program Files\TightVNC\tvnserver.exe" (
    echo     [OK] TightVNC 已安装
) else (
    echo     [待安装] TightVNC Server
    echo.
    echo ==========================================
    echo   请手动安装 TightVNC Server
    echo ==========================================
    echo.
    echo 1. 访问: https://www.tightvnc.com/download.php
    echo 2. 下载: TightVNC for Windows (64-bit)
    echo 3. 安装时选择 "Custom" 安装 Server 组件
    echo 4. 设置密码: 123456 (测试用)
    echo 5. 端口保持默认: 5900
    echo.
    start https://www.tightvnc.com/download.php
    pause
)

echo.
echo [2/4] 下载 noVNC...
if not exist "%NOVNC_DIR%" (
    echo     正在下载 noVNC...
    cd /d "%TOOLS_DIR%"
    git clone https://github.com/novnc/noVNC.git novnc 2>nul
    if errorlevel 1 (
        echo     [备用] 使用直接下载...
        powershell -Command "Invoke-WebRequest -Uri 'https://github.com/novnc/noVNC/archive/refs/heads/master.zip' -OutFile '%TEMP%\novnc.zip'"
        powershell -Command "Expand-Archive -Path '%TEMP%\novnc.zip' -DestinationPath '%TOOLS_DIR%' -Force"
        move "%TOOLS_DIR%\noVNC-master" "%NOVNC_DIR%"
    )
    echo     [OK] noVNC 已下载
) else (
    echo     [OK] noVNC 已存在
)

echo.
echo [3/4] 下载 websockify...
if not exist "%WEBSOCKIFY_DIR%" (
    echo     正在下载 websockify...
    cd /d "%TOOLS_DIR%"
    git clone https://github.com/novnc/websockify.git websockify 2>nul
    if errorlevel 1 (
        echo     [备用] 使用直接下载...
        powershell -Command "Invoke-WebRequest -Uri 'https://github.com/novnc/websockify/archive/refs/heads/master.zip' -OutFile '%TEMP%\websockify.zip'"
        powershell -Command "Expand-Archive -Path '%TEMP%\websockify.zip' -DestinationPath '%TOOLS_DIR%' -Force"
        move "%TOOLS_DIR%\websockify-master" "%WEBSOCKIFY_DIR%"
    )
    echo     [OK] websockify 已下载
) else (
    echo     [OK] websockify 已存在
)

echo.
echo [4/4] 创建启动脚本...

echo @echo off > "%TOOLS_DIR%\start-vnc-web.bat"
echo chcp 65001 ^>nul >> "%TOOLS_DIR%\start-vnc-web.bat"
echo echo 启动 noVNC Web 服务... >> "%TOOLS_DIR%\start-vnc-web.bat"
echo cd /d "%NOVNC_DIR%" >> "%TOOLS_DIR%\start-vnc-web.bat"
echo start http://localhost:6080/vnc.html?host=localhost^&port=6080^&password=123456 >> "%TOOLS_DIR%\start-vnc-web.bat"
echo python -m http.server 6080 >> "%TOOLS_DIR%\start-vnc-web.bat"

echo     [OK] 启动脚本已创建: %TOOLS_DIR%\start-vnc-web.bat

echo.
echo ==========================================
echo   安装完成！
echo ==========================================
echo.
echo [使用步骤]
echo 1. 确保 TightVNC Server 已安装并运行
echo    - 系统托盘应显示 VNC 图标
echo    - 右键图标 ^> Start Service
echo.
echo 2. 启动 noVNC Web 服务
echo    运行: %TOOLS_DIR%\start-vnc-web.bat
echo.
echo 3. 在浏览器中访问
echo    http://localhost:6080/vnc.html
echo    密码: 123456
echo.
echo 4. 在 Claude Code 中测试
echo    使用 Playwright 访问上述地址
echo.
pause
