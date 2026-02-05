@echo off
chcp 65001 >nul
echo ==========================================
echo   启动 VNC Docker 容器
echo ==========================================

:: 检查 Docker 是否运行
docker info >nul 2>&1
if errorlevel 1 (
    echo [错误] Docker 未运行，请先启动 Docker Desktop
    pause
    exit /b 1
)

:: 检查容器是否已存在
docker ps -a --format "{{.Names}}" | findstr "my-vnc-desk" >nul
if %errorlevel% == 0 (
    echo [信息] 容器已存在，正在重启...
    docker stop my-vnc-desk >nul 2>&1
    docker start my-vnc-desk
) else (
    echo [信息] 创建新的 VNC 容器...
    docker run -d -p 6080:80 -v /dev/shm:/dev/shm --name my-vnc-desk dorowu/ubuntu-desktop-lxde-vnc
)

if %errorlevel% == 0 (
    echo.
    echo ==========================================
    echo   ✅ VNC 容器启动成功！
    echo ==========================================
    echo.
    echo 请等待 10-15 秒让服务完全启动...
    echo 然后访问: http://localhost:6080
    echo.
    timeout /t 10 /nobreak >nul
    start http://localhost:6080
) else (
    echo [错误] 容器启动失败
    pause
)
