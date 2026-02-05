@echo off
chcp 65001 >nul
cls
echo.
echo ================================================
echo    TightVNC 完整配置向导
echo ================================================
echo.
echo 此脚本将帮助您:
echo   1. 停止 TightVNC 服务
echo   2. 打开配置界面
echo   3. 指导您启用 loopback 连接
echo   4. 重启服务并测试
echo.
pause
cls

echo.
echo ================================================
echo    步骤 1: 停止 TightVNC 服务
echo ================================================
echo.

set TIGHTVNC_PATH=D:\Program Files\TightVNC

tasklist | findstr /i "tvnserver" >nul
if not errorlevel 1 (
    echo [*] 正在停止 TightVNC 服务...
    taskkill /F /IM tvnserver.exe >nul 2>&1
    timeout /t 3 >nul
    echo [OK] 服务已停止
) else (
    echo [OK] 服务未运行
)

echo.
echo ================================================
echo    步骤 2: 打开 TightVNC 配置
echo ================================================
echo.

echo [*] 正在打开配置界面...
start "" "%TIGHTVNC_PATH%\tvnserver.exe"

echo.
echo ================================================
echo    步骤 3: 手动配置 Loopback
echo ================================================
echo.
echo 请按照以下步骤操作:
echo.
echo   1. 在系统托盘找到 TightVNC 图标 (可能需要点击 ^ 图标)
echo   2. 双击图标打开 "TightVNC Server Configuration"
echo   3. 点击 "Administration" (管理) 页
echo   4. 勾选 "Allow loopback connections" (允许回环连接)
echo   5. 点击 "Apply" 和 "OK"
echo.
echo 完成后按任意键继续...
pause >nul

echo.
echo ================================================
echo    步骤 4: 重启服务
echo ================================================
echo.

echo [*] 等待 3 秒...
timeout /t 3 >nul

echo [*] 检查端口 5900...
netstat -an | findstr ":5900.*LISTENING" >nul
if errorlevel 1 (
    echo [!] 端口 5900 未监听
) else (
    echo [OK] VNC 端口 5900 已监听
)

echo.
echo ================================================
echo    步骤 5: 测试连接
echo ================================================
echo.

echo [*] 正在测试 VNC 连接...
cd /d E:\0-007-MyAIOS\start-vnc-test\tests
python -c "import socket; s=socket.socket(); s.settimeout(2); result=s.connect_ex(('localhost',5900)); s.close(); print('[OK] VNC 可连接' if result==0 else '[FAIL] VNC 不可连接')"

echo.
echo ================================================
echo    配置完成!
echo ================================================
echo.
echo 现在可以在浏览器访问:
echo   http://localhost:6086/vnc.html?host=localhost^&port=6080^&autoconnect=true
echo.
pause
