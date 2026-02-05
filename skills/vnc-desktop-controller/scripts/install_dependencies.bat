@echo off
chcp 65001 >nul
echo ==========================================
echo   安装 VNC 桌面控制器依赖
echo ==========================================
echo.

echo [*] 安装 Python 依赖...
echo.

:: 升级 pip
python -m pip install --upgrade pip

:: 安装核心依赖
echo [1/3] 安装 Playwright...
pip install playwright Pillow

echo.
echo [2/3] 安装浏览器...
playwright install chromium

echo.
echo [3/3] 安装 websockify...
pip install websockify

echo.
echo ==========================================
echo   依赖安装完成！
echo ==========================================
echo.
pause
