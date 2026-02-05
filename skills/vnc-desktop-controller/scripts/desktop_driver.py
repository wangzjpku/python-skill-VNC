"""
Desktop Driver - 类似 WebDriver 的桌面自动化驱动
提供完整的浏览器式 API 来控制 Windows 桌面和应用程序
"""

import asyncio
import time
from typing import Optional, List, Dict, Any, Callable, Union
from datetime import datetime
from pathlib import Path

# pywinauto 导入
try:
    from pywinauto import Application, Desktop
    from pywinauto.findwindows import find_windows, ElementNotFoundError

    PYWINAUTO_AVAILABLE = True
except ImportError:
    PYWINAUTO_AVAILABLE = False
    print("[警告] pywinauto 未安装，部分功能不可用")
    print("  安装命令: pip install pywinauto")

# OCR 导入（可选）
try:
    import pytesseract
    from PIL import Image, ImageGrab

    OCR_AVAILABLE = True
except ImportError:
    OCR_AVAILABLE = False

from desktop_element import DesktopElement, ElementRect


class By:
    """查找策略常量 - 类似 Selenium 的 By 类"""

    NAME = "name"  # 元素名称
    CLASS_NAME = "class_name"  # 类名
    CONTROL_TYPE = "control_type"  # 控件类型
    AUTOMATION_ID = "automation_id"  # 自动化 ID
    TEXT = "text"  # 文本内容
    TITLE = "title"  # 窗口标题
    PROCESS = "process"  # 进程名
    VISIBLE_TEXT = "visible_text"  # 可见文本（OCR）


class DesktopDriver:
    """
    桌面驱动 - 类似 WebDriver

    提供完整的浏览器式 API：
    - 启动/连接应用
    - 查找元素（find_element, find_elements）
    - 等待元素（implicitly_wait, WebDriverWait）
    - 获取页面/窗口信息
    - 执行 JavaScript（通过自动化接口）
    - 截图

    示例：
        driver = DesktopDriver()
        driver.get("notepad")  # 启动记事本

        # 查找元素
        elem = driver.find_element(By.NAME, "编辑")
        elem.click()

        # 输入文字
        text_area = driver.find_element(By.CLASS_NAME, "Edit")
        text_area.send_keys("Hello World")

        # 获取信息
        print(driver.title)  # 窗口标题
        print(driver.page_source)  # 控件树
    """

    def __init__(self, backend: str = "uia", vnc_controller=None):
        """
        初始化桌面驱动

        Args:
            backend: 后端类型 ("uia" 或 "win32")
            vnc_controller: VNCDesktopController 实例（用于可视化）
        """
        if not PYWINAUTO_AVAILABLE:
            raise ImportError("pywinauto 未安装，请运行: pip install pywinauto")

        self.backend = backend
        self.vnc = vnc_controller
        self.desktop = Desktop(backend=backend)
        self.app: Optional[Application] = None
        self.window: Optional[Any] = None

        # 隐式等待时间（秒）
        self._implicit_wait = 0

        # 当前窗口句柄
        self._current_handle = None

        # 日志
        self._logs: List[Dict] = []

        print(f"[*] DesktopDriver 初始化完成 (backend={backend})")

    # ==================== 导航 ====================

    def get(self, app_name: str, title: str = None, wait_time: int = 5) -> bool:
        """
        启动或连接到应用程序（类似 driver.get(url)）

        Args:
            app_name: 应用名称或路径
            title: 窗口标题（可选）
            wait_time: 等待时间

        Returns:
            是否成功
        """
        self._log("GET", f"启动应用: {app_name}")

        try:
            # 尝试连接已运行的应用
            try:
                if title:
                    self.app = Application(backend=self.backend).connect(title_re=title)
                else:
                    # 尝试通过进程名连接
                    self.app = Application(backend=self.backend).connect(path=app_name)
                self._log("INFO", f"已连接到运行中的应用: {app_name}")
            except:
                # 启动新应用
                self.app = Application(backend=self.backend).start(app_name)
                self._log("INFO", f"已启动应用: {app_name}")
                time.sleep(wait_time)

            # 获取主窗口
            if title:
                self.window = self.app.window(title_re=title)
            else:
                self.window = self.app.top_window()

            self.window.wait("visible", timeout=wait_time)
            self._current_handle = self.window.handle

            # 如果使用 VNC，同步窗口位置
            if self.vnc:
                self._sync_vnc_window()

            return True

        except Exception as e:
            self._log("ERROR", f"启动应用失败: {e}")
            return False

    def connect(
        self, process: str = None, title: str = None, class_name: str = None
    ) -> bool:
        """
        连接到已运行的应用

        Args:
            process: 进程名
            title: 窗口标题
            class_name: 窗口类名
        """
        self._log("CONNECT", f"连接到: process={process}, title={title}")

        try:
            if process:
                self.app = Application(backend=self.backend).connect(path=process)
            elif title:
                self.app = Application(backend=self.backend).connect(title_re=title)
            elif class_name:
                handles = find_windows(class_name=class_name)
                if handles:
                    self.app = Application(backend=self.backend).connect(
                        handle=handles[0]
                    )

            self.window = self.app.top_window()
            self._current_handle = self.window.handle

            return True

        except Exception as e:
            self._log("ERROR", f"连接失败: {e}")
            return False

    def close(self):
        """关闭当前窗口"""
        if self.window:
            self.window.close()
            self._log("CLOSE", "关闭窗口")

    def quit(self):
        """退出应用"""
        if self.app:
            self.app.kill()
            self._log("QUIT", "退出应用")

    # ==================== 查找元素 ====================

    def find_element(self, by: str, value: str) -> Optional[DesktopElement]:
        """
        查找单个元素（类似 WebDriver.find_element）

        Args:
            by: 查找策略（By.NAME, By.CLASS_NAME 等）
            value: 查找值

        Returns:
            DesktopElement 或 None

        Example:
            elem = driver.find_element(By.NAME, "确定")
            elem = driver.find_element(By.CLASS_NAME, "Button")
        """
        self._log("FIND", f"查找元素: by={by}, value={value}")

        if not self.window:
            self._log("ERROR", "未连接到应用")
            return None

        try:
            # 使用 pywinauto 的查找方法
            if by == By.NAME:
                wrapper = self.window.child_window(title_re=value, found_index=0)
            elif by == By.CLASS_NAME:
                wrapper = self.window.child_window(class_name_re=value, found_index=0)
            elif by == By.CONTROL_TYPE:
                wrapper = self.window.child_window(control_type=value, found_index=0)
            elif by == By.AUTOMATION_ID:
                wrapper = self.window.child_window(auto_id=value, found_index=0)
            elif by == By.TEXT:
                # 通过文本查找
                wrapper = self._find_by_text(value)
            else:
                self._log("ERROR", f"不支持的查找策略: {by}")
                return None

            # 等待元素可见
            if self._implicit_wait > 0:
                wrapper.wait("visible", timeout=self._implicit_wait)

            elem = DesktopElement(wrapper.wrapper_object(), self.vnc)
            self._log("INFO", f"找到元素: {elem}")
            return elem

        except ElementNotFoundError:
            self._log("WARN", f"未找到元素: {by}={value}")
            return None
        except Exception as e:
            self._log("ERROR", f"查找元素出错: {e}")
            return None

    def find_elements(self, by: str, value: str) -> List[DesktopElement]:
        """
        查找多个元素

        Args:
            by: 查找策略
            value: 查找值

        Returns:
            DesktopElement 列表
        """
        self._log("FIND", f"查找多个元素: by={by}, value={value}")

        if not self.window:
            return []

        results = []
        try:
            children = self.window.children()
            for child in children:
                elem = DesktopElement(child, self.vnc)
                info = elem.element_info

                match = False
                if by == By.NAME and value.lower() in info.get("name", "").lower():
                    match = True
                elif (
                    by == By.CLASS_NAME
                    and value.lower() in info.get("class_name", "").lower()
                ):
                    match = True
                elif (
                    by == By.CONTROL_TYPE
                    and value.lower() in info.get("control_type", "").lower()
                ):
                    match = True
                elif by == By.AUTOMATION_ID and value == info.get("automation_id", ""):
                    match = True

                if match:
                    results.append(elem)

            self._log("INFO", f"找到 {len(results)} 个元素")
            return results

        except Exception as e:
            self._log("ERROR", f"查找元素出错: {e}")
            return []

    def _find_by_text(self, text: str):
        """通过文本内容查找元素"""
        # 遍历所有子元素查找匹配的文本
        for child in self.window.descendants():
            try:
                if hasattr(child, "window_text"):
                    if text.lower() in child.window_text().lower():
                        return child
            except:
                continue
        return None

    # ==================== 等待 ====================

    def implicitly_wait(self, time_to_wait: float):
        """
        设置隐式等待时间

        Args:
            time_to_wait: 等待秒数
        """
        self._implicit_wait = time_to_wait
        self._log("WAIT", f"设置隐式等待: {time_to_wait}s")

    def wait_for_element(
        self, by: str, value: str, timeout: float = 10
    ) -> Optional[DesktopElement]:
        """
        等待元素出现（显式等待）

        Args:
            by: 查找策略
            value: 查找值
            timeout: 超时时间（秒）

        Returns:
            DesktopElement 或 None
        """
        self._log("WAIT", f"等待元素: {by}={value}, timeout={timeout}s")

        start_time = time.time()
        while time.time() - start_time < timeout:
            elem = self.find_element(by, value)
            if elem and elem.is_displayed:
                return elem
            time.sleep(0.5)

        self._log("WARN", f"等待超时: {by}={value}")
        return None

    def wait_for_element_to_disappear(
        self, by: str, value: str, timeout: float = 10
    ) -> bool:
        """
        等待元素消失（如等待对话框关闭）

        Args:
            by: 查找策略
            value: 查找值
            timeout: 超时时间

        Returns:
            是否成功消失
        """
        self._log("WAIT", f"等待元素消失: {by}={value}")

        start_time = time.time()
        while time.time() - start_time < timeout:
            elem = self.find_element(by, value)
            if not elem or not elem.is_displayed:
                return True
            time.sleep(0.5)

        return False

    # ==================== 属性访问 ====================

    @property
    def title(self) -> str:
        """获取当前窗口标题"""
        if self.window:
            try:
                return self.window.window_text()
            except:
                pass
        return ""

    @property
    def current_window_handle(self) -> Optional[int]:
        """当前窗口句柄"""
        return self._current_handle

    @property
    def window_handles(self) -> List[int]:
        """所有窗口句柄"""
        if self.app:
            return [w.handle for w in self.app.windows()]
        return []

    @property
    def page_source(self) -> str:
        """获取控件树（类似 HTML source）"""
        if self.window:
            try:
                return self.window.print_control_identifiers(return_text=True)
            except:
                pass
        return ""

    # ==================== 窗口操作 ====================

    def switch_to_window(self, handle: int):
        """切换到指定窗口"""
        if self.app:
            for window in self.app.windows():
                if window.handle == handle:
                    self.window = window
                    self._current_handle = handle
                    self._log("SWITCH", f"切换到窗口: {handle}")
                    return True
        return False

    def switch_to_alert(self) -> Optional[DesktopElement]:
        """
        切换到弹窗/对话框（类似 switch_to.alert）

        Returns:
            对话框元素
        """
        # 查找当前活动对话框
        try:
            # 通常对话框是顶层窗口
            dialog = self.app.top_window()
            if dialog.handle != self._current_handle:
                elem = DesktopElement(dialog.wrapper_object(), self.vnc)
                self._log("ALERT", f"找到对话框: {elem.name}")
                return elem
        except:
            pass

        return None

    def accept_alert(self):
        """接受弹窗（点击确定）"""
        dialog = self.switch_to_alert()
        if dialog:
            # 查找确定按钮
            ok_btn = (
                dialog.find_element(By.NAME, "确定")
                or dialog.find_element(By.NAME, "OK")
                or dialog.find_element(By.CONTROL_TYPE, "Button")
            )
            if ok_btn:
                asyncio.run(ok_btn.click())
                self._log("ALERT", "点击确定")

    def dismiss_alert(self):
        """取消弹窗（点击取消）"""
        dialog = self.switch_to_alert()
        if dialog:
            cancel_btn = dialog.find_element(By.NAME, "取消") or dialog.find_element(
                By.NAME, "Cancel"
            )
            if cancel_btn:
                asyncio.run(cancel_btn.click())
                self._log("ALERT", "点击取消")

    # ==================== JavaScript 执行 ====================

    def execute_script(self, script: str, *args) -> Any:
        """
        执行自动化脚本（模拟 JavaScript）

        Args:
            script: 脚本名称或代码
            *args: 参数

        支持的脚本:
            - "get_focused_element": 获取当前焦点元素
            - "scroll": 滚动窗口
            - "highlight": 高亮元素
        """
        if script == "get_focused_element":
            try:
                focused = self.window.get_focus()
                return DesktopElement(focused, self.vnc)
            except:
                return None

        elif script == "scroll":
            # 滚动窗口
            if args:
                direction = args[0]
                if direction == "down":
                    self.window.scroll(direction="down", amount="page")
                elif direction == "up":
                    self.window.scroll(direction="up", amount="page")

        elif script == "highlight":
            # 高亮元素（通过 VNC 截图标记）
            if args and self.vnc:
                elem = args[0]
                if isinstance(elem, DesktopElement) and elem.location:
                    x, y = elem.location.center
                    # 在 VNC 上画一个红色圆圈
                    # 这里可以实现高亮逻辑
                    pass

        return None

    # ==================== 截图 ====================

    def get_screenshot_as_file(self, filename: str) -> bool:
        """
        保存截图到文件

        Args:
            filename: 文件路径
        """
        try:
            self.window.capture_as_image().save(filename)
            self._log("SCREENSHOT", f"保存截图: {filename}")
            return True
        except Exception as e:
            self._log("ERROR", f"截图失败: {e}")
            return False

    def get_screenshot_as_png(self) -> bytes:
        """获取截图 PNG 数据"""
        try:
            from io import BytesIO

            img = self.window.capture_as_image()
            buffer = BytesIO()
            img.save(buffer, format="PNG")
            return buffer.getvalue()
        except:
            return b""

    # ==================== 日志 ====================

    def _log(self, action: str, message: str):
        """记录日志"""
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "action": action,
            "message": message,
        }
        self._logs.append(log_entry)
        print(f"[{action}] {message}")

    def get_log(self, log_type: str) -> List[Dict]:
        """
        获取日志

        Args:
            log_type: 日志类型 ("all", "error", "action")
        """
        if log_type == "all":
            return self._logs
        elif log_type == "error":
            return [log for log in self._logs if log["action"] == "ERROR"]
        elif log_type == "action":
            return [log for log in self._logs if log["action"] not in ["INFO", "WARN"]]
        return []

    # ==================== OCR 功能 ====================

    def find_element_by_ocr(
        self, text: str, lang: str = "chi_sim+eng"
    ) -> Optional[DesktopElement]:
        """
        通过 OCR 识别文本查找元素

        Args:
            text: 要识别的文本
            lang: 语言（中文简体 + 英文）

        Returns:
            DesktopElement 或 None
        """
        if not OCR_AVAILABLE:
            self._log("ERROR", "OCR 不可用，请安装: pip install pytesseract pillow")
            return None

        self._log("OCR", f"查找文本: {text}")

        try:
            # 截图
            screenshot = self.window.capture_as_image()

            # OCR 识别
            data = pytesseract.image_to_data(
                screenshot, lang=lang, output_type=pytesseract.Output.DICT
            )

            # 查找匹配的文本
            for i, word in enumerate(data["text"]):
                if text.lower() in word.lower():
                    x = data["left"][i]
                    y = data["top"][i]
                    w = data["width"][i]
                    h = data["height"][i]

                    # 创建一个虚拟元素
                    rect = ElementRect(x, y, w, h)
                    # 这里需要返回一个特殊处理的元素
                    self._log("OCR", f"找到文本 '{text}' 在位置 ({x}, {y})")
                    return None  # 暂时返回 None，需要进一步实现

            self._log("WARN", f"OCR 未找到文本: {text}")
            return None

        except Exception as e:
            self._log("ERROR", f"OCR 失败: {e}")
            return None

    def get_text_by_ocr(self, region: tuple = None, lang: str = "chi_sim+eng") -> str:
        """
        通过 OCR 获取屏幕文本

        Args:
            region: 区域 (x, y, width, height)，None 表示全屏
            lang: 语言

        Returns:
            识别到的文本
        """
        if not OCR_AVAILABLE:
            return ""

        try:
            if region:
                screenshot = ImageGrab.grab(bbox=region)
            else:
                screenshot = self.window.capture_as_image()

            text = pytesseract.image_to_string(screenshot, lang=lang)
            return text.strip()
        except Exception as e:
            self._log("ERROR", f"OCR 识别失败: {e}")
            return ""

    # ==================== 内部方法 ====================

    def _sync_vnc_window(self):
        """同步 VNC 窗口位置（高亮当前窗口）"""
        if self.vnc and self.window:
            try:
                rect = self.window.rectangle()
                # 可以通过 VNC 在窗口周围画框
                # 这需要 VNC 控制器支持绘图功能
                pass
            except:
                pass

    def __enter__(self):
        """上下文管理器入口"""
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """上下文管理器出口"""
        self.quit()
