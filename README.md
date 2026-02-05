# Playwright + VNC 混合自动化

通过 **Playwright 控制浏览器**，在浏览器中运行 **noVNC 客户端** 来控制桌面程序。

## 架构

```
你的代码
    ↓
Playwright API
    ↓
浏览器 (Chrome/Firefox)
    ├─ 标签1: noVNC 客户端 → WebSocket → VNC 服务器 → 桌面程序
    └─ 标签2: 普通网页 (Google, 测试页面等)
    ↓
对外暴露: 仅 Playwright 接口
```

## 文件结构

```
playwright-desktop-hybrid/
├── SKILL.md                              # 技能文档
├── README.md                             # 本文件
├── test_full.py                          # 完整测试脚本
├── scripts/
│   ├── playwright_vnc_controller.py      # 核心控制器
│   └── start_vnc_env.bat                 # 启动 VNC 环境脚本
└── examples/
    └── simple_example.py                 # 简单示例
```

## 快速开始

### 1. 安装依赖

```bash
pip install playwright
playwright install chromium
```

### 2. 启动 VNC 服务器

**方式 A: Docker (推荐)**
```bash
docker run -d --name vnc-server \
    -p 5900:5900 \
    -p 6080:6080 \
    -e VNC_PW=password \
    -e VNC_RESOLUTION=1280x800 \
    --rm \
    theasp/novnc:latest
```

**方式 B: Windows VNC**
```bash
# 安装 TightVNC Server 并启动
# 确保端口 5900 (VNC) 和 6080 (noVNC WebSocket) 可用
```

### 3. 运行示例

```bash
cd skills/playwright-desktop-hybrid

# 运行简单示例
python examples/simple_example.py

# 运行完整测试
python test_full.py
```

## 核心 API

### 初始化控制器

```python
from playwright_vnc_controller import PlaywrightVNCController, VNCConfig

config = VNCConfig(
    host="localhost",
    port=5900,
    websocket_port=6080,
    password="password"
)

async with PlaywrightVNCController(
    vnc_config=config,
    headless=False  # False = 可见浏览器窗口
) as ctrl:
    # 你的代码
```

### VNC 桌面控制

```python
# 基本操作
await ctrl.vnc_click(100, 200)           # 点击坐标
await ctrl.vnc_double_click(100, 200)    # 双击
await ctrl.vnc_right_click(100, 200)     # 右键
await ctrl.vnc_drag(100, 100, 200, 200)  # 拖拽

# 键盘输入
await ctrl.vnc_type("Hello World")       # 输入文本
await ctrl.vnc_press_key("return")       # 按单个键
await ctrl.vnc_hotkey("ctrl", "c")       # 组合键
await ctrl.vnc_hotkey("win", "r")        # Win+R

# 截图
await ctrl.vnc_screenshot("desktop.png")

# 等待
await ctrl.vnc_wait(1000)  # 毫秒
```

### 浏览器页面控制

```python
# 创建新页面
page = await ctrl.new_page("google")

# 使用 Playwright API
await page.goto("https://google.com")
await page.click("#search-button")
await page.fill("#search-box", "query")
await page.screenshot(path="web.png")

# 切换回 VNC 页面
await ctrl.switch_to_vnc()
```

## 完整示例

```python
import asyncio
from playwright_vnc_controller import PlaywrightVNCController, VNCConfig

async def main():
    config = VNCConfig(
        host="localhost",
        port=5900,
        websocket_port=6080,
        password="password"
    )
    
    async with PlaywrightVNCController(vnc_config=config, headless=False) as ctrl:
        # 1. 操作 VNC 桌面 - 打开记事本
        await ctrl.vnc_hotkey("win", "r")
        await ctrl.vnc_type("notepad")
        await ctrl.vnc_hotkey("return")
        await ctrl.vnc_wait(1500)
        
        await ctrl.vnc_type("Hello from Playwright + VNC!")
        await ctrl.vnc_screenshot("notepad.png")
        
        # 2. 同时操作网页
        page = await ctrl.new_page("web")
        await page.goto("https://example.com")
        await page.screenshot(path="web.png")
        
        # 3. 切回 VNC 关闭记事本
        await ctrl.switch_to_vnc()
        await ctrl.vnc_hotkey("alt", "f4")

asyncio.run(main())
```

## 运行测试

```bash
# 检查 VNC 是否可用并运行完整测试
python test_full.py
```

测试将：
1. 检查 VNC 服务器连接
2. 启动 Playwright + VNC 控制器
3. 在 VNC 中操作桌面（点击、输入、打开记事本）
4. 同时操作普通网页
5. 生成截图验证

## 配置说明

### VNCConfig 参数

| 参数 | 说明 | 默认值 |
|------|------|--------|
| `host` | VNC 服务器地址 | `localhost` |
| `port` | VNC 协议端口 | `5900` |
| `websocket_port` | noVNC WebSocket 端口 | `6080` |
| `password` | VNC 密码 | `""` |
| `scale` | 显示缩放 | `1.0` |

### PlaywrightVNCController 参数

| 参数 | 说明 | 默认值 |
|------|------|--------|
| `vnc_config` | VNC 配置对象 | `VNCConfig()` |
| `browser_type` | 浏览器类型 | `"chromium"` |
| `headless` | 无头模式 | `False` |
| `viewport` | 浏览器视口 | `{"width": 1400, "height": 900}` |

## 故障排除

### VNC 连接失败

```bash
# 检查端口
netstat -an | findstr 6080

# 手动访问 noVNC
open http://localhost:6080/vnc.html
```

### 浏览器未启动

```bash
# 安装 Playwright 浏览器
playwright install chromium
```

### 截图失败

- 确保 VNC 已连接（看浏览器中的画面）
- 检查画布元素是否存在

## 工作原理

1. **Playwright** 启动浏览器并打开 noVNC 页面
2. **noVNC** 通过 WebSocket 连接到 VNC 服务器
3. **JavaScript 注入** - 向页面注入控制器脚本，暴露 VNC 操作接口
4. **双向通信** - Playwright 通过 `page.evaluate()` 调用 VNC 操作
5. **统一控制** - 可以在同一脚本中交替控制浏览器标签页和 VNC 桌面

## 优势

- 🌐 **纯浏览器方案** - 无需本地安装 pywinauto
- 🔒 **环境隔离** - 桌面控制运行在浏览器沙箱内
- 👁️ **可视化** - 实时看到操作过程
- 🔄 **混合操作** - 同时控制 Web 和桌面
- 🐳 **跨平台** - 任何支持 Docker 的平台都能运行

## 许可证

MIT License
