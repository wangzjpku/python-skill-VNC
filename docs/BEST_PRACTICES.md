# 最佳实践

本文档提供了使用 Playwright VNC 混合自动化时的最佳实践和推荐模式。

## 目录

1. [代码组织](#代码组织)
2. [等待策略](#等待策略)
3. [错误处理](#错误处理)
4. [资源管理](#资源管理)
5. [测试策略](#测试策略)
6. [性能优化](#性能优化)

---

## 代码组织

### 项目结构

```
my-automation-project/
├── config/
│   ├── __init__.py
│   ├── settings.py          # 配置文件
│   └── vnc_config.json      # VNC 配置
├── pages/                    # 页面对象模型
│   ├── __init__.py
│   ├── base_page.py
│   ├── login_page.py
│   └── dashboard_page.py
├── workflows/                # 业务工作流
│   ├── __init__.py
│   ├── login_workflow.py
│   └── data_entry_workflow.py
├── utils/                    # 工具函数
│   ├── __init__.py
│   ├── helpers.py
│   └── decorators.py
├── tests/                    # 测试用例
│   ├── __init__.py
│   ├── test_login.py
│   └── test_workflow.py
├── screenshots/              # 截图目录
│   └── .gitkeep
├── logs/                     # 日志目录
│   └── .gitkeep
├── conftest.py              # pytest 配置
├── pytest.ini              # pytest 配置
└── requirements.txt        # 依赖
```

### 配置管理

```python
# config/settings.py
import json
from pathlib import Path
from dataclasses import dataclass
from playwright_vnc_controller import VNCConfig

@dataclass
class Settings:
    """应用配置"""
    vnc_host: str = "localhost"
    vnc_port: int = 5900
    vnc_websocket_port: int = 6080
    vnc_password: str = "password"
    browser_type: str = "chromium"
    headless: bool = False
    viewport_width: int = 1400
    viewport_height: int = 900
    screenshot_dir: str = "screenshots"
    log_dir: str = "logs"
    
    @classmethod
    def from_json(cls, path: str = "config/settings.json"):
        """从 JSON 文件加载配置"""
        data = json.loads(Path(path).read_text())
        return cls(**data)
    
    def get_vnc_config(self) -> VNCConfig:
        """获取 VNC 配置"""
        return VNCConfig(
            host=self.vnc_host,
            port=self.vnc_port,
            websocket_port=self.vnc_websocket_port,
            password=self.vnc_password
        )
    
    def get_viewport(self) -> dict:
        """获取视口配置"""
        return {
            "width": self.viewport_width,
            "height": self.viewport_height
        }

# 使用
from config.settings import Settings

settings = Settings.from_json()
```

### 页面对象模型

```python
# pages/base_page.py
class BasePage:
    """基础页面类"""
    
    def __init__(self, controller):
        self.ctrl = controller
        self.page = None
    
    async def open(self, url: str):
        """打开页面"""
        self.page = await self.ctrl.new_page(self.__class__.__name__)
        await self.page.goto(url)
        return self
    
    async def screenshot(self, name: str):
        """截图"""
        path = f"screenshots/{name}.png"
        await self.page.screenshot(path=path)
        return path

# pages/login_page.py
from pages.base_page import BasePage

class LoginPage(BasePage):
    """登录页面"""
    
    URL = "https://example.com/login"
    
    async def login(self, username: str, password: str):
        """执行登录"""
        await self.open(self.URL)
        await self.page.fill("#username", username)
        await self.page.fill("#password", password)
        await self.page.click("#login-button")
        await self.page.wait_for_load_state("networkidle")
        return self
```

---

## 等待策略

### 避免固定等待

```python
# ❌ 不好：固定等待
await ctrl.vnc_wait(5000)

# ✅ 好：条件等待
async def wait_for_condition(check_func, timeout=10, interval=0.5):
    """等待条件满足"""
    import asyncio
    start = asyncio.get_event_loop().time()
    while (asyncio.get_event_loop().time() - start) < timeout:
        if await check_func():
            return True
        await asyncio.sleep(interval)
    return False

# 使用
await wait_for_condition(
    lambda: ctrl.vnc_screenshot().is_not_none(),
    timeout=10
)
```

### 智能等待

```python
class SmartWaiter:
    """智能等待器"""
    
    def __init__(self, controller):
        self.ctrl = controller
    
    async def wait_for_element(self, x: int, y: int, timeout: int = 10):
        """等待元素出现（通过坐标检测变化）"""
        # 截图并检测变化
        before = await self.ctrl.vnc_screenshot()
        # 尝试点击
        await self.ctrl.vnc_click(x, y)
        # 等待变化
        for _ in range(timeout * 2):
            await self.ctrl.vnc_wait(500)
            after = await self.ctrl.vnc_screenshot()
            if before != after:
                return True
        return False
    
    async def wait_for_stable(self, duration: int = 2):
        """等待画面稳定"""
        last_screenshot = None
        stable_count = 0
        
        while stable_count < duration * 2:
            current = await self.ctrl.vnc_screenshot()
            if current == last_screenshot:
                stable_count += 1
            else:
                stable_count = 0
            last_screenshot = current
            await self.ctrl.vnc_wait(500)
```

---

## 错误处理

### 重试机制

```python
import functools
import asyncio

def retry(max_attempts=3, delay=1, exceptions=(Exception,)):
    """重试装饰器"""
    def decorator(func):
        @functools.wraps(func)
        async def wrapper(*args, **kwargs):
            for attempt in range(max_attempts):
                try:
                    return await func(*args, **kwargs)
                except exceptions as e:
                    if attempt == max_attempts - 1:
                        raise
                    print(f"Attempt {attempt + 1} failed: {e}. Retrying...")
                    await asyncio.sleep(delay)
        return wrapper
    return decorator

# 使用
class AutomationController:
    @retry(max_attempts=3, delay=2)
    async def open_application(self, app_name: str):
        await self.ctrl.vnc_hotkey("win", "r")
        await self.ctrl.vnc_type(app_name)
        await self.ctrl.vnc_hotkey("return")
        await self.ctrl.vnc_wait(5000)
```

### 优雅降级

```python
class SafeController:
    """安全控制器"""
    
    def __init__(self, controller):
        self.ctrl = controller
    
    async def safe_click(self, x: int, y: int, fallback=None):
        """安全点击，失败时执行备选方案"""
        try:
            await self.ctrl.vnc_click(x, y)
            return True
        except Exception as e:
            print(f"Click failed: {e}")
            if fallback:
                await fallback()
            return False
    
    async def safe_type(self, text: str, fallback_text: str = None):
        """安全输入，失败时使用备选文本"""
        try:
            await self.ctrl.vnc_type(text)
            return True
        except Exception as e:
            print(f"Type failed: {e}")
            if fallback_text:
                try:
                    await self.ctrl.vnc_type(fallback_text)
                    return True
                except:
                    pass
            return False
```

### 上下文管理器

```python
from contextlib import asynccontextmanager

@asynccontextmanager
async def managed_controller(settings):
    """管理的控制器上下文"""
    ctrl = None
    try:
        ctrl = PlaywrightVNCController(
            vnc_config=settings.get_vnc_config(),
            headless=settings.headless
        )
        await ctrl.start()
        yield ctrl
    except Exception as e:
        # 截图保存错误现场
        if ctrl:
            await ctrl.vnc_screenshot("error_state.png")
        raise
    finally:
        if ctrl:
            await ctrl.stop()

# 使用
async with managed_controller(settings) as ctrl:
    # 你的代码
    pass
```

---

## 资源管理

### 自动清理

```python
import atexit
import weakref

class ResourceManager:
    """资源管理器"""
    
    _instances = weakref.WeakSet()
    
    def __init__(self):
        self.controllers = []
        ResourceManager._instances.add(self)
    
    def add_controller(self, controller):
        """添加控制器"""
        self.controllers.append(controller)
    
    async def cleanup_all(self):
        """清理所有资源"""
        for ctrl in self.controllers:
            try:
                await ctrl.stop()
            except:
                pass
        self.controllers.clear()
    
    @classmethod
    def cleanup_on_exit(cls):
        """注册退出清理"""
        async def cleanup():
            for instance in cls._instances:
                await instance.cleanup_all()
        
        atexit.register(lambda: asyncio.run(cleanup()))

# 使用
manager = ResourceManager()
# 程序退出时自动清理
ResourceManager.cleanup_on_exit()
```

### 连接池

```python
import asyncio
from typing import List

class ControllerPool:
    """控制器连接池"""
    
    def __init__(self, settings, max_size=3):
        self.settings = settings
        self.max_size = max_size
        self.available: List[PlaywrightVNCController] = []
        self.in_use: List[PlaywrightVNCController] = []
        self._lock = asyncio.Lock()
    
    async def acquire(self) -> PlaywrightVNCController:
        """获取控制器"""
        async with self._lock:
            if self.available:
                ctrl = self.available.pop()
                self.in_use.append(ctrl)
                return ctrl
            
            if len(self.in_use) < self.max_size:
                ctrl = await self._create_controller()
                self.in_use.append(ctrl)
                return ctrl
            
            raise RuntimeError("Controller pool exhausted")
    
    async def release(self, ctrl: PlaywrightVNCController):
        """释放控制器"""
        async with self._lock:
            if ctrl in self.in_use:
                self.in_use.remove(ctrl)
                self.available.append(ctrl)
    
    async def _create_controller(self):
        """创建新控制器"""
        ctrl = PlaywrightVNCController(
            vnc_config=self.settings.get_vnc_config()
        )
        await ctrl.start()
        return ctrl
    
    async def close_all(self):
        """关闭所有控制器"""
        for ctrl in self.available + self.in_use:
            await ctrl.stop()
        self.available.clear()
        self.in_use.clear()

# 使用
pool = ControllerPool(settings, max_size=3)
ctrl = await pool.acquire()
try:
    # 使用控制器
    pass
finally:
    await pool.release(ctrl)
```

---

## 测试策略

### 测试框架集成

```python
# conftest.py
import pytest
import asyncio
from playwright_vnc_controller import PlaywrightVNCController, VNCConfig

@pytest.fixture(scope="session")
def event_loop():
    """创建事件循环"""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()

@pytest.fixture(scope="session")
async def controller():
    """控制器 fixture"""
    config = VNCConfig()
    ctrl = PlaywrightVNCController(vnc_config=config)
    await ctrl.start()
    yield ctrl
    await ctrl.stop()

@pytest.fixture
async def screenshot_on_failure(request, controller):
    """失败时截图"""
    yield
    if request.node.rep_call.failed:
        await controller.vnc_screenshot(
            f"failure_{request.node.name}.png"
        )

# test_example.py
@pytest.mark.asyncio
async def test_open_notepad(controller, screenshot_on_failure):
    """测试打开记事本"""
    await controller.vnc_hotkey("win", "r")
    await controller.vnc_type("notepad")
    await controller.vnc_hotkey("return")
    await controller.vnc_wait(2000)
    
    # 验证
    screenshot = await controller.vnc_screenshot()
    assert screenshot is not None
```

### 数据驱动测试

```python
import pytest

# 测试数据
TEST_CASES = [
    {"app": "notepad", "expected_title": "Untitled - Notepad"},
    {"app": "calc", "expected_title": "Calculator"},
    {"app": "mspaint", "expected_title": "Paint"},
]

@pytest.mark.asyncio
@pytest.mark.parametrize("test_case", TEST_CASES)
async def test_open_apps(controller, test_case):
    """测试打开不同应用"""
    await controller.vnc_hotkey("win", "r")
    await controller.vnc_type(test_case["app"])
    await controller.vnc_hotkey("return")
    await controller.vnc_wait(3000)
    
    # 截图验证
    await controller.vnc_screenshot(f"{test_case['app']}.png")
```

---

## 性能优化

### 批量操作

```python
class BatchOperator:
    """批量操作器"""
    
    def __init__(self, controller):
        self.ctrl = controller
        self.operations = []
    
    def add_click(self, x: int, y: int):
        """添加点击操作"""
        self.operations.append(("click", x, y))
        return self
    
    def add_type(self, text: str):
        """添加输入操作"""
        self.operations.append(("type", text))
        return self
    
    async def execute(self, delay_between=0.1):
        """执行所有操作"""
        for op in self.operations:
            if op[0] == "click":
                await self.ctrl.vnc_click(op[1], op[2])
            elif op[0] == "type":
                await self.ctrl.vnc_type(op[1])
            
            if delay_between > 0:
                await asyncio.sleep(delay_between)
        
        self.operations.clear()

# 使用
batch = BatchOperator(ctrl)
batch.add_click(100, 100).add_type("Hello").add_click(200, 200)
await batch.execute()
```

### 并发执行

```python
import asyncio

async def parallel_operations(controller, tasks):
    """并行执行多个操作"""
    # 注意：VNC 操作是串行的，这里只是示例
    # 实际应该用不同的控制器实例
    
    async def task_wrapper(task):
        async with semaphore:
            return await task
    
    semaphore = asyncio.Semaphore(1)  # VNC 需要串行
    results = await asyncio.gather(
        *[task_wrapper(t) for t in tasks]
    )
    return results
```

### 缓存机制

```python
import functools
import hashlib

class ScreenshotCache:
    """截图缓存"""
    
    def __init__(self, max_size=100):
        self.cache = {}
        self.max_size = max_size
    
    def _get_key(self, data):
        """生成缓存键"""
        return hashlib.md5(data).hexdigest()
    
    def get(self, key):
        """获取缓存"""
        return self.cache.get(key)
    
    def set(self, key, value):
        """设置缓存"""
        if len(self.cache) >= self.max_size:
            # 移除最旧的
            oldest = next(iter(self.cache))
            del self.cache[oldest]
        self.cache[key] = value
    
    async def capture_with_cache(self, controller, name: str):
        """带缓存的截图"""
        data = await controller.vnc_screenshot()
        if data:
            key = self._get_key(data)
            cached = self.get(key)
            if cached:
                return cached
            self.set(key, data)
        return data
```

---

## 日志记录

```python
import logging
import sys
from datetime import datetime

class AutomationLogger:
    """自动化日志记录器"""
    
    def __init__(self, name="automation"):
        self.logger = logging.getLogger(name)
        self.logger.setLevel(logging.DEBUG)
        
        # 控制台处理器
        console = logging.StreamHandler(sys.stdout)
        console.setLevel(logging.INFO)
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        console.setFormatter(formatter)
        self.logger.addHandler(console)
        
        # 文件处理器
        file_handler = logging.FileHandler(
            f'logs/automation_{datetime.now():%Y%m%d_%H%M%S}.log'
        )
        file_handler.setLevel(logging.DEBUG)
        file_handler.setFormatter(formatter)
        self.logger.addHandler(file_handler)
    
    def log_action(self, action: str, details: str = ""):
        """记录操作"""
        self.logger.info(f"[ACTION] {action}: {details}")
    
    def log_error(self, error: str, context: str = ""):
        """记录错误"""
        self.logger.error(f"[ERROR] {error} | Context: {context}")
    
    def log_screenshot(self, path: str):
        """记录截图"""
        self.logger.info(f"[SCREENSHOT] Saved to: {path}")

# 使用
logger = AutomationLogger()
logger.log_action("click", "coordinates (100, 100)")
```

---

## 总结

遵循这些最佳实践可以帮助你：

1. **编写可维护的代码** - 良好的代码结构和组织
2. **提高稳定性** - 适当的等待和错误处理
3. **优化性能** - 批量操作和资源管理
4. **便于调试** - 日志记录和截图
5. **易于测试** - 模块化和数据驱动

---

**记住：好的自动化代码应该是可靠、可维护、可调试的！**
