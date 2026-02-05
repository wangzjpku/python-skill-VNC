@echo off
chcp 65001 >nul
echo ==========================================
echo   手动修复 VNC（需要管理员权限）
echo ==========================================
echo.
echo 请按以下步骤操作：
echo.
echo [步骤 1] 停止现有 VNC
echo   1. 右键点击任务栏
echo   2. 选择"任务管理器"
echo   3. 找到"tvnserver.exe"或"TightVNC"
echo   4. 右键点击，选择"结束任务"
echo.
echo [步骤 2] 下载并安装 TightVNC
echo   1. 访问: https://www.tightvnc.com/download.php
echo   2. 下载: TightVNC for Windows (64-bit)
echo   3. 运行安装程序
echo   4. 选择"Custom"安装，勾选"TightVNC Server"
echo   5. 设置密码: 123456
echo   6. 完成安装
echo.
echo [步骤 3] 启动用户模式 VNC
echo   方法 A: 从开始菜单启动
echo     - 开始菜单 -> TightVNC -> TightVNC Server
echo
echo   方法 B: 直接运行
echo     - 打开: C:\Program Files\TightVNC\
echo     - 双击: tvnserver.exe
echo     - 右键系统托盘图标 -> Run in Application Mode
echo.
echo [步骤 4] 启动 Websockify
echo   打开命令提示符，运行:
echo   cd C:\Users\fxyyserver\tools\websockify
echo   python -m websockify --web C:\Users\fxyyserver\tools\novnc 6080 localhost:5900
echo.
echo [步骤 5] 测试 VNC
echo   1. 打开浏览器
echo   2. 访问: http://localhost:6080/vnc.html
echo   3. 输入密码: 123456
echo   4. 应该能看到 Windows 桌面
echo.
echo ==========================================
echo   替代方案：使用 PyAutoGUI（推荐）
echo ==========================================
echo 如果不想配置 VNC，可以直接使用 PyAutoGUI:
echo   cd start-vnc-test\tests
echo   python test_kicad_focused.py
echo.
echo 这会直接控制 Windows 桌面，无需 VNC。
echo.
pause
