# Windows 远程桌面 + noVNC 方案

由于 TightVNC/RealVNC 安装复杂，改用 Windows 内置的远程桌面 + RDP-to-VNC 桥接方案。

## 方案优势

- ✅ 使用 Windows 内置 RDP（无需安装第三方 VNC）
- ✅ 性能更好，支持音频传输
- ✅ 稳定可靠，无黑屏问题
- ✅ 原生支持 Windows GUI 应用

## 架构

```
Claude Code → Playwright → noVNC → Websockify → RDP Client → Windows RDP Server
```

## 替代方案：直接 RDP 控制

### 方案 1：Python RDP 客户端

使用 `pyrdp` 或 `rdp` 库直接连接 RDP：

```python
from rdp import RDPClient

client = RDPClient()
client.connect('localhost', username='your_username', password='your_password')
client.click(100, 100)  # 点击坐标
client.screenshot()      # 截图
```

### 方案 2：Playwright 控制本地应用（推荐）

跳过 VNC/RDP，直接用 Playwright 控制本地安装的浏览器，配合 Windows 自动化工具：

```python
# 用 Playwright 控制浏览器，显示操作指南
# 用 pyautogui 直接控制 Windows GUI
import pyautogui

# 截图
pyautogui.screenshot('desktop.png')

# 点击屏幕位置
pyautogui.click(100, 200)

# 打开 KiCad
pyautogui.press('win')
pyautogui.typewrite('kicad')
pyautogui.press('enter')
```

## 推荐：PyAutoGUI 方案（最简单）

### 安装
```batch
pip install pyautogui pillow
```

### 示例脚本
```python
import pyautogui
import time

# 截图当前屏幕
pyautogui.screenshot('screen.png')

# 找到 KiCad 图标并点击
location = pyautogui.locateOnScreen('kicad_icon.png')
if location:
    pyautogui.click(location)

# 等待窗口打开
time.sleep(3)

# 点击菜单
pyautogui.click(50, 30)  # File 菜单
```

## 结论

对于 Windows GUI 自动化，**PyAutoGUI 比 VNC 更简单可靠**：
- 直接控制 Windows，无需网络传输
- 速度更快，无延迟
- 可以识别图像、点击特定元素
- 适合自动化 KiCad 等 Windows 应用

建议改用 PyAutoGUI 方案。
