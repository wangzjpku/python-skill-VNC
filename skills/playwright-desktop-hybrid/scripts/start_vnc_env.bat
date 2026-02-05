@echo off
chcp 65001 >nul
echo ============================================
echo  Playwright VNC 混合自动化 - 环境启动脚本
echo ============================================
echo.

REM 检查 Docker
where docker >nul 2>nul
if %errorlevel% neq 0 (
    echo [错误] Docker 未安装或未在 PATH 中
    echo 请安装 Docker Desktop: https://www.docker.com/products/docker-desktop
    exit /b 1
)

REM 检查 VNC 容器是否已在运行
docker ps | findstr "vnc-server" >nul
if %errorlevel% equ 0 (
    echo [*] VNC 服务器已在运行
    goto :show_info
)

REM 启动 VNC 服务器
echo [*] 启动 VNC Docker 容器...
docker run -d --name vnc-server ^
    -p 5900:5900 ^
    -p 6080:6080 ^
    -e VNC_PW=password ^
    -e VNC_RESOLUTION=1280x800 ^
    --rm ^
    theasp/novnc:latest

if %errorlevel% neq 0 (
    echo [错误] 启动 VNC 容器失败
    exit /b 1
)

echo [*] VNC 服务器已启动

:show_info
echo.
echo ============================================
echo  环境信息
echo ============================================
echo VNC 服务器: localhost:5900
echo noVNC 页面: http://localhost:6080/vnc.html
echo 密码: password
echo.
echo 浏览器访问 noVNC:
echo   http://localhost:6080/vnc.html
echo.
echo Python 连接代码:
echo   from playwright_vnc_controller import PlaywrightVNCController
echo   async with PlaywrightVNCController() as ctrl:
echo       await ctrl.vnc_click(100, 100)
echo.
echo ============================================
echo.

REM 检查 Python 依赖
echo [*] 检查 Python 依赖...
python -c "import playwright" 2>nul
if %errorlevel% neq 0 (
    echo [警告] playwright 未安装
    echo 运行: pip install playwright
    echo 然后: playwright install chromium
)

echo [*] 环境准备完成！
echo.
echo 运行示例:
echo   cd skills\playwright-desktop-hybrid\examples
echo   python demo.py basic
pause
