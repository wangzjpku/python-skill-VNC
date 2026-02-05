@echo off
chcp 65001 >nul
echo ==========================================
echo   启动修复版 VNC 环境
echo ==========================================
echo.

:: 配置
set NOVNC_PATH=C:\Users\fxyyserver\tools\novnc
set VNC_PORT=5900
set WEB_PORT=6082

echo [*] 启动 Python HTTP 服务器 (端口 %WEB_PORT%)...
echo [*] noVNC 路径: %NOVNC_PATH%
echo.

cd /d "%NOVNC_PATH%"

:: 启动 Python HTTP 服务器
start "noVNC HTTP Server" cmd /c "python -m http.server %WEB_PORT% 2>&1 || pause"

echo [*] 等待服务器启动...
timeout /t 3 >nul

netstat -an | findstr ":%WEB_PORT%.*LISTENING" >nul
if errorlevel 1 (
    echo [!] 警告: 端口 %WEB_PORT% 未监听
) else (
    echo [OK] HTTP 服务器已启动 (端口 %WEB_PORT%)
)

echo.
echo [*] 启动 websockify (端口 %WEB_PORT%+1 = 6083)...

:: websockify 在单独端口
start "Websockify" cmd /c "python -m websockify 6083 localhost:%VNC_PORT% 2>&1 || pause"

timeout /t 2 >nul

echo.
echo ==========================================
echo   VNC 环境已启动!
echo ==========================================
echo.
echo 访问地址:
echo   http://localhost:%WEB_PORT%/vnc.html
echo.
echo VNC 连接:
echo   主机: localhost
echo   端口: 6083 (websockify)
echo   密码: 123456
echo.
echo 按任意键关闭...
pause >nul

:: 清理
taskkill /F /IM python.exe /FI "WINDOWTITLE eq noVNC*" >nul 2>&1
taskkill /F /IM python.exe /FI "WINDOWTITLE eq Websockify" >nul 2>&1
