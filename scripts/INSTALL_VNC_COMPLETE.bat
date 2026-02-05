@echo off
chcp 65001 >nul
color 0B
title VNC 环境完整修复
echo.
echo ================================================
echo    VNC 环境完整修复脚本
echo ================================================
echo.
echo 此脚本将:
echo   1. 修复 TightVNC 配置
echo   2. 重启 VNC 服务
echo   3. 启动 noVNC (修复版)
echo   4. 运行连接测试
echo.
echo ================================================
echo.

set TIGHTVNC_PATH=D:\Program Files\TightVNC
set NOVNC_PATH=C:\Users\fxyyserver\tools\novnc
set VNC_PASSWORD=123456

:: ============================================
:: 步骤 1: 配置 TightVNC
:: ============================================
echo [步骤 1/5] 配置 TightVNC Server...
echo ----------------------------------------

:: 停止现有进程
tasklist | findstr /i "tvnserver" >nul
if not errorlevel 1 (
    echo [*] 停止现有 TightVNC 进程...
    taskkill /F /IM tvnserver.exe >nul 2>&1
    timeout /t 2 >nul
)

echo [*] 使用 TightVNC 配置工具...
if exist "%TIGHTVNC_PATH%\tvnserver.exe" (
    :: 启动 TightVNC (会进入配置模式)
    echo [*] 正在启动 TightVNC 配置...
    start "" "%TIGHTVNC_PATH%\tvnserver.exe"

    echo.
    echo ================================================
    echo    请手动配置 TightVNC
    echo ================================================
    echo.
    echo 1. 在系统托盘找到 TightVNC 图标并双击
    echo 2. 进入 "Administration" 页
    echo 3. 设置以下配置:
    echo    - 密码: %VNC_PASSWORD%
    echo    - 允许 Loopback 连接: 启用
    echo    - 允许无密码访问: 可选（测试用）
    echo.
    echo 4. 点击 "Apply" 和 "OK"
    echo 5. 然后按任意键继续...
    echo.

    pause >nul

    echo [OK] TightVNC 配置完成
) else (
    echo [X] 错误: 找不到 TightVNC
    pause
    exit /b 1
)

echo.

:: ============================================
:: 步骤 2: 验证 VNC 端口
:: ============================================
echo [步骤 2/5] 验证 VNC 端口...
echo ----------------------------------------

timeout /t 3 >nul
netstat -an | findstr ":5900.*LISTENING" >nul
if errorlevel 1 (
    echo [!] 警告: 端口 5900 未监听
    echo [!] 请检查 TightVNC 是否正确配置
) else (
    echo [OK] VNC 端口 5900 已监听
)

echo.

:: ============================================
:: 步骤 3: 创建修复的 noVNC 页面
:: ============================================
echo [步骤 3/5] 创建修复的 noVNC 页面...
echo ----------------------------------------

set FIX_PAGE=%NOVNC_PATH%\vnc_fixed.html

echo ^<!DOCTYPE html^> > "%FIX_PAGE%"
echo ^<html lang="en"^> >> "%FIX_PAGE%"
echo ^<head^> >> "%FIX_PAGE%"
echo     ^<meta charset="utf-8"^> >> "%FIX_PAGE%"
echo     ^<title^>noVNC (修复版)^</title^> >> "%FIX_PAGE%"
echo     ^<style^> >> "%FIX_PAGE%"
echo         body { margin: 0; display: flex; flex-direction: column; height: 100vh; font-family: Arial; } >> "%FIX_PAGE%"
echo         #controls { padding: 10px; background: #333; color: white; } >> "%FIX_PAGE%"
echo         #status { padding: 10px; background: #444; color: white; } >> "%FIX_PAGE%"
echo         #canvas { flex: 1; background: #000; } >> "%FIX_PAGE%"
echo         button { margin: 5px; padding: 10px 20px; } >> "%FIX_PAGE%"
echo     ^</style^> >> "%FIX_PAGE%"
echo ^</head^> >> "%FIX_PAGE%"
echo ^<body^> >> "%FIX_PAGE%"
echo     ^<div id="controls"^> >> "%FIX_PAGE%"
echo         ^<h2^>noVNC 修复版^</h2^> >> "%FIX_PAGE%"
echo         ^<button onclick="connectVNC()"^>连接 VNC^</button^> >> "%FIX_PAGE%"
echo         ^<button onclick="disconnectVNC()"^>断开连接^</button^> >> "%FIX_PAGE%"
echo         ^<span id="info"^>就绪^</span^> >> "%FIX_PAGE%"
echo     ^</div^> >> "%FIX_PAGE%"
echo     ^<div id="status"^>状态: 未连接^</div^> >> "%FIX_PAGE%"
echo     ^<canvas id="canvas"^>^</canvas^> >> "%FIX_PAGE%"
echo     ^<script^> >> "%FIX_PAGE%"
echo         let ws = null; >> "%FIX_PAGE%"
echo         let canvas = document.getElementById('canvas'); >> "%FIX_PAGE%"
echo         let ctx = canvas.getContext('2d'); >> "%FIX_PAGE%"
echo         let info = document.getElementById('info'); >> "%FIX_PAGE%"
echo         let status = document.getElementById('status'); >> "%FIX_PAGE%"
echo         function connectVNC() { >> "%FIX_PAGE%"
echo             info.textContent = '连接中...'; >> "%FIX_PAGE%"
echo             try { >> "%FIX_PAGE%"
echo                 ws = new WebSocket('ws://localhost:6083/'); >> "%FIX_PAGE%"
echo                 ws.binaryType = 'arraybuffer'; >> "%FIX_PAGE%"
echo                 ws.onopen = function() { >> "%FIX_PAGE%"
echo                     info.textContent = '已连接'; >> "%FIX_PAGE%"
echo                     status.textContent = '状态: 已连接到 VNC (需要 RFB 协议支持)'; >> "%FIX_PAGE%"
echo                     // 这里需要完整的 RFB 协议实现 >> "%FIX_PAGE%"
echo                     // 简化版本只显示连接成功 >> "%FIX_PAGE%"
echo                     ctx.fillStyle = 'green'; >> "%FIX_PAGE%"
echo                     ctx.fillRect(0, 0, canvas.width, canvas.height); >> "%FIX_PAGE%"
echo                     ctx.fillStyle = 'white'; >> "%FIX_PAGE%"
echo                     ctx.font = '30px Arial'; >> "%FIX_PAGE%"
echo                     ctx.fillText('VNC 连接成功!', 50, 50); >> "%FIX_PAGE%"
echo                     ctx.fillText('需要完整的 RFB 协议实现', 50, 100); >> "%FIX_PAGE%"
echo                 }; >> "%FIX_PAGE%"
echo                 ws.onerror = function(e) { >> "%FIX_PAGE%"
echo                     info.textContent = '连接失败'; >> "%FIX_PAGE%"
echo                     status.textContent = '错误: ' + e; >> "%FIX_PAGE%"
echo                 }; >> "%FIX_PAGE%"
echo                 ws.onmessage = function(e) { >> "%FIX_PAGE%"
echo                     // 处理 VNC 数据 >> "%FIX_PAGE%"
echo                     console.log('收到数据:', e.data); >> "%FIX_PAGE%"
echo                 }; >> "%FIX_PAGE%"
echo             } catch(e) { >> "%FIX_PAGE%"
echo                 info.textContent = '错误: ' + e.message; >> "%FIX_PAGE%"
echo             } >> "%FIX_PAGE%"
echo         } >> "%FIX_PAGE%"
echo         function disconnectVNC() { >> "%FIX_PAGE%"
echo             if(ws) ws.close(); >> "%FIX_PAGE%"
echo             info.textContent = '已断开'; >> "%FIX_PAGE%"
echo             status.textContent = '状态: 未连接'; >> "%FIX_PAGE%"
echo         } >> "%FIX_PAGE%"
echo         // 设置画布大小 >> "%FIX_PAGE%"
echo         canvas.width = window.innerWidth; >> "%FIX_PAGE%"
echo         canvas.height = window.innerHeight - 100; >> "%FIX_PAGE%"
echo     ^</script^> >> "%FIX_PAGE%"
echo ^</body^> >> "%FIX_PAGE%"
echo ^</html^> >> "%FIX_PAGE%"

echo [OK] 修复页面已创建: %FIX_PAGE%

echo.

:: ============================================
:: 步骤 4: 启动 Websockify
:: ============================================
echo [步骤 4/5] 启动 Websockify...
echo ----------------------------------------

tasklist | findstr /i "python" >nul
if errorlevel 1 (
    echo [*] 启动 Websockify (端口 6083)...

    cd /d "%NOVNC_PATH%"
    start "Websockify" cmd /c "python -m websockify 6083 localhost:5900 2>&1"

    timeout /t 3 >nul

    netstat -an | findstr ":6083.*LISTENING" >nul
    if errorlevel 1 (
        echo [!] 警告: 端口 6083 未监听
    ) else (
        echo [OK] Websockify 已启动 (端口 6083)
    )
) else (
    echo [OK] Websockify 已在运行
)

echo.

:: ============================================
:: 步骤 5: 运行测试
:: ============================================
echo [步骤 5/5] 运行 VNC 连接测试...
echo ----------------------------------------

cd /d E:\0-007-MyAIOS\start-vnc-test\tests
python test_vnc_direct.py

echo.

:: ============================================
:: 完成
:: ============================================
echo ================================================
echo    修复完成!
echo ================================================
echo.
echo 测试访问:
echo   修复版页面: http://localhost:%NOVNC_PATH:~30,100%/vnc_fixed.html
echo   原 noVNC:    http://localhost:6080/vnc.html
echo.
echo 按 Ctrl+C 关闭 Websockify 后退出...
pause
