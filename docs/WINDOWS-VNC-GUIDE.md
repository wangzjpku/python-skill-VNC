# Windows VNC + Playwright GUI 自动化方案

无需 Docker/WSL，在 Windows 本机实现 Claude Code → 浏览器 → VNC → Windows GUI 的完整自动化链路。

---

## 架构图

```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│ Claude Code │────▶│  Playwright │────▶│   noVNC     │────▶│   KiCad     │
│             │     │  (浏览器)    │     │  (Web VNC)  │     │  (Windows)  │
└─────────────┘     └─────────────┘     └─────────────┘     └─────────────┘
                                              │
                                              ▼
                                        ┌─────────────┐
                                        │  Websockify │
                                        │(WS→TCP转换)  │
                                        └─────────────┘
                                              │
                                              ▼
                                        ┌─────────────┐
                                        │ TightVNC    │
                                        │  Server     │
                                        └─────────────┘
```

---

## 安装步骤

### 第 1 步：安装 TightVNC Server

1. 访问 https://www.tightvnc.com/download.php
2. 下载 **TightVNC for Windows (64-bit)**
3. 运行安装程序，选择 **Custom** 安装：
   - 勾选 **TightVNC Server**
   - 可选：勾选 **TightVNC Viewer** (用于调试)
4. 安装过程中设置密码：`123456`
5. 端口保持默认：`5900`

### 第 2 步：运行安装脚本

双击运行 `setup-windows-vnc.bat`，它会自动：
- 下载 noVNC (Web VNC 客户端)
- 下载 websockify (WebSocket 代理)
- 创建启动脚本

### 第 3 步：启动环境

1. **启动 TightVNC Server**
   - 开始菜单 → TightVNC → TightVNC Server
   - 或运行：`"C:\Program Files\TightVNC\tvnserver.exe"`
   - 系统托盘应出现 VNC 图标

2. **启动 noVNC 环境**
   ```batch
   start-windows-vnc-env.bat
   ```
   这会启动：
   - Websockify 代理 (端口 6080 → 5900)
   - 自动打开浏览器访问 noVNC

3. **在浏览器中连接**
   - 浏览器自动打开 `http://localhost:6080/vnc.html`
   - 点击 **Connect** 按钮
   - 输入密码：`123456`
   - 成功后会显示 Windows 桌面

---

## 测试脚本

### 基础 VNC 测试

```batch
python test-vnc-automation.py
```

功能：
- 连接 noVNC
- 截取 VNC 桌面
- 执行鼠标点击操作
- 记录操作结果

### KiCad 自动化测试

```batch
python test-kicad-automation.py
```

功能：
- 打开开始菜单
- 搜索并启动 KiCad
- 操作 KiCad 菜单
- 使用快捷键打开文件

---

## 复现流程

### 场景 1：测试 KiCad PCB 版图

```python
# 伪代码示例
async def test_pcb_layout():
    # 1. 连接 VNC
    controller = KiCadVNCController(page)
    await controller.connect()

    # 2. 打开 KiCad
    await controller.open_application("kicad")

    # 3. 打开 PCB 文件
    await controller.open_file("project.kicad_pcb")

    # 4. 执行操作
    await controller.click_tool("route")  # 点击布线工具
    await controller.click_on_board(100, 100)  # 在板上点击

    # 5. 验证结果
    await controller.screenshot("routing-result.png")

    # 6. 使用 kicad-mcp 检查文件
    # 读取 PCB 文件，验证更改
```

### 场景 2：结合 kicad-mcp

```python
# 结合 kicad-mcp 和 VNC 控制
import kicad_mcp
from vnc_controller import KiCadVNCController

# 1. 使用 kicad-mcp 读取/修改 PCB
pcb_data = kicad_mcp.load_pcb("design.kicad_pcb")
component_list = kicad_mcp.get_components(pcb_data)

# 2. 使用 VNC 在 KiCad 中验证
async with async_playwright() as p:
    browser = await p.chromium.launch()
    page = await browser.new_page()

    controller = KiCadVNCController(page)
    await controller.connect()
    await controller.open_kicad()
    await controller.open_pcb("design.kicad_pcb")

    # 3. 在 VNC 中定位并高亮组件
    for comp in component_list:
        await controller.find_and_highlight(comp['ref'])
        await controller.screenshot(f"comp-{comp['ref']}.png")

    # 4. 对比 kicad-mcp 数据和 VNC 截图
    verify_components(pcb_data, screenshot_folder)
```

---

## 常见问题

### Q: 浏览器显示 "Failed to connect"

**检查清单：**
1. TightVNC Server 是否运行？（看系统托盘图标）
2. Websockify 是否启动？（看命令窗口）
3. 防火墙是否阻止端口 6080/5900？
4. 密码是否正确？（默认 123456）

### Q: 画面卡顿或延迟高

**优化方案：**
- 降低 VNC 色彩深度：TightVNC 设置 → Encoding → Tight (low bandwidth)
- 降低分辨率：TightVNC 设置 → Screen → 1280x720
- 使用本地回环地址：`localhost` 而不是 IP

### Q: 如何录制操作过程

```python
# 使用 Playwright 录制视频
context = await browser.new_context(
    viewport={'width': 1600, 'height': 1000},
    record_video_dir='./videos/'
)
```

### Q: 如何自动化测试多个应用

每个应用创建一个控制器类：

```python
class ApplicationVNCController:
    def __init__(self, page):
        self.page = page
        self.canvas = None

    async def connect(self):
        # 连接 VNC
        pass

    async def launch_app(self, app_name):
        # 通过开始菜单启动应用
        pass

    async def click_menu(self, menu_name):
        # 点击菜单栏
        pass
```

---

## 文件说明

| 文件 | 说明 |
|------|------|
| `setup-windows-vnc.bat` | 安装脚本，下载 noVNC 和 websockify |
| `start-windows-vnc-env.bat` | 启动脚本，一键启动 VNC 环境 |
| `test-vnc-automation.py` | 基础 VNC 自动化测试 |
| `test-kicad-automation.py` | KiCad 专用自动化测试 |
| `WINDOWS-VNC-GUIDE.md` | 本说明文档 |

---

## 进阶：创建自定义控制器

```python
class MyAppController(KiCadVNCController):
    """自定义应用控制器"""

    async def open_project(self, project_path):
        """打开项目文件"""
        await self.press_key('Control+O')
        await asyncio.sleep(1)
        await self.type_text(project_path)
        await asyncio.sleep(0.5)
        await self.press_key('Return')
        await asyncio.sleep(3)

    async def export_pdf(self, output_path):
        """导出 PDF"""
        await self.click_menu('File')
        await self.click_menu('Export')
        await self.click_menu('PDF')
        await asyncio.sleep(1)
        await self.type_text(output_path)
        await self.press_key('Return')
```

---

## 注意事项

1. **安全性**：
   - 本方案仅在本地使用 (`localhost`)
   - 如需远程访问，请配置 VNC 密码和防火墙规则

2. **性能**：
   - VNC 画面传输会占用带宽
   - 建议在本地或局域网使用

3. **兼容性**：
   - 需要 Windows 10/11
   - 需要 Python 3.8+
   - 需要 Chrome/Edge 浏览器

---

## 下一步

1. 运行 `setup-windows-vnc.bat` 安装环境
2. 运行 `start-windows-vnc-env.bat` 启动服务
3. 运行 `python test-vnc-automation.py` 验证
4. 根据需求修改 `test-kicad-automation.py`
5. 集成 kicad-mcp 实现完整测试流程
