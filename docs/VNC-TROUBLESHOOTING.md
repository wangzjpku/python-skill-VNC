# VNC 问题排查指南

## 问题1: 浏览器显示灰色/黑屏

### 原因
TightVNC 在**服务模式**下运行时，无法捕获桌面画面。

### 解决方案: 切换到用户模式

#### 方法A: 手动切换（推荐）

1. **停止服务模式**
   ```batch
   net stop tvnserver
   ```

2. **启动用户模式**
   - 找到 TightVNC 安装位置（通常在 `C:\Program Files\TightVNC\`）
   - 双击运行 `tvnserver.exe`
   - 右键系统托盘图标 → **Run in Application Mode**

3. **重新启动 Websockify**
   ```batch
   cd %USERPROFILE%\tools\websockify
   python -m websockify --web %USERPROFILE%\tools\novnc 6080 localhost:5900
   ```

#### 方法B: 使用修复脚本

运行 `scripts\fix-vnc-user-mode.bat`（待创建）

---

## 问题2: PyAutoGUI 截图中没有 KiCad

### 原因分析
1. KiCad 启动后被其他窗口遮挡
2. 启动失败（路径错误或其他问题）
3. 窗口最小化

### 解决方案

#### 确保 KiCad 可见

1. **关闭现有 KiCad**
   ```python
   import subprocess
   subprocess.run(['taskkill', '/F', '/IM', 'kicad.exe'])
   ```

2. **启动后激活窗口**
   ```python
   import pyautogui
   # 按 Alt+Tab 切换到 KiCad
   pyautogui.keyDown('alt')
   pyautogui.keyDown('tab')
   pyautogui.keyUp('tab')
   pyautogui.keyUp('alt')
   ```

3. **最大化窗口**
   ```python
   # Alt+Space, X
   pyautogui.keyDown('alt')
   pyautogui.keyDown('space')
   pyautogui.keyUp('space')
   pyautogui.keyUp('alt')
   pyautogui.press('x')
   ```

---

## 推荐的测试流程

由于 VNC 配置复杂，**推荐使用 PyAutoGUI 直接测试**：

```batch
cd start-vnc-test\tests
python test_kicad_visible.py
```

这个脚本会：
1. 关闭现有 KiCad
2. 直接启动并确保窗口在前台
3. 自动最大化窗口
4. 截图验证

---

## 快速检查清单

| 检查项 | 命令 | 期望结果 |
|--------|------|----------|
| TightVNC 运行中 | `tasklist \| findstr tvnserver` | 显示进程 |
| Websockify 运行中 | `netstat -an \| findstr 6080` | 端口 6080 监听 |
| noVNC 可访问 | 浏览器访问 `localhost:6080` | 显示 VNC 界面 |
| KiCad 可启动 | `python test_kicad_visible.py` | 显示 KiCad 窗口 |

---

## 如果还是不行

1. **重启电脑** - 清除所有残留进程
2. **重新安装 TightVNC** - 选择用户模式安装
3. **使用替代方案** - 使用 PyAutoGUI 直接控制，无需 VNC
