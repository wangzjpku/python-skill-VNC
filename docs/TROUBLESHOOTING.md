# 故障排除指南

本文档列出了使用 Playwright VNC 混合自动化时可能遇到的常见问题及其解决方案。

## 目录

1. [安装问题](#安装问题)
2. [连接问题](#连接问题)
3. [操作问题](#操作问题)
4. [性能问题](#性能问题)
5. [其他问题](#其他问题)

---

## 安装问题

### 1. Playwright 安装失败

**症状:**
```
error: Microsoft Visual C++ 14.0 is required
```

**解决方案:**
```bash
# Windows: 安装 Visual C++ 构建工具
# 下载地址: https://visualstudio.microsoft.com/visual-cpp-build-tools/
# 安装 "Desktop development with C++" 工作负载

# 或使用预编译版本
pip install playwright --only-binary :all:
```

### 2. 浏览器下载失败

**症状:**
```
Error: Failed to download chromium
```

**解决方案:**
```bash
# 使用国内镜像
export PLAYWRIGHT_DOWNLOAD_HOST=https://npmmirror.com/mirrors/playwright
playwright install chromium

# Windows
set PLAYWRIGHT_DOWNLOAD_HOST=https://npmmirror.com/mirrors/playwright
playwright install chromium
```

### 3. Python 版本不兼容

**症状:**
```
ERROR: No matching distribution found for playwright
```

**解决方案:**
```bash
# 检查 Python 版本
python --version  # 需要 3.8+

# 如果版本过低，升级 Python
# 或使用 conda
conda create -n playwright python=3.10
conda activate playwright
pip install playwright
```

---

## 连接问题

### 1. VNC 服务器未找到

**症状:**
```
VNC server not found on localhost:6080
```

**诊断步骤:**
```bash
# 1. 检查 Docker 是否运行
docker ps

# 2. 检查 VNC 容器状态
docker ps | grep vnc-server

# 3. 检查端口监听
netstat -an | grep 6080  # Linux/Mac
netstat -an | findstr 6080  # Windows

# 4. 测试 HTTP 访问
curl http://localhost:6080/vnc.html
```

**解决方案:**
```bash
# 启动 VNC 容器
docker run -d --name vnc-server \
    -p 5900:5900 \
    -p 6080:6080 \
    -e VNC_PW=password \
    -e VNC_RESOLUTION=1280x800 \
    --rm \
    theasp/novnc:latest

# 如果端口被占用，使用其他端口
docker run -d --name vnc-server \
    -p 5901:5900 \
    -p 6081:6080 \
    -e VNC_PW=password \
    theasp/novnc:latest

# 然后修改代码中的端口
config = VNCConfig(websocket_port=6081)
```

### 2. VNC 连接超时

**症状:**
```
TimeoutError: VNC connection timeout
```

**解决方案:**
```python
# 增加初始化等待时间
async with PlaywrightVNCController(vnc_config=config) as ctrl:
    await ctrl.vnc_wait(5000)  # 额外等待 5 秒
    
# 检查 VNC 日志
docker logs vnc-server
```

### 3. noVNC 页面无法加载

**症状:**
浏览器打开但显示空白或错误页面

**解决方案:**
```bash
# 重启 VNC 容器
docker restart vnc-server

# 或重新创建
docker stop vnc-server
docker rm vnc-server
docker run -d --name vnc-server ...

# 清除浏览器缓存
# 在代码中设置无痕模式
ctrl = PlaywrightVNCController(
    headless=False,
    # Playwright 默认使用无痕模式
)
```

---

## 操作问题

### 1. 点击无效

**症状:**
执行了点击操作但没有反应

**诊断:**
```python
# 检查坐标是否在屏幕范围内
info = await ctrl.vnc.get_canvas_info()
if info:
    print(f"Canvas size: {info['width']}x{info['height']}")
    print(f"Display size: {info['displayWidth']}x{info['displayHeight']}")

# 截图查看当前状态
await ctrl.vnc_screenshot("debug.png")
```

**解决方案:**
```python
# 1. 增加等待时间
await ctrl.vnc_click(100, 100)
await ctrl.vnc_wait(2000)  # 等待 2 秒

# 2. 使用相对坐标
info = await ctrl.vnc.get_canvas_info()
if info:
    scale_x = info['width'] / info['displayWidth']
    scale_y = info['height'] / info['displayHeight']
    await ctrl.vnc_click(int(100 * scale_x), int(100 * scale_y))

# 3. 多次尝试
for i in range(3):
    await ctrl.vnc_click(100, 100)
    await ctrl.vnc_wait(500)
```

### 2. 文本输入乱码

**症状:**
输入中文显示为乱码或问号

**解决方案:**
```python
# 1. 确保 VNC 容器支持中文
docker run -e LANG=zh_CN.UTF-8 -e LC_ALL=zh_CN.UTF-8 ...

# 2. 使用英文代替中文
await ctrl.vnc_type("Hello")  # 而非 "你好"

# 3. 逐个字符输入（慢但稳定）
for char in "Hello World":
    await ctrl.vnc_type(char)
    await ctrl.vnc_wait(50)
```

### 3. 快捷键无效

**症状:**
组合键（如 Ctrl+C）不起作用

**解决方案:**
```python
# 确保正确的按键名称
await ctrl.vnc_hotkey("ctrl", "c")      # 复制
await ctrl.vnc_hotkey("ctrl", "v")      # 粘贴
await ctrl.vnc_hotkey("ctrl", "a")      # 全选
await ctrl.vnc_hotkey("win", "r")       # 打开运行
await ctrl.vnc_hotkey("alt", "f4")      # 关闭窗口
await ctrl.vnc_hotkey("ctrl", "alt", "t")  # 打开终端

# 等待快捷键生效
await ctrl.vnc_hotkey("ctrl", "c")
await ctrl.vnc_wait(500)  # 等待复制完成
```

### 4. 截图失败

**症状:**
截图返回 None 或空白图片

**诊断:**
```python
# 检查 VNC 连接状态
is_connected = await ctrl.vnc_page.evaluate(
    "() => window.vncController?.isConnected() || false"
)
print(f"VNC Connected: {is_connected}")

# 检查画布
info = await ctrl.vnc.get_canvas_info()
print(f"Canvas info: {info}")
```

**解决方案:**
```python
# 等待 VNC 完全连接
for _ in range(10):
    is_connected = await ctrl.vnc_page.evaluate(
        "() => window.vncController?.isConnected() || false"
    )
    if is_connected:
        break
    await ctrl.vnc_wait(1000)

# 然后再截图
data = await ctrl.vnc_screenshot("screenshot.png")
```

---

## 性能问题

### 1. 操作太慢

**症状:**
每个操作都需要很长时间

**解决方案:**
```python
# 1. 减少等待时间
await ctrl.vnc_wait(100)  # 而非 1000

# 2. 批量操作
# 不好
for i in range(10):
    await ctrl.vnc_click(100 + i*10, 100)
    await ctrl.vnc_wait(500)

# 好
for i in range(10):
    await ctrl.vnc_click(100 + i*10, 100)
await ctrl.vnc_wait(500)  # 最后统一等待

# 3. 使用无头模式
ctrl = PlaywrightVNCController(headless=True)
```

### 2. 内存占用高

**症状:**
系统变慢，内存不足

**解决方案:**
```python
# 1. 降低分辨率
config = VNCConfig(
    # 使用更低的分辨率
)
docker run -e VNC_RESOLUTION=1024x768 ...

# 2. 及时关闭
try:
    ctrl = await PlaywrightVNCController().start()
    # 你的代码
finally:
    await ctrl.stop()  # 确保关闭

# 3. 定期重启 VNC 容器
docker restart vnc-server
```

### 3. 网络延迟

**症状:**
操作有延迟，不流畅

**解决方案:**
```bash
# 1. 使用本地 VNC 服务器（而非远程）
# 2. 降低 VNC 质量
docker run -e VNC_QUALITY=5 ...  # 1-9，数字越小质量越低

# 3. 使用有线连接
# 4. 关闭其他网络应用
```

---

## 其他问题

### 1. 浏览器崩溃

**症状:**
浏览器突然关闭或卡住

**解决方案:**
```python
# 1. 减少同时打开的页面数
# 2. 增加系统内存
# 3. 重启浏览器
await ctrl.stop()
ctrl = await PlaywrightVNCController().start()

# 4. 使用其他浏览器
crtl = PlaywrightVNCController(browser_type="firefox")
```

### 2. Docker 权限问题

**症状:**
```
permission denied while trying to connect to Docker daemon
```

**解决方案:**
```bash
# Linux: 将用户加入 docker 组
sudo usermod -aG docker $USER
# 重新登录

# 或使用 sudo
sudo docker run ...
```

### 3. Windows 防火墙阻止

**症状:**
无法连接到 localhost:6080

**解决方案:**
```bash
# 1. 关闭防火墙（测试时）
# 2. 添加例外规则
# 3. 使用 127.0.0.1 替代 localhost
config = VNCConfig(host="127.0.0.1")
```

### 4. 应用无法启动

**症状:**
通过 Win+R 启动应用失败

**解决方案:**
```python
# 1. 使用完整路径
await ctrl.vnc_type("C:\\Program Files\\App\\app.exe")

# 2. 使用开始菜单搜索
await ctrl.vnc_hotkey("win")
await ctrl.vnc_wait(500)
await ctrl.vnc_type("app name")
await ctrl.vnc_wait(500)
await ctrl.vnc_hotkey("return")

# 3. 确保应用在 VNC 环境中已安装
# 在 VNC 桌面手动测试能否启动
```

---

## 调试技巧

### 启用详细日志

```python
import logging
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
```

### 逐步调试

```python
# 每步都截图
async def debug_step(ctrl, name, action):
    print(f"[DEBUG] Step: {name}")
    await ctrl.vnc_screenshot(f"before_{name}.png")
    try:
        await action()
        await ctrl.vnc_screenshot(f"after_{name}.png")
        print(f"[DEBUG] Step {name} completed")
    except Exception as e:
        await ctrl.vnc_screenshot(f"error_{name}.png")
        print(f"[DEBUG] Step {name} failed: {e}")
        raise

# 使用
await debug_step(ctrl, "open_notepad", 
    lambda: ctrl.vnc_hotkey("win", "r"))
```

### 手动干预

```python
# 暂停脚本，手动操作
print("Script paused. Press Ctrl+C to continue...")
await ctrl.vnc_wait(30000)  # 暂停 30 秒
```

---

## 获取帮助

如果以上方案都无法解决问题：

1. **查看日志**
   ```bash
   docker logs vnc-server
   ```

2. **提交 Issue**
   - 描述问题现象
   - 提供复现步骤
   - 附上错误日志
   - 说明环境信息（OS, Python 版本, Docker 版本）

3. **联系社区**
   - GitHub Discussions
   - Stack Overflow (标签: playwright-vnc)

---

**希望本文档能帮助你解决问题！**
