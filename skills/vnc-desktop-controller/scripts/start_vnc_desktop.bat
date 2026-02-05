@echo off
chcp 65001 >nul
echo ==========================================
echo   VNC 桌面控制器 - 启动脚本
echo ==========================================
echo.

:: 设置路径
set SCRIPT_DIR=%~dp0
set PROJECT_DIR=%SCRIPT_DIR%..\..\..
cd /d "%PROJECT_DIR%"

echo [*] 工作目录: %CD%
echo.

:: 检查 Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未找到 Python！请先安装 Python 3.8+
    pause
    exit /b 1
)

echo [OK] Python 已安装

:: 检查依赖
echo.
echo [*] 检查依赖...
python -c "import playwright" >nul 2>&1
if errorlevel 1 (
    echo [!] 未安装 Playwright，正在安装...
    pip install playwright Pillow
    playwright install chromium
) else (
    echo [OK] Playwright 已安装
)

python -c "import websockify" >nul 2>&1
if errorlevel 1 (
    echo [!] 未安装 websockify，正在安装...
    pip install websockify
) else (
    echo [OK] websockify 已安装
)

:: 检查 VNC 环境
echo.
echo [*] 检查 VNC 环境...

:: 检查 TightVNC
tasklist | findstr "tvnserver" >nul
if errorlevel 1 (
    echo [!] TightVNC 未运行
    
    :: 尝试启动
    if exist "C:\Program Files\TightVNC\tvnserver.exe" (
        echo [*] 正在启动 TightVNC...
        start "TightVNC" "C:\Program Files\TightVNC\tvnserver.exe"
        timeout /t 3 >nul
        echo [OK] TightVNC 已启动
    ) else if exist "D:\Program Files\TightVNC\tvnserver.exe" (
        echo [*] 正在启动 TightVNC...
        start "TightVNC" "D:\Program Files\TightVNC\tvnserver.exe"
        timeout /t 3 >nul
        echo [OK] TightVNC 已启动
    ) else (
        echo [错误] 找不到 TightVNC！
        echo 请先运行 install-tightvnc.bat 安装
        pause
        exit /b 1
    )
) else (
    echo [OK] TightVNC 正在运行
)

:: 检查 websockify
tasklist | findstr "python" | findstr "websockify" >nul
if errorlevel 1 (
    echo [!] Websockify 未运行
    
    :: 启动 websockify
    set TOOLS_DIR=C:\Users\fxyyserver\tools
    set NOVNC_DIR=%TOOLS_DIR%\novnc
    set WEBSOCKIFY_DIR=%TOOLS_DIR%\websockify
    
    if exist "%WEBSOCKIFY_DIR%" (
        echo [*] 正在启动 Websockify...
        cd /d "%WEBSOCKIFY_DIR%"
        start "Websockify" cmd /c "python -m websockify --web %NOVNC_DIR% 6080 localhost:5900"
        cd /d "%PROJECT_DIR%"
        timeout /t 2 >nul
        echo [OK] Websockify 已启动 (6080 -> 5900)
    ) else (
        echo [警告] 找不到 websockify 目录
        echo 路径: %WEBSOCKIFY_DIR%
    )
) else (
    echo [OK] Websockify 正在运行
)

:: 等待服务就绪
echo.
echo [*] 等待服务就绪...
timeout /t 3 >nul

echo.
echo ==========================================
echo   VNC 环境已就绪！
echo ==========================================
echo.
echo [连接信息]
echo   主机: localhost
echo   端口: 6080
echo   密码: 123456
echo.
echo [可用命令]
echo   1. 启动示例: python skills\vnc-desktop-controller\examples\example_notepad.py
echo   2. 启动 KiCad: python skills\vnc-desktop-controller\scripts\vnc_desktop_controller.py --app kicad
echo   3. 自定义脚本: 参考 examples\ 目录
echo.

:: 询问是否运行示例
set /p run_example="是否运行记事本示例? (y/n): "
if /i "%run_example%"=="y" (
    echo.
    echo [*] 启动记事本示例...
    python skills\vnc-desktop-controller\examples\example_notepad.py
)

echo.
echo [*] 完成！
echo.
pause
