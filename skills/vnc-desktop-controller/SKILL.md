---
name: vnc-desktop-controller
description: 像操作浏览器一样操作 Windows 桌面程序 - 支持元素定位、对话框识别、文本提取、可视化反馈
trigger: 
  - vnc桌面控制
  - 桌面自动化
  - vnc automation
  - 控制桌面
  - vnc controller
  - 浏览器式桌面操作
  - 元素定位
version: 2.0.0
author: Claude Code
---

# VNC 桌面控制器 - 浏览器式桌面自动化

通过 **Playwright + VNC + pywinauto** 实现类似浏览器的桌面自动化体验。

## 核心特点

- 🎮 **浏览器式 API** - 使用熟悉的 `find_element`, `click`, `send_keys` 等方法
- 👁️ **可视化反馈** - 左半窗口实时显示 VNC 桌面操作过程
- 🔍 **元素定位** - 支持 name、class_name、control_type 等多种查找策略
- 📝 **信息提取** - 获取元素属性、文本内容、对话框信息、操作日志
- 🖱️ **智能交互** - 自动识别按钮、菜单、对话框，支持组合键和拖拽
- 📸 **自动截图** - 每个关键步骤自动截图，完整记录操作过程

## 技术架构

```
Python 代码
    ↓
VisualDesktopAutomation (集成层)
    ├─ VNCDesktopController (Playwright + VNC 可视化)
    └─ DesktopDriver (pywinauto 自动化控制)
            ↓
    Windows UI Automation / Win32 API
            ↓
    Windows 桌面应用程序
```

## 快速开始

### 1. 基础使用

```python
import asyncio
from visual_desktop_automation import VisualDesktopAutomation
from desktop_driver import By

async def main():
    # 使用上下文管理器自动管理生命周期
    async with VisualDesktopAutomation() as auto:
        
        # 启动应用（类似 driver.get(url)）
        await auto.get("notepad")
        
        # 查找元素（类似 WebDriver.find_element）
        edit = auto.find_element(By.CLASS_NAME, "Edit")
        
        # 输入文字（类似 WebElement.send_keys）
        await edit.send_keys("Hello World!")
        
        # 点击菜单
        await auto.click_menu("文件", "保存")
        
        # 处理对话框
        await auto.accept_alert()
        
        # 打印操作日志
        auto.print_logs()

asyncio.run(main())
```

### 2. 分屏显示效果

```
┌─────────────────────────────────────────────────────────────┐
│  左半窗口 (VNC 可视化)          │  右半窗口 (代码/日志)      │
│                                 │                            │
│  ┌─────────────────────────┐   │  Starting automation...    │
│  │                         │   │  [GET] Launching notepad   │
│  │    [记事本窗口]          │   │  [FIND] Find Edit element  │
│  │                         │   │  [OK] Element found        │
│  │  Hello World!           │   │  [INPUT] Type text         │
│  │                         │   │  [CLICK] Menu File->Save   │
│  │  [实时显示操作过程]       │   │  [ALERT] Click OK          │
│  │                         │   │  [DONE] Completed!         │
│  └─────────────────────────┘   │                            │
│                                 │                            │
└─────────────────────────────────────────────────────────────┘
```

## 核心 API

### VisualDesktopAutomation 类

#### 导航

| 方法 | 说明 | 示例 |
|------|------|------|
| `get(app_name)` | 启动或连接应用 | `await auto.get("notepad")` |
| `connect(process/title)` | 连接已运行应用 | `auto.connect(title="记事本")` |
| `close()` | 关闭窗口 | `auto.close()` |
| `quit()` | 退出应用 | `auto.quit()` |

#### 元素查找

```python
from desktop_driver import By

# 查找单个元素
elem = auto.find_element(By.NAME, "确定")
elem = auto.find_element(By.CLASS_NAME, "Button")
elem = auto.find_element(By.CONTROL_TYPE, "Edit")
elem = auto.find_element(By.AUTOMATION_ID, "btn_ok")

# 查找多个元素
elems = auto.find_elements(By.CONTROL_TYPE, "Button")
```

**查找策略 (By 类)**:
- `By.NAME` - 元素名称（显示文本）
- `By.CLASS_NAME` - 类名
- `By.CONTROL_TYPE` - 控件类型（Button, Edit, Text 等）
- `By.AUTOMATION_ID` - 自动化 ID
- `By.TEXT` - 文本内容
- `By.TITLE` - 窗口标题

#### 元素操作

```python
# 点击
await elem.click()
await elem.double_click()
await elem.right_click()

# 输入
await elem.send_keys("text")
elem.clear()
elem.submit()

# 拖拽
await auto.vnc.drag(x1, y1, x2, y2)

# 组合键
await auto.vnc.hotkey("ctrl", "s")
```

#### 等待机制

```python
# 等待元素出现
elem = await auto.wait_for_element(By.NAME, "保存", timeout=10)

# 等待对话框
dialog = await auto.wait_for_dialog(title_contains="确认", timeout=5)

# 等待元素消失
await auto.wait_for_element_to_disappear(By.NAME, "加载中")
```

#### 对话框处理

```python
# 等待并获取对话框
dialog = await auto.wait_for_dialog()

# 获取对话框文本
text = await auto.get_alert_text()

# 点击确定/是
await auto.accept_alert()

# 点击取消/否
await auto.dismiss_alert()

# 智能处理（自动查找按钮）
await auto.smart_click("确定", By.NAME)
```

#### 菜单操作

```python
# 点击菜单路径
await auto.click_menu("文件", "打开")
await auto.click_menu("编辑", "复制")
await auto.click_menu("查看", "工具栏", "标准")
```

#### 属性获取

```python
# 窗口属性
title = auto.title
handle = auto.current_window_handle
control_tree = auto.page_source

# 元素属性
elem.text           # 元素文本
elem.name           # 元素名称
elem.tag_name       # 控件类型
elem.location       # 位置和大小 (ElementRect)
elem.size           # 大小 (width, height)
elem.is_enabled     # 是否可用
elem.is_displayed   # 是否可见

# 元素矩形信息
rect = elem.location
x, y = rect.center      # 中心点
x, y = rect.top_left    # 左上角
```

#### 日志和信息

```python
# 获取操作日志
logs = auto.get_logs("all")          # 所有日志
logs = auto.get_logs("error")        # 错误日志
logs = auto.get_logs("action")       # 操作日志

# 打印日志
auto.print_logs()

# 手动截图
await auto.vnc.screenshot("step_name")
```

## 完整示例

### 示例 1: 记事本完整操作

```python
async with VisualDesktopAutomation() as auto:
    # 启动记事本
    await auto.get("notepad")
    
    # 获取窗口信息
    print(f"标题: {auto.title}")
    
    # 查找编辑区域
    edit = auto.find_element(By.CLASS_NAME, "Edit")
    print(f"编辑框位置: {edit.location}")
    
    # 输入文字
    await edit.send_keys("Hello, World!")
    
    # 点击菜单
    await auto.click_menu("文件", "另存为")
    
    # 等待对话框
    dialog = await auto.wait_for_dialog()
    if dialog:
        # 输入文件名
        filename = auto.find_element(By.CLASS_NAME, "Edit")
        await filename.send_keys("test.txt")
        
        # 点击保存
        await auto.accept_alert()
    
    # 打印所有操作
    auto.print_logs()
```

### 示例 2: 处理确认对话框

```python
async with VisualDesktopAutomation() as auto:
    await auto.get("notepad")
    
    # 输入内容
    edit = auto.find_element(By.CLASS_NAME, "Edit")
    await edit.send_keys("未保存的内容")
    
    # 直接关闭窗口（会触发确认对话框）
    await auto.vnc.hotkey("alt", "f4")
    
    # 等待并处理对话框
    dialog = await auto.wait_for_dialog()
    if dialog:
        text = await auto.get_alert_text()
        print(f"对话框提示: {text}")
        
        # 点击"不保存"
        await auto.dismiss_alert()
```

### 示例 3: 表单填写

```python
async with VisualDesktopAutomation() as auto:
    await auto.get("your_app.exe")
    
    # 填写表单
    await auto.fill_form({
        "用户名": "admin",
        "密码": "123456",
        "邮箱": "admin@example.com"
    })
    
    # 点击提交
    submit_btn = auto.find_element(By.NAME, "提交")
    await submit_btn.click()
```

### 示例 4: 遍历控件树

```python
async with VisualDesktopAutomation() as auto:
    await auto.get("notepad")
    
    # 获取所有按钮
    buttons = auto.find_elements(By.CONTROL_TYPE, "Button")
    for btn in buttons:
        print(f"按钮: {btn.name} - 位置: {btn.location.center}")
    
    # 获取所有文本
    texts = auto.find_elements(By.CONTROL_TYPE, "Text")
    for text in texts:
        print(f"文本: {text.name}")
    
    # 打印控件树
    print(auto.page_source)
```

## DesktopElement 类

类似 Selenium 的 WebElement，提供丰富的元素操作方法。

### 属性

```python
elem.text           # 元素文本
elem.name           # 元素名称
elem.tag_name       # 控件类型
elem.location       # 位置和大小
  - .center         # 中心点坐标
  - .top_left       # 左上角
  - .bottom_right   # 右下角
elem.size           # (width, height)
elem.is_enabled     # 是否可用
elem.is_displayed   # 是否可见
```

### 方法

```python
# 操作
await elem.click()
await elem.click(double=True)      # 双击
await elem.click(right=True)       # 右键
await elem.send_keys("text")
await elem.clear()
elem.submit()

# 查找子元素
child = elem.find_element(By.NAME, "子元素")
children = elem.find_elements(By.CONTROL_TYPE, "Button")

# 获取属性
text = elem.get_attribute("text")
prop = elem.get_property("some_property")

# 打印信息
elem.print_info()
```

## 查找策略对比

| 策略 | 适用场景 | 示例 |
|------|----------|------|
| `By.NAME` | 按钮、标签、菜单项 | `auto.find_element(By.NAME, "确定")` |
| `By.CLASS_NAME` | 输入框、自定义控件 | `auto.find_element(By.CLASS_NAME, "Edit")` |
| `By.CONTROL_TYPE` | 通用控件类型 | `auto.find_element(By.CONTROL_TYPE, "Button")` |
| `By.AUTOMATION_ID` | 开发时指定 ID | `auto.find_element(By.AUTOMATION_ID, "btn_ok")` |
| `By.TEXT` | 包含特定文本 | `auto.find_element(By.TEXT, "保存成功")` |

## 项目结构

```
skills/vnc-desktop-controller/
├── SKILL.md                                    # 本文档
├── scripts/
│   ├── visual_desktop_automation.py           # 主类 - 推荐入口
│   ├── desktop_driver.py                      # DesktopDriver - 类似 WebDriver
│   ├── desktop_element.py                     # DesktopElement - 类似 WebElement
│   ├── vnc_desktop_controller.py             # VNC 可视化控制器
│   ├── start_vnc_desktop.bat                  # 一键启动脚本
│   └── install_dependencies.bat              # 依赖安装
├── examples/
│   ├── advanced_notepad.py                    # 记事本完整操作示例
│   ├── advanced_kicad.py                      # KiCad 自动化示例
│   ├── advanced_dialogs.py                    # 对话框处理示例
│   ├── example_notepad.py                     # 基础记事本示例
│   ├── example_kicad.py                       # 基础 KiCad 示例
│   └── example_foxmail.py                     # 基础 Foxmail 示例
├── assets/
│   └── config.json                            # 配置文件
└── references/
    └── troubleshooting.md                     # 故障排除指南
```

## 依赖安装

```batch
# 1. 安装 Python 依赖
pip install playwright pywinauto Pillow

# 2. 安装浏览器
playwright install chromium

# 3. 可选：OCR 支持
pip install pytesseract
# 并安装 Tesseract-OCR 引擎

# 4. 运行一键安装脚本
skills\vnc-desktop-controller\scripts\install_dependencies.bat
```

## 启动 VNC 环境

```batch
# 方式 1: 一键启动（推荐）
skills\vnc-desktop-controller\scripts\start_vnc_desktop.bat

# 方式 2: 手动启动
scripts\start-vnc-env.bat
```

## 运行示例

```batch
# 高级示例 - 记事本完整操作
cd skills\vnc-desktop-controller\examples
python advanced_notepad.py

# 高级示例 - 对话框处理
python advanced_dialogs.py

# 高级示例 - KiCad 自动化
python advanced_kicad.py
```

## 故障排除

### 问题: 找不到元素

**解决**:
1. 使用 `auto.print_logs()` 查看查找过程
2. 使用 `print(auto.page_source)` 查看控件树
3. 尝试不同的查找策略（By.NAME → By.CLASS_NAME）
4. 增加等待时间：`await auto.wait_for_element(By.NAME, "xxx", timeout=10)`

### 问题: 对话框无法识别

**解决**:
1. 对话框可能是独立窗口，使用 `auto.driver.switch_to_alert()`
2. 检查对话框标题：`dialog = await auto.wait_for_dialog(title_contains="确认")`
3. 使用 VNC 直接点击坐标作为备选方案

### 问题: 元素点击无效

**解决**:
1. 确保元素在可视区域内
2. 先滚动到元素位置
3. 使用 VNC 直接点击：`await auto.vnc.click(x, y)`
4. 检查元素是否被其他窗口遮挡

### 问题: VNC 窗口不显示

**解决**:
1. 检查 TightVNC 是否运行
2. 检查 websockify 是否运行
3. 检查 Loopback 连接是否启用
4. 查看 `references/troubleshooting.md` 详细指南

## 最佳实践

1. **使用上下文管理器** - 自动管理资源释放
   ```python
   async with VisualDesktopAutomation() as auto:
       # 你的代码
   ```

2. **优先使用元素查找** - 比坐标点击更稳定
   ```python
   # 好的做法
   btn = auto.find_element(By.NAME, "确定")
   await btn.click()
   
   # 备选做法（当查找失败时）
   await auto.vnc.click(100, 200)
   ```

3. **添加适当的等待** - 等待元素出现或操作完成
   ```python
   elem = await auto.wait_for_element(By.NAME, "加载完成", timeout=10)
   ```

4. **记录操作日志** - 便于调试和问题追踪
   ```python
   auto.print_logs()
   ```

5. **截图保存** - 关键步骤截图便于回顾
   ```python
   await auto.vnc.screenshot("critical_step")
   ```

## 进阶用法

### 自定义等待条件

```python
async def wait_for_text(auto, text, timeout=10):
    """等待特定文本出现"""
    start = asyncio.get_event_loop().time()
    while (asyncio.get_event_loop().time() - start) < timeout:
        elem = auto.find_element(By.TEXT, text)
        if elem:
            return elem
        await asyncio.sleep(0.5)
    return None
```

### 批量操作

```python
# 点击所有匹配的按钮
buttons = auto.find_elements(By.CONTROL_TYPE, "Button")
for btn in buttons:
    if "取消" in btn.name:
        await btn.click()
```

### 错误处理

```python
try:
    elem = auto.find_element(By.NAME, "可能不存在的元素")
    await elem.click()
except Exception as e:
    print(f"操作失败: {e}")
    # 备选方案
    await auto.vnc.click(100, 200)
```

## 浏览器 vs 桌面自动化对比

| 浏览器 (Selenium) | 桌面 (VisualDesktopAutomation) |
|------------------|-------------------------------|
| `driver.get(url)` | `await auto.get("notepad")` |
| `find_element(By.ID, "x")` | `auto.find_element(By.AUTOMATION_ID, "x")` |
| `find_element(By.NAME, "x")` | `auto.find_element(By.NAME, "x")` |
| `element.click()` | `await element.click()` |
| `element.send_keys()` | `await element.send_keys()` |
| `switch_to.alert` | `await auto.switch_to_alert()` |
| `get_log()` | `auto.get_logs()` |
| `page_source` | `auto.page_source` |

## 总结

**VisualDesktopAutomation** 提供了完整的浏览器式桌面自动化解决方案：

1. **熟悉的 API** - 类似 Selenium WebDriver
2. **可视化反馈** - VNC 实时显示操作过程
3. **元素定位** - 智能查找控件，无需硬编码坐标
4. **信息提取** - 获取文本、属性、日志，实现智能交互
5. **对话框处理** - 自动识别和处理各种弹窗

就像你用 Python 控制浏览器一样，现在你可以用同样的方式控制任何 Windows 桌面应用程序！
