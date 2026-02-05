---
name: playwright-desktop-hybrid
description: 通过 Playwright 控制浏览器内的 VNC 客户端，从而实现同时操控 Web 页面、内嵌桌面应用程序和其他 GUI 程序的 Python 库，组成一个 Skill。
trigger:
  - playwright vnc
  - 浏览器控制桌面
  - 混合自动化
  - vnc in browser
  - playwright + vnc
version: 1.0.0
author: Claude Code
---

# Playwright + VNC 混合自动化

**python-skill-VNC** 是一个通过 Playwright 控制浏览器内的 VNC 客户端，从而实现同时操控 Web 页面、内嵌桌面应用程序和其他 GUI 程序的 Python 库，组成一个 Skill。其核心原理是：Playwright 启动浏览器并加载 VNC 网页界面，通过 JavaScript 注入的方式模拟鼠标点击、键盘输入等操作，这些操作经由 WebSocket 转发到 VNC 服务器，最终控制真实的桌面程序。典型应用场景包括：在浏览器一个标签页操作 VNC 桌面（如打开记事本、运行 KiCad），同时在另一个标签页访问网页，实现"一套 API 同时控制浏览器和桌面"的混合自动化需求。

## 架构

```
你的代码
    ↓
Playwright API
    ↓
浏览器 (Chrome/Firefox)
    ├─ 标签1: VNC 客户端 → WebSocket → VNC 服务器 → 桌面程序
    └─ 标签2: 普通网页 (Google, 测试页面等)
    ↓
对外暴露: 仅 Playwright 接口 (默认 localhost:端口)
```

## 核心特点

- 🌐 **纯浏览器方案** - 所有操作通过浏览器完成，无需本地 pywinauto
- 🎭 **统一 API** - 使用 Playwright 同时控制 Web 和桌面
- 👁️ **可视化** - 实时看到 VNC 桌面操作过程
- 🔒 **隔离安全** - 桌面控制运行在浏览器沙箱内
- 📸 **自动截图** - 利用 Playwright 的截图功能记录 VNC

## 前置要求

### 1. 安装依赖

```bash
pip install playwright
playwright install chromium
```

### 2. 启动 VNC 服务器

选择以下任一方式：

**方式 A: Docker (推荐，跨平台)**
```bash
docker run -d --name vnc-server \
    -p 5900:5900 -p 6080:6080 \
    -e VNC_PW=password \
    theasp/novnc:latest
```

**方式 B: Windows TightVNC**
```bash
# 安装 TightVNC 后启动服务
# 确保端口 5900 和 6080 可用
```

**方式 C: 手动启动 noVNC**
```bash
# 1. 启动 VNC 服务器 (如 TightVNC, TigerVNC)
vncserver :0 -geometry 1280x800

# 2. 启动 noVNC
git clone https://github.com/novnc/noVNC.git
cd noVNC
./utils/novnc_proxy --vnc localhost:5900 --listen 6080
```

## 快速开始

### 基础用法

```python
import asyncio
from playwright_vnc_controller import PlaywrightVNCController

async def main():
    async with PlaywrightVNCController(headless=False) as ctrl:
        # VNC 已自动连接，开始操作桌面
        await ctrl.vnc_click(100, 200)
        await ctrl.vnc_type("Hello World")
        await ctrl.vnc_hotkey("ctrl", "alt", "t")

        # 截图
        await ctrl.vnc_screenshot("desktop.png")

asyncio.run(main())
```

### 同时操作 Web 和桌面

```python
async with PlaywrightVNCController() as ctrl:
    # 1. 操作 VNC 桌面
    await ctrl.vnc_click(100, 100)
    await ctrl.vnc_type("echo 'Hello'")

    # 2. 创建新标签页操作网页
    web_page = await ctrl.new_page("web")
    await web_page.goto("https://example.com")
    await web_page.click("#submit")

    # 3. 切回 VNC 继续操作桌面
    await ctrl.switch_to_vnc()
    await ctrl.vnc_hotkey("return")
```

## API 参考

### 初始化

```python
from playwright_vnc_controller import PlaywrightVNCController, VNCConfig

config = VNCConfig(
    host="localhost",
    port=5900,           # VNC 端口
    websocket_port=6080, # noVNC WebSocket 端口
    password="password"  # VNC 密码（可选）
)

ctrl = PlaywrightVNCController(
    vnc_config=config,
    browser_type="chromium",  # chromium, firefox, webkit
    headless=False,           # False 可见浏览器窗口
    viewport={"width": 1400, "height": 900}
)
```

### VNC 操作

| 方法 | 说明 | 示例 |
|------|------|------|
| `vnc_click(x, y)` | 点击坐标 | `await ctrl.vnc_click(100, 200)` |
| `vnc_double_click(x, y)` | 双击 | `await ctrl.vnc_double_click(100, 200)` |
| `vnc_right_click(x, y)` | 右键 | `await ctrl.vnc_right_click(100, 200)` |
| `vnc_drag(x1, y1, x2, y2)` | 拖拽 | `await ctrl.vnc_drag(100, 100, 200, 200)` |
| `vnc_type(text)` | 输入文本 | `await ctrl.vnc_type("Hello")` |
| `vnc_hotkey(*keys)` | 组合键 | `await ctrl.vnc_hotkey("ctrl", "c")` |
| `vnc_screenshot(path)` | 截图 | `await ctrl.vnc_screenshot("img.png")` |
| `vnc_wait(ms)` | 等待 | `await ctrl.vnc_wait(1000)` |

### 浏览器页面管理

```python
# 创建新页面
web_page = await ctrl.new_page("google")

# 获取页面
page = ctrl.get_page("google")

# 切换回 VNC 标签
await ctrl.switch_to_vnc()

# 获取 VNC 页面对象
vnc_page = ctrl.vnc_page
```

### Playwright 原生 API

```python
# 获取 Playwright Page 对象后使用原生 API
page = ctrl.get_page("web")
await page.goto("https://example.com")
await page.click("#button")
await page.fill("#input", "text")
content = await page.content()
```

## 完整示例

### 示例 1: 记事本自动化

```python
async with PlaywrightVNCController(headless=False) as ctrl:
    # 打开记事本
    await ctrl.vnc_hotkey("win", "r")
    await ctrl.vnc_wait(500)
    await ctrl.vnc_type("notepad")
    await ctrl.vnc_hotkey("return")
    await ctrl.vnc_wait(2000)

    # 输入文本
    await ctrl.vnc_type("Hello from Playwright!")

    # 保存
    await ctrl.vnc_hotkey("ctrl", "s")
    await ctrl.vnc_wait(1000)
    await ctrl.vnc_type("test.txt")
    await ctrl.vnc_hotkey("return")
```

### 示例 2: 网页触发下载 + 桌面处理

```python
async with PlaywrightVNCController() as ctrl:
    # 打开下载页面
    web = await ctrl.new_page("download")
    await web.goto("https://example.com/download")
    await web.click("#download-btn")

    # 等待下载对话框
    await ctrl.vnc_wait(2000)

    # 在 VNC 中处理保存对话框
    await ctrl.switch_to_vnc()
    await ctrl.vnc_click(800, 600)  # 点击保存
    await ctrl.vnc_type("myfile.pdf")
    await ctrl.vnc_hotkey("return")
```

### 示例 3: 多标签页协作

```python
async with PlaywrightVNCController() as ctrl:
    # 标签1: VNC 桌面 (自动创建)
    await ctrl.vnc_click(100, 100)

    # 标签2: 搜索引擎
    google = await ctrl.new_page("google")
    await google.goto("https://google.com")
    await google.fill("input", "error code 0x80070005")
    await google.press("input", "Enter")

    # 标签3: 测试页面
    test = await ctrl.new_page("test")
    await test.goto("https://example.com/test")

    # 切回 VNC 应用搜索结果
    await ctrl.switch_to_vnc()
    await ctrl.vnc_type("解决方案...")
```

## 运行示例

```bash
cd skills/playwright-desktop-hybrid/examples

# 运行所有示例
python demo.py all

# 运行单个示例
python demo.py basic      # 基础控制
python demo.py hybrid     # 浏览器+桌面
python demo.py download   # 下载测试
python demo.py notepad    # 记事本自动化
python demo.py drag       # 拖拽演示
```

## 配置说明

### VNC 服务器配置

**Docker 环境变量:**
- `VNC_PW` - VNC 密码
- `VNC_RESOLUTION` - 分辨率 (默认 1280x800)
- `DISPLAY` - 显示编号 (默认 :0)

**端口映射:**
- `5900` - VNC 协议端口
- `6080` - noVNC WebSocket 端口

### 浏览器配置

```python
ctrl = PlaywrightVNCController(
    browser_type="chromium",  # 或 firefox, webkit
    headless=False,           # True = 无头模式
    viewport={
        "width": 1920,        # 浏览器窗口宽度
        "height": 1080        # 浏览器窗口高度
    }
)
```

## 故障排除

### VNC 连接失败

```python
# 检查 VNC 服务器是否运行
curl http://localhost:6080

# 检查端口
netstat -an | findstr 6080
```

### noVNC 不显示

1. 确保 WebSocket 端口正确
2. 检查浏览器控制台错误
3. 尝试刷新页面

### 坐标不准确

VNC 画面可能有缩放，获取实际坐标：

```python
info = await ctrl.vnc.get_canvas_info()
print(f"缩放比例: {info['scaleX']}, {info['scaleY']}")
```

## 对比方案

| 方案 | 优点 | 缺点 | 适用场景 |
|------|------|------|----------|
| **Playwright+VNC** | 纯浏览器、可视化、隔离 | 需要 VNC 服务器 | Web+桌面混合测试 |
| **Playwright+pywinauto** | 直接控制、无中间层 | 仅 Windows、需本机运行 | 纯 Windows 自动化 |
| **纯 Playwright** | 标准、稳定 | 无法控制桌面 | 纯 Web 测试 |
| **纯 pywinauto** | 功能完整 | 无浏览器能力 | 纯桌面自动化 |

## 总结

**Playwright + VNC 方案** 让你：

1. 用一套 API 同时控制浏览器和桌面
2. 所有操作通过浏览器完成，环境隔离
3. 可视化调试，实时看到操作过程
4. 跨平台（任何能运行 Docker 的地方都能运行）

对外只暴露 Playwright 接口，所有桌面控制都封装在浏览器内！
