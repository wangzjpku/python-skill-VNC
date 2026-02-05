# Playwright VNC 混合自动化 - 完整文档

## 目录

1. [项目介绍](#项目介绍)
2. [架构说明](#架构说明)
3. [安装指南](#安装指南)
4. [快速开始](#快速开始)
5. [API 参考](#api-参考)
6. [使用示例](#使用示例)
7. [故障排除](#故障排除)
8. [最佳实践](#最佳实践)
9. [注意事项](#注意事项)
10. [更新日志](#更新日志)

---

## 项目介绍

**Playwright VNC 混合自动化** 是一个通过 Playwright 控制浏览器内 VNC 客户端来实现桌面自动化的解决方案。它允许你在同一套代码中同时控制 Web 页面和桌面应用程序。

### 核心特性

- 🎭 **统一 API**: 使用 Playwright 同时控制浏览器和桌面
- 🖥️ **可视化操作**: 实时看到 VNC 桌面操作过程
- 🔒 **环境隔离**: 桌面控制运行在浏览器沙箱内
- 🐳 **跨平台**: 支持任何能运行 Docker 的平台
- 📸 **自动截图**: 内置截图功能记录操作过程
- 🔄 **混合工作流**: Web 操作和桌面操作无缝切换

---

## 架构说明

### 系统架构

```
┌─────────────────────────────────────────────────────────────┐
│                        你的 Python 脚本                        │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│                    Playwright API                            │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────────┐  │
│  │   VNC 控制    │  │  页面控制     │  │   浏览器管理      │  │
│  └──────┬───────┘  └──────┬───────┘  └────────┬─────────┘  │
└─────────┼─────────────────┼──────────────────┼────────────┘
          │                 │                  │
          ▼                 ▼                  ▼
┌─────────────────────────────────────────────────────────────┐
│                      Chromium 浏览器                         │
│  ┌─────────────────────────┐  ┌──────────────────────────┐ │
│  │      Tab 1: noVNC        │  │      Tab 2: Web Page      │ │
│  │  ┌───────────────────┐  │  │  ┌───────────────────┐   │ │
│  │  │   noVNC Client    │  │  │  │   Google.com      │   │ │
│  │  │  (WebSocket)      │  │  │  │   (Playwright)    │   │ │
│  │  └─────────┬─────────┘  │  │  └───────────────────┘   │ │
│  └────────────┼────────────┘  └──────────────────────────┘ │
└───────────────┼────────────────────────────────────────────┘
                │
                ▼ WebSocket
┌─────────────────────────────────────────────────────────────┐
│                     VNC Server                               │
│                   (localhost:5900)                           │
└───────────────┬─────────────────────────────────────────────┘
                │
                ▼
┌─────────────────────────────────────────────────────────────┐
│                   桌面操作系统                                │
│        (Windows / Linux / macOS with VNC Server)            │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐         │
│  │   Foxmail   │  │    KiCad    │  │   Notepad   │         │
│  └─────────────┘  └─────────────┘  └─────────────┘         │
└─────────────────────────────────────────────────────────────┘
```

### 工作流程

1. **初始化**: Playwright 启动浏览器，打开 noVNC 页面
2. **连接**: noVNC 通过 WebSocket 连接到 VNC 服务器
3. **注入**: 向页面注入 JavaScript 控制器，暴露 VNC API
4. **控制**: Python 代码通过 `page.evaluate()` 调用 VNC 操作
5. **执行**: VNC 服务器将操作转发到桌面应用程序

---

## 安装指南

### 系统要求

- Python 3.8+
- Windows 10/11 / Linux / macOS
- Docker (推荐用于 VNC 服务器)
- 网络连接

### 步骤 1: 安装 Python 依赖

```bash
pip install playwright
playwright install chromium
```

### 步骤 2: 启动 VNC 服务器

#### 方式 A: Docker (推荐)

```bash
# 创建并启动 VNC 容器
docker run -d --name vnc-server \
    -p 5900:5900 \
    -p 6080:6080 \
    -e VNC_PW=password \
    -e VNC_RESOLUTION=1280x800 \
    --rm \
    theasp/novnc:latest
```

参数说明：
- `-p 5900:5900`: VNC 协议端口
- `-p 6080:6080`: noVNC WebSocket 端口
- `-e VNC_PW=password`: VNC 密码
- `-e VNC_RESOLUTION=1280x800`: 桌面分辨率
- `--rm`: 容器停止后自动删除

#### 方式 B: Windows TightVNC

1. 下载并安装 TightVNC: https://www.tightvnc.com/
2. 启动 TightVNC Server
3. 配置密码和端口 5900
4. 启动 noVNC (需要单独安装 Node.js 版本)

#### 方式 C: 手动安装 noVNC

```bash
# 1. 安装 VNC 服务器 (如 TigerVNC)
sudo apt-get install tigervnc-standalone-server

# 2. 启动 VNC 服务器
vncserver :0 -geometry 1280x800 -depth 24

# 3. 安装 noVNC
git clone https://github.com/novnc/noVNC.git
cd noVNC

# 4. 启动 noVNC
./utils/novnc_proxy --vnc localhost:5900 --listen 6080
```

### 步骤 3: 验证安装

```bash
# 测试 VNC 连接
curl http://localhost:6080/vnc.html

# 运行测试脚本
python test_full.py
```

---

## 快速开始

### 最小可运行示例

```python
#!/usr/bin/env python3
import asyncio
from playwright_vnc_controller import PlaywrightVNCController, VNCConfig

async def main():
    # 配置 VNC 连接
    config = VNCConfig(
        host="localhost",
        port=5900,
        websocket_port=6080,
        password="password"
    )
    
    # 启动控制器
    async with PlaywrightVNCController(
        vnc_config=config,
        headless=False  # 设为 True 可无头运行
    ) as ctrl:
        
        # 操作 VNC 桌面
        await ctrl.vnc_click(100, 100)
        await ctrl.vnc_type("Hello World")
        await ctrl.vnc_hotkey("ctrl", "alt", "t")  # 打开终端
        
        # 截图保存
        await ctrl.vnc_screenshot("desktop.png")
        
        # 同时操作网页
        page = await ctrl.new_page("web")
        await page.goto("https://example.com")
        await page.screenshot(path="web.png")

# 运行
asyncio.run(main())
```

### 运行测试

```bash
# 基础测试
python test_full.py

# KiCad 自动化
python examples/test_kicad.py

# Foxmail 自动化
python examples/test_foxmail.py
```

---

## API 参考

### VNCConfig 类

配置 VNC 连接参数。

```python
class VNCConfig:
    host: str = "localhost"          # VNC 服务器地址
    port: int = 5900                 # VNC 协议端口
    password: str = ""               # VNC 密码
    websocket_port: int = 6080       # noVNC WebSocket 端口
    novnc_path: str = "/vnc.html"    # noVNC 页面路径
    scale: float = 1.0               # 显示缩放
```

### PlaywrightVNCController 类

主控制器类，提供 VNC 和浏览器控制能力。

#### 构造函数

```python
PlaywrightVNCController(
    vnc_config: VNCConfig = None,     # VNC 配置
    browser_type: str = "chromium",   # 浏览器类型
    headless: bool = False,           # 无头模式
    viewport: Dict = None             # 视口大小
)
```

#### VNC 操作方法

##### 鼠标操作

```python
# 点击指定坐标
await ctrl.vnc_click(x: int, y: int)

# 双击
await ctrl.vnc_double_click(x: int, y: int)

# 右键点击
await ctrl.vnc_right_click(x: int, y: int)

# 拖拽
await ctrl.vnc_drag(x1: int, y1: int, x2: int, y2: int)
```

##### 键盘操作

```python
# 输入文本
await ctrl.vnc_type(text: str)

# 按单个键
await ctrl.vnc_press_key(key: str)

# 组合键 (支持: ctrl, alt, shift, win, enter, esc, tab 等)
await ctrl.vnc_hotkey("ctrl", "c")
await ctrl.vnc_hotkey("win", "r")
await ctrl.vnc_hotkey("ctrl", "alt", "t")
```

##### 其他操作

```python
# 截图
await ctrl.vnc_screenshot(path: str = None) -> Optional[bytes]

# 等待
await ctrl.vnc_wait(ms: int)

# 切换回 VNC 页面
await ctrl.switch_to_vnc()
```

#### 浏览器页面管理

```python
# 创建新页面
page = await ctrl.new_page(name: Optional[str] = None) -> Page

# 获取页面
page = ctrl.get_page(name: str = "vnc") -> Optional[Page]

# 属性访问
vnc_page = ctrl.vnc_page           # VNC 页面对象
context = ctrl.browser_context     # 浏览器上下文
```

### Playwright Page API

获取 Page 对象后，可使用完整的 Playwright API：

```python
page = await ctrl.new_page("google")

# 导航
await page.goto("https://google.com")
await page.go_back()
await page.reload()

# 点击和输入
await page.click("#button-id")
await page.fill("#input-id", "text")
await page.type("#search", "query")

# 等待
await page.wait_for_selector(".element")
await page.wait_for_timeout(1000)

# 截图
await page.screenshot(path="page.png")

# 获取内容
title = await page.title()
url = page.url
content = await page.content()
```

---

## 使用示例

### 示例 1: 记事本自动化

```python
async with PlaywrightVNCController() as ctrl:
    # 打开记事本
    await ctrl.vnc_hotkey("win", "r")
    await ctrl.vnc_type("notepad")
    await ctrl.vnc_hotkey("return")
    await ctrl.vnc_wait(2000)
    
    # 输入内容
    await ctrl.vnc_type("Hello from Playwright + VNC!")
    await ctrl.vnc_wait(500)
    
    # 保存文件
    await ctrl.vnc_hotkey("ctrl", "s")
    await ctrl.vnc_wait(1000)
    await ctrl.vnc_type("test.txt")
    await ctrl.vnc_hotkey("return")
```

### 示例 2: KiCad 自动化

```python
async with PlaywrightVNCController() as ctrl:
    # 打开 KiCad
    await ctrl.vnc_hotkey("win", "r")
    await ctrl.vnc_type("kicad")
    await ctrl.vnc_hotkey("return")
    await ctrl.vnc_wait(8000)  # 等待启动
    
    # 创建新项目
    await ctrl.vnc_click(200, 150)  # 点击 New Project
    await ctrl.vnc_type("my_project")
    await ctrl.vnc_hotkey("return")
    await ctrl.vnc_wait(3000)
    
    # 截图
    await ctrl.vnc_screenshot("kicad_project.png")
```

### 示例 3: 混合工作流 (Web + 桌面)

```python
async with PlaywrightVNCController() as ctrl:
    # 1. 操作桌面 - 下载文件
    await ctrl.vnc_hotkey("win", "r")
    await ctrl.vnc_type("chrome")
    await ctrl.vnc_hotkey("return")
    
    # 2. 同时操作网页
    page = await ctrl.new_page("test")
    await page.goto("https://example.com/download")
    await page.click("#download-btn")
    
    # 3. 回到 VNC 处理下载对话框
    await ctrl.switch_to_vnc()
    await ctrl.vnc_wait(2000)
    await ctrl.vnc_click(800, 600)  # 点击保存
    await ctrl.vnc_type("downloaded_file.pdf")
    await ctrl.vnc_hotkey("return")
```

### 示例 4: 批量操作

```python
async with PlaywrightVNCController() as ctrl:
    # 批量点击
    positions = [(100, 100), (200, 100), (300, 100)]
    for x, y in positions:
        await ctrl.vnc_click(x, y)
        await ctrl.vnc_wait(500)
    
    # 批量输入
    texts = ["First", "Second", "Third"]
    for text in texts:
        await ctrl.vnc_type(text)
        await ctrl.vnc_hotkey("tab")
```

---

## 故障排除

### 常见问题

#### 1. VNC 连接失败

**症状**: 
```
VNC server not found on localhost:6080
```

**解决方案**:
```bash
# 检查 VNC 容器是否运行
docker ps | grep vnc-server

# 如果没有运行，启动它
docker run -d --name vnc-server \
    -p 5900:5900 -p 6080:6080 \
    -e VNC_PW=password \
    theasp/novnc:latest

# 检查端口
netstat -an | grep 6080
curl http://localhost:6080/vnc.html
```

#### 2. Playwright 浏览器未启动

**症状**:
```
Executable doesn't exist at .../chrome
```

**解决方案**:
```bash
# 安装浏览器
playwright install chromium

# 如果下载慢，使用镜像
PLAYWRIGHT_DOWNLOAD_HOST=https://npmmirror.com/mirrors/playwright \
    playwright install chromium
```

#### 3. 截图失败或画面空白

**症状**: 截图显示空白或部分缺失

**解决方案**:
```python
# 增加等待时间
await ctrl.vnc_wait(3000)

# 检查 VNC 是否已连接
info = await ctrl.vnc.get_canvas_info()
print(info)  # 应该显示画布尺寸

# 手动刷新页面
await ctrl.vnc_page.reload()
```

#### 4. 坐标不准确

**症状**: 点击位置与预期不符

**解决方案**:
```python
# 获取实际画布信息
info = await ctrl.vnc.get_canvas_info()
if info:
    scale_x = info['scaleX']
    scale_y = info['scaleY']
    print(f"Scale: {scale_x}, {scale_y}")
    
    # 根据缩放调整坐标
    await ctrl.vnc_click(int(100 * scale_x), int(100 * scale_y))
```

#### 5. 中文输入乱码

**症状**: 输入中文显示为乱码

**解决方案**:
```python
# 使用英文代替中文
# 或者确保 VNC 服务器支持中文
# Docker 方式启动时添加环境变量
docker run -e LANG=zh_CN.UTF-8 -e LC_ALL=zh_CN.UTF-8 ...
```

### 调试技巧

#### 启用详细日志

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

#### 手动查看 VNC

```python
# 暂停脚本，手动查看
await ctrl.vnc_wait(30000)  # 等待 30 秒
```

#### 检查页面元素

```python
# 在浏览器中打开开发者工具
await ctrl.vnc_page.keyboard.press("F12")
```

---

## 最佳实践

### 1. 等待策略

```python
# 不好: 固定等待
await ctrl.vnc_wait(5000)

# 好: 条件等待
for _ in range(10):
    # 尝试查找元素或条件
    await ctrl.vnc_wait(500)
    # 检查条件是否满足
```

### 2. 错误处理

```python
import asyncio

async def safe_click(ctrl, x, y, retries=3):
    for i in range(retries):
        try:
            await ctrl.vnc_click(x, y)
            return True
        except Exception as e:
            print(f"Click failed (attempt {i+1}): {e}")
            await ctrl.vnc_wait(1000)
    return False
```

### 3. 资源管理

```python
# 使用上下文管理器确保资源释放
async with PlaywrightVNCController() as ctrl:
    # 你的代码
    pass  # 自动清理

# 或者手动管理
try:
    ctrl = await PlaywrightVNCController().start()
    # 你的代码
finally:
    await ctrl.stop()
```

### 4. 截图记录

```python
async def step(ctrl, name, action):
    print(f"[STEP] {name}")
    try:
        await action()
        await ctrl.vnc_screenshot(f"success_{name}.png")
    except Exception as e:
        await ctrl.vnc_screenshot(f"error_{name}.png")
        raise

# 使用
await step(ctrl, "open_notepad", lambda: ctrl.vnc_hotkey("win", "r"))
```

### 5. 配置管理

```python
import json
from pathlib import Path

class Config:
    def __init__(self, file_path="config.json"):
        self.data = json.loads(Path(file_path).read_text())
    
    def get_vnc_config(self):
        return VNCConfig(**self.data["vnc"])
    
    def get_browser_config(self):
        return self.data["browser"]

# 使用
config = Config()
async with PlaywrightVNCController(
    vnc_config=config.get_vnc_config()
) as ctrl:
    pass
```

---

## 注意事项

### 安全警告

⚠️ **不要在生产环境使用简单密码**
```bash
# 不好
-e VNC_PW=password

# 好: 使用复杂密码
-e VNC_PW=$(openssl rand -base64 32)
```

⚠️ **不要暴露 VNC 端口到公网**
```bash
# 危险: 暴露到公网
docker run -p 0.0.0.0:5900:5900 ...

# 安全: 仅本地访问
docker run -p 127.0.0.1:5900:5900 ...
```

### 性能注意事项

1. **网络延迟**: VNC 操作受网络影响，增加适当等待
2. **分辨率**: 高分辨率会降低性能，建议使用 1280x800
3. **浏览器资源**: 无头模式可节省资源
4. **截图频率**: 频繁截图会影响性能

### 兼容性说明

| 操作系统 | VNC 服务器 | 浏览器 | 状态 |
|---------|-----------|--------|------|
| Windows 10/11 | TightVNC, RealVNC | Chromium | ✅ 测试通过 |
| Ubuntu 20.04/22.04 | TigerVNC, x11vnc | Chromium | ✅ 测试通过 |
| macOS | 内置屏幕共享 | Chromium | ⚠️ 未测试 |
| CentOS 8 | TigerVNC | Chromium | ⚠️ 未测试 |

### 已知限制

1. **文件下载**: 浏览器内 VNC 无法直接访问宿主机文件系统
2. **音频**: 不支持音频传输
3. **3D 加速**: 部分 3D 应用可能显示异常
4. **剪贴板**: 需要额外配置才能共享剪贴板

---

## 更新日志

### v1.0.0 (2024-02-05)

- ✅ 初始版本发布
- ✅ Playwright + VNC 混合控制
- ✅ 支持鼠标点击、拖拽、键盘输入
- ✅ 支持组合键（Ctrl+C, Win+R 等）
- ✅ 截图功能
- ✅ 多页面管理
- ✅ KiCad 自动化示例
- ✅ Foxmail 自动化示例
- ✅ 完整文档

### 计划功能

- [ ] 图像识别定位（基于 OpenCV）
- [ ] OCR 文字识别
- [ ] 录屏功能
- [ ] 并行执行多个 VNC 会话
- [ ] 支持 RDP 协议
- [ ] Web 界面管理

---

## 贡献指南

欢迎提交 Issue 和 PR！

### 提交 Issue

- 描述问题现象
- 提供复现步骤
- 附上错误日志
- 说明环境信息（OS, Python 版本等）

### 提交 PR

1. Fork 仓库
2. 创建特性分支
3. 提交更改
4. 确保测试通过
5. 提交 PR

---

## 许可证

MIT License

---

## 联系方式

- GitHub: https://github.com/wangzjpku/python-skill-VNC
- Issues: https://github.com/wangzjpku/python-skill-VNC/issues

---

**感谢使用 Playwright VNC 混合自动化！**
