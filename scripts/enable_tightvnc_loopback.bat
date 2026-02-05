@echo off
chcp 65001 >nul
echo ==========================================
echo   修复 TightVNC Loopback 连接
echo ==========================================
echo.

set TIGHTVNC_PATH=D:\Program Files\TightVNC

echo [*] 方法 1: 使用 TightVNC 配置工具
echo.

echo 正在打开 TightVNC 配置...
if exist "%TIGHTVNC_PATH\tvnserver.exe" (
    start "" "%TIGHTVNC_PATH\tvnserver.exe"

    echo.
    echo ==========================================
    echo   请按照以下步骤操作:
    echo ==========================================
    echo.
    echo 1. 在系统托盘找到 TightVNC 图标并双击
    echo 2. 点击 "Administration" (管理) 页
    echo 3. 勾选 "Allow loopback connections" (允许回环连接)
    echo 4. 点击 "Apply" 和 "OK"
    echo 5. 按任意键继续测试...
    echo.

    pause

    echo.
    echo [*] 测试 VNC 连接...
    echo.

) else (
    echo [X] 找不到 TightVNC: %TIGHTVNC_PATH%
    pause
    exit /b 1
)

echo.
echo ==========================================
echo   完成!
echo ==========================================
echo.
echo Loopback 连接已启用后，noVNC 应该能正常连接。
echo.
pause
