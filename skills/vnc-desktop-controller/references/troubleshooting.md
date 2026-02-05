# VNC 桌面控制器 - 故障排除指南

## 常见问题

### 1. 无法连接到 VNC

**症状**: 浏览器打开后显示连接失败或超时

**检查步骤**:

1. **检查 TightVNC 是否运行**:
   ```batch
   tasklist | findstr tvnserver
   ```
   如果没有输出，需要启动 TightVNC。

2. **检查 websockify 是否运行**:
   ```batch
   netstat -an | findstr 6080
   ```
   应该显示端口 6080 在监听。

3. **检查 Loopback 连接是否启用**:
   - 打开 TightVNC Server 配置
   - 在 Administration 页勾选 "Allow loopback connections"
   - 点击 Apply 和 OK

**解决方案**:
```batch
# 1. 启动 TightVNC
"C:\Program Files\TightVNC\tvnserver.exe"

# 2. 启动 websockify
cd C:\Users\fxyyserver\tools\websockify
python -m websockify --web C:\Users\fxyyserver\tools\novnc 6080 localhost:5900
```

---

### 2. noVNC 显示灰色屏幕

**症状**: 浏览器中 VNC 区域显示灰色，没有桌面画面

**原因**: 
- Python http.server 返回错误的 MIME 类型
- noVNC 的 ES 模块无法正确加载

**解决方案 1** - 使用修复版 HTTP 服务器:
```batch
python skills/vnc-desktop-controller/scripts/start_novnc_fixed.py
```

**解决方案 2** - 使用 npm http-server:
```batch
cd C:\Users\fxyyserver\tools\novnc
npx http-server -p 6086 --cors -c-1
```
然后访问: `http://localhost:6086/vnc.html`

---

### 3. 点击位置不准确

**症状**: 鼠标点击位置与预期不符

**原因**: VNC 画布边界计算错误

**解决方案**:

1. 在代码中获取画布边界:
```python
bounds = controller.get_canvas_bounds()
print(f"画布位置: {bounds}")
```

2. 根据边界计算绝对坐标:
```python
# 假设画布左上角是 (100, 100)
# 要点击桌面位置 (200, 200)
await controller.click(200, 200)  # 控制器会自动计算
```

---

### 4. 应用无法启动

**症状**: 调用 `launch_app()` 后应用没有打开

**可能原因**:
- 应用名称拼写错误
- 应用未安装
- 等待时间不够

**解决方案**:

1. 检查应用名称:
```python
# 从开始菜单可以启动的应用名称
await controller.launch_app("notepad")  # 记事本
await controller.launch_app("kicad")    # KiCad
await controller.launch_app("foxmail")  # Foxmail
```

2. 增加等待时间:
```python
await controller.launch_app("kicad", wait_time=15)
```

3. 使用 Win+R 方式启动:
```python
await controller.press("meta")  # Win 键
await controller.press("r")     # R 键
await controller.type("notepad")
await controller.press("enter")
```

---

### 5. Playwright 浏览器无法启动

**症状**: 报错提示找不到 Chromium

**解决方案**:
```batch
# 安装 Playwright 依赖
pip install playwright Pillow

# 安装浏览器
playwright install chromium
```

---

### 6. 键盘输入无效

**症状**: 调用 `type()` 后没有文字输入

**可能原因**:
- 焦点不在输入框
- 输入法问题
- 应用没有准备好

**解决方案**:

1. 确保焦点在正确位置:
```python
await controller.click(x, y)  # 先点击输入框
await controller.wait(0.5)
await controller.type("text")
```

2. 切换输入法:
```python
await controller.press("shift")  # 切换中英文
```

---

### 7. 截图失败

**症状**: `screenshot()` 报错或保存空文件

**解决方案**:

1. 检查截图目录是否存在:
```python
from pathlib import Path
Path("results").mkdir(exist_ok=True)
```

2. 使用绝对路径:
```python
controller = VNCDesktopController(
    screenshot_dir="E:/projects/results"
)
```

---

## 调试技巧

### 1. 启用详细日志

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

### 2. 逐步执行

```python
# 每步操作后等待和截图
await controller.click(100, 100)
await controller.wait(2)
await controller.screenshot("step1")

await controller.type("text")
await controller.wait(2)
await controller.screenshot("step2")
```

### 3. 检查画布状态

```python
# 获取画布信息
bounds = controller.get_canvas_bounds()
print(f"画布边界: {bounds}")

# 检查是否连接
if controller.is_connected():
    print("已连接到 VNC")
else:
    print("未连接到 VNC")
```

---

## 环境检查清单

在运行之前，确认以下事项:

- [ ] TightVNC 已安装并运行
- [ ] Loopback 连接已启用
- [ ] websockify 已安装
- [ ] Python 依赖已安装 (playwright, Pillow, websockify)
- [ ] Chromium 浏览器已安装 (`playwright install chromium`)
- [ ] 端口 6080 和 5900 未被占用
- [ ] 防火墙允许本地连接

---

## 获取帮助

如果问题仍未解决:

1. 查看 `results/` 目录中的截图
2. 检查 `.playwright-mcp/` 中的日志文件
3. 运行 `scripts/check_tightvnc_config.py` 检查配置
4. 查看 VNC_AUTOMATION_COMPLETE.md 了解详细配置

## 联系支持

如有其他问题，请参考:
- README.md - 项目概述
- SKILL.md - Skill 使用文档
- docs/VNC-TROUBLESHOOTING.md - 详细故障排除
