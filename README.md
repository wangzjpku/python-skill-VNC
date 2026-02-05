# Playwright VNC 混合自动化

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Playwright](https://img.shields.io/badge/playwright-1.40+-green.svg)](https://playwright.dev/python/)

[English](#english) | [中文](#中文)

---

## 中文

**python-skill-VNC** 是一个通过 Playwright 控制浏览器内的 VNC 客户端，从而实现同时操控 Web 页面、内嵌桌面应用程序和其他 GUI 程序的 Python 库，组成一个 Skill。其核心原理是：Playwright 启动浏览器并加载 VNC 网页界面，通过 JavaScript 注入的方式模拟鼠标点击、键盘输入等操作，这些操作经由 WebSocket 转发到 VNC 服务器，最终控制真实的桌面程序。典型应用场景包括：在浏览器一个标签页操作 VNC 桌面（如打开记事本、运行 KiCad），同时在另一个标签页访问网页，实现"一套 API 同时控制浏览器和桌面"的混合自动化需求。

### 🎯 核心特性

- 🎭 **统一 API**: 同时控制浏览器和桌面应用程序
- 🖥️ **可视化**: 实时看到 VNC 桌面操作过程
- 🔒 **安全隔离**: 桌面控制运行在浏览器沙箱内
- 🐳 **跨平台**: 支持 Windows、Linux、macOS
- 📸 **自动记录**: 内置截图功能
- ⚡ **易用**: 简洁的 Python API

### 🚀 快速开始

#### 1. 安装

```bash
pip install playwright
playwright install chromium
```

#### 2. 启动 VNC

```bash
docker run -d --name vnc-server \
    -p 5900:5900 -p 6080:6080 \
    -e VNC_PW=password \
    theasp/novnc:latest
```

#### 3. 运行示例

```bash
git clone https://github.com/wangzjpku/python-skill-VNC.git
cd python-skill-VNC
python examples/simple_example.py
```

### 📖 完整文档

- [完整指南](docs/COMPLETE_GUIDE.md) - 详细的使用说明和 API 参考
- [故障排除](docs/TROUBLESHOOTING.md) - 常见问题和解决方案
- [最佳实践](docs/BEST_PRACTICES.md) - 推荐的编码模式
- [注意事项](docs/CAVEATS.md) - 安全警告和已知限制

### 💡 使用示例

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

    async with PlaywrightVNCController(vnc_config=config) as ctrl:
        # 操作桌面
        await ctrl.vnc_hotkey("win", "r")
        await ctrl.vnc_type("notepad")
        await ctrl.vnc_hotkey("return")
        await ctrl.vnc_type("Hello World!")

        # 同时操作网页
        page = await ctrl.new_page("web")
        await page.goto("https://example.com")

        # 截图
        await ctrl.vnc_screenshot("desktop.png")

asyncio.run(main())
```

### 📂 项目结构

```
python-skill-VNC/
├── README.md                          # 本文件
├── SKILL.md                           # 技能定义
├── docs/                              # 文档目录
│   ├── COMPLETE_GUIDE.md             # 完整指南
│   ├── TROUBLESHOOTING.md            # 故障排除
│   ├── BEST_PRACTICES.md             # 最佳实践
│   └── CAVEATS.md                    # 注意事项
├── scripts/                           # 核心代码
│   ├── playwright_vnc_controller.py  # 主控制器
│   └── start_vnc_env.bat             # 启动脚本
├── examples/                          # 示例代码
│   ├── simple_example.py             # 简单示例
│   ├── test_kicad.py                 # KiCad 自动化
│   └── test_foxmail.py               # Foxmail 自动化
└── test_full.py                       # 完整测试
```

### 🔗 相关链接

- [完整文档](docs/COMPLETE_GUIDE.md)
- [API 参考](docs/COMPLETE_GUIDE.md#api-参考)
- [示例代码](examples/)
- [问题反馈](../../issues)

---

## English

**python-skill-VNC** is a Python library that controls VNC client within the browser through Playwright, enabling simultaneous operation of Web pages, embedded desktop applications, and other GUI programs, forming a Skill. Its core principle is: Playwright launches the browser and loads the VNC web interface, using JavaScript injection to simulate mouse clicks, keyboard inputs, and other operations. These operations are forwarded via WebSocket to the VNC server, ultimately controlling real desktop programs. Typical use cases include: operating VNC desktop in one browser tab (like opening Notepad, running KiCad), while accessing web pages in another tab, achieving "one API to simultaneously control browser and desktop" hybrid automation.

### 🎯 Key Features

- 🎭 **Unified API**: Control both browser and desktop applications
- 🖥️ **Visual**: See VNC desktop operations in real-time
- 🔒 **Isolated**: Desktop control runs in browser sandbox
- 🐳 **Cross-platform**: Windows, Linux, macOS support
- 📸 **Auto-recording**: Built-in screenshot functionality
- ⚡ **Easy to use**: Simple Python API

### 🚀 Quick Start

#### 1. Install

```bash
pip install playwright
playwright install chromium
```

#### 2. Start VNC

```bash
docker run -d --name vnc-server \
    -p 5900:5900 -p 6080:6080 \
    -e VNC_PW=password \
    theasp/novnc:latest
```

#### 3. Run Example

```bash
git clone https://github.com/wangzjpku/python-skill-VNC.git
cd python-skill-VNC
python examples/simple_example.py
```

### 📖 Documentation

- [Complete Guide](docs/COMPLETE_GUIDE.md) - Detailed usage and API reference
- [Troubleshooting](docs/TROUBLESHOOTING.md) - Common issues and solutions
- [Best Practices](docs/BEST_PRACTICES.md) - Recommended coding patterns
- [Caveats](docs/CAVEATS.md) - Security warnings and known limitations

### 💡 Usage Example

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

    async with PlaywrightVNCController(vnc_config=config) as ctrl:
        # Control desktop
        await ctrl.vnc_hotkey("win", "r")
        await ctrl.vnc_type("notepad")
        await ctrl.vnc_hotkey("return")
        await ctrl.vnc_type("Hello World!")

        # Control web page simultaneously
        page = await ctrl.new_page("web")
        await page.goto("https://example.com")

        # Screenshot
        await ctrl.vnc_screenshot("desktop.png")

asyncio.run(main())
```

### 📂 Project Structure

```
python-skill-VNC/
├── README.md                          # This file
├── SKILL.md                           # Skill definition
├── docs/                              # Documentation
│   ├── COMPLETE_GUIDE.md             # Complete guide
│   ├── TROUBLESHOOTING.md            # Troubleshooting
│   ├── BEST_PRACTICES.md             # Best practices
│   └── CAVEATS.md                    # Caveats and warnings
├── scripts/                           # Core code
│   ├── playwright_vnc_controller.py  # Main controller
│   └── start_vnc_env.bat             # Startup script
├── examples/                          # Examples
│   ├── simple_example.py             # Simple example
│   ├── test_kicad.py                 # KiCad automation
│   └── test_foxmail.py               # Foxmail automation
└── test_full.py                       # Full test suite
```

### 🔗 Links

- [Complete Documentation](docs/COMPLETE_GUIDE.md)
- [API Reference](docs/COMPLETE_GUIDE.md#api-reference)
- [Example Code](examples/)
- [Issue Tracker](../../issues)

---

## License

MIT License - see [LICENSE](LICENSE) file for details.

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## Acknowledgments

- [Playwright](https://playwright.dev/) - Browser automation library
- [noVNC](https://novnc.com/) - Web-based VNC client
- [TigerVNC](https://tigervnc.org/) - VNC server implementation

---

**Made with ❤️ by OpenSource Community**
