"""
Visual Desktop Automation - 可视化桌面自动化
结合 VNC + Playwright + pywinauto 的完整解决方案

提供类似浏览器的 API：
- 元素定位和操作
- 对话框识别和处理
- 文本提取和 OCR
- 实时可视化反馈
"""

import asyncio
import sys
from pathlib import Path
from typing import Optional, List, Dict, Any

# 添加当前目录到路径
sys.path.insert(0, str(Path(__file__).parent))

from vnc_desktop_controller import VNCDesktopController
from desktop_driver import DesktopDriver, By
from desktop_element import DesktopElement


class VisualDesktopAutomation:
    """
    可视化桌面自动化 - 终极解决方案

    特点：
    1. 左半窗口实时显示 VNC 桌面
    2. 右半窗口可以看到 Python 代码执行
    3. 像操作浏览器一样操作桌面程序
    4. 自动识别对话框、按钮、菜单
    5. 提取文本、警告信息、日志

    使用方式：
        async with VisualDesktopAutomation() as auto:
            # 启动应用
            await auto.get("notepad")

            # 查找元素并操作
            elem = auto.find_element(By.NAME, "编辑")
            await elem.click()

            # 输入文字
            text_area = auto.find_element(By.CLASS_NAME, "Edit")
            await text_area.send_keys("Hello")

            # 获取信息
            print(auto.title)
            print(auto.get_logs())
    """

    def __init__(
        self,
        vnc_host: str = "localhost",
        vnc_port: int = 6080,
        vnc_password: str = "123456",
        window_width: int = 1920,
        window_height: int = 1080,
        backend: str = "uia",
    ):
        """
        初始化可视化桌面自动化

        Args:
            vnc_host: VNC 主机
            vnc_port: VNC 端口
            vnc_password: VNC 密码
            window_width: 浏览器窗口宽度
            window_height: 浏览器窗口高度
            backend: pywinauto 后端 (uia/win32)
        """
        # VNC 控制器（左半窗口显示）
        self.vnc = VNCDesktopController(
            vnc_host=vnc_host,
            vnc_port=vnc_port,
            vnc_password=vnc_password,
            viewport_split="left",
            window_width=window_width // 2,  # 左半屏
            window_height=window_height,
        )

        # 桌面驱动
        self.driver = DesktopDriver(backend=backend, vnc_controller=self.vnc)

        # 是否已启动
        self._started = False

        print("[*] VisualDesktopAutomation 初始化完成")

    async def start(self):
        """启动 VNC 浏览器窗口"""
        if not self._started:
            print("\n" + "=" * 60)
            print("启动可视化桌面自动化")
            print("=" * 60)
            print("\n[1] 启动 VNC 浏览器窗口（左半屏）...")
            await self.vnc.start()
            self._started = True
            print("\n✅ 可视化桌面自动化已就绪！")
            print("   - 左半窗口：VNC 桌面可视化")
            print("   - 右半窗口：代码/日志显示")

    async def stop(self):
        """停止自动化"""
        if self._started:
            print("\n[*] 停止可视化桌面自动化...")
            await self.vnc.stop()
            self.driver.quit()
            self._started = False

    # ==================== 导航 ====================

    async def get(self, app_name: str, title: str = None, wait_time: int = 5) -> bool:
        """
        启动或连接到应用程序

        Args:
            app_name: 应用名称（notepad, kicad, foxmail 等）
            title: 窗口标题
            wait_time: 等待时间

        Returns:
            是否成功
        """
        print(f"\n[GET] 启动应用: {app_name}")

        # 先通过 VNC 启动（可视化）
        if not self.driver.window:
            await self.vnc.launch_app(app_name, wait_time=wait_time)

        # 然后通过驱动连接（自动化控制）
        success = self.driver.get(app_name, title=title, wait_time=wait_time)

        if success:
            # 截图记录
            await self.vnc.screenshot(f"app_{app_name}_started")
            print(f"✅ 应用已启动并连接")
        else:
            print(f"❌ 应用启动失败")

        return success

    # ==================== 元素查找 ====================

    def find_element(self, by: str, value: str) -> Optional[DesktopElement]:
        """
        查找单个元素（类似 WebDriver.find_element）

        Args:
            by: 查找策略
            value: 查找值

        Returns:
            DesktopElement 或 None

        Example:
            elem = auto.find_element(By.NAME, "确定")
            elem = auto.find_element(By.CLASS_NAME, "Button")
        """
        print(f"\n[FIND] 查找元素: {by}='{value}'")

        elem = self.driver.find_element(by, value)

        if elem:
            print(f"✅ 找到元素: {elem}")
            # 在 VNC 上高亮显示
            if elem.location:
                x, y = elem.location.center
                # 这里可以实现高亮逻辑
        else:
            print(f"❌ 未找到元素")

        return elem

    def find_elements(self, by: str, value: str) -> List[DesktopElement]:
        """
        查找多个元素

        Args:
            by: 查找策略
            value: 查找值

        Returns:
            DesktopElement 列表
        """
        print(f"\n[FIND] 查找多个元素: {by}='{value}'")

        elems = self.driver.find_elements(by, value)
        print(f"✅ 找到 {len(elems)} 个元素")

        return elems

    # ==================== 等待 ====================

    async def wait_for_element(
        self, by: str, value: str, timeout: float = 10
    ) -> Optional[DesktopElement]:
        """
        等待元素出现

        Args:
            by: 查找策略
            value: 查找值
            timeout: 超时时间（秒）

        Returns:
            DesktopElement 或 None
        """
        print(f"\n[WAIT] 等待元素: {by}='{value}', timeout={timeout}s")

        start_time = asyncio.get_event_loop().time()
        while (asyncio.get_event_loop().time() - start_time) < timeout:
            elem = self.driver.find_element(by, value)
            if elem and elem.is_displayed:
                print(f"✅ 元素已出现")
                return elem
            await asyncio.sleep(0.5)

        print(f"❌ 等待超时")
        return None

    async def wait_for_dialog(
        self, title_contains: str = None, timeout: float = 10
    ) -> Optional[DesktopElement]:
        """
        等待对话框出现

        Args:
            title_contains: 标题包含的文字
            timeout: 超时时间

        Returns:
            对话框元素
        """
        print(f"\n[WAIT] 等待对话框: title_contains='{title_contains}'")

        start_time = asyncio.get_event_loop().time()
        while (asyncio.get_event_loop().time() - start_time) < timeout:
            # 查找对话框
            dialog = self.driver.switch_to_alert()
            if dialog:
                if (
                    title_contains is None
                    or title_contains.lower() in dialog.name.lower()
                ):
                    print(f"✅ 对话框已出现: {dialog.name}")
                    return dialog
            await asyncio.sleep(0.5)

        print(f"❌ 等待对话框超时")
        return None

    # ==================== 属性访问 ====================

    @property
    def title(self) -> str:
        """当前窗口标题"""
        return self.driver.title

    @property
    def page_source(self) -> str:
        """控件树（类似 HTML source）"""
        return self.driver.page_source

    @property
    def current_window_handle(self):
        """当前窗口句柄"""
        return self.driver.current_window_handle

    # ==================== 对话框处理 ====================

    async def accept_alert(self):
        """接受弹窗（点击确定）"""
        print("\n[ALERT] 点击确定")

        dialog = self.driver.switch_to_alert()
        if dialog:
            # 查找确定按钮
            ok_btn = (
                dialog.find_element(By.NAME, "确定")
                or dialog.find_element(By.NAME, "OK")
                or dialog.find_element(By.NAME, "是")
                or dialog.find_element(By.NAME, "Yes")
            )

            if ok_btn:
                await ok_btn.click()
                print("✅ 已点击确定")
                await self.vnc.screenshot("alert_accepted")
            else:
                print("❌ 未找到确定按钮")
        else:
            print("❌ 未找到对话框")

    async def dismiss_alert(self):
        """取消弹窗（点击取消）"""
        print("\n[ALERT] 点击取消")

        dialog = self.driver.switch_to_alert()
        if dialog:
            cancel_btn = (
                dialog.find_element(By.NAME, "取消")
                or dialog.find_element(By.NAME, "Cancel")
                or dialog.find_element(By.NAME, "否")
                or dialog.find_element(By.NAME, "No")
            )

            if cancel_btn:
                await cancel_btn.click()
                print("✅ 已点击取消")
                await self.vnc.screenshot("alert_dismissed")
            else:
                print("❌ 未找到取消按钮")

    async def get_alert_text(self) -> str:
        """获取弹窗文本"""
        dialog = self.driver.switch_to_alert()
        if dialog:
            text = dialog.text
            print(f"\n[ALERT] 弹窗文本: {text}")
            return text
        return ""

    # ==================== 菜单操作 ====================

    async def click_menu(self, *menu_path: str):
        """
        点击菜单

        Args:
            *menu_path: 菜单路径，如 ("文件", "打开")

        Example:
            await auto.click_menu("文件", "打开")
            await auto.click_menu("编辑", "复制")
        """
        print(f"\n[MENU] 点击菜单: {' -> '.join(menu_path)}")

        for i, menu_name in enumerate(menu_path):
            # 查找菜单项
            menu = self.find_element(By.NAME, menu_name)
            if menu:
                await menu.click()
                await asyncio.sleep(0.5)
            else:
                print(f"❌ 未找到菜单项: {menu_name}")
                return False

        print("✅ 菜单点击完成")
        await self.vnc.screenshot("menu_clicked")
        return True

    # ==================== 日志和信息 ====================

    def get_logs(self, log_type: str = "all") -> List[Dict]:
        """
        获取操作日志

        Args:
            log_type: 日志类型 (all, error, action)

        Returns:
            日志列表
        """
        return self.driver.get_log(log_type)

    def print_logs(self, log_type: str = "all"):
        """打印日志"""
        logs = self.get_logs(log_type)
        print("\n" + "=" * 60)
        print("操作日志")
        print("=" * 60)
        for log in logs:
            print(f"[{log['timestamp']}] [{log['action']}] {log['message']}")
        print("=" * 60)

    # ==================== 高级功能 ====================

    async def smart_click(self, text: str, by: str = By.NAME, timeout: float = 5):
        """
        智能点击 - 查找元素并点击，带重试

        Args:
            text: 元素文本
            by: 查找策略
            timeout: 超时时间
        """
        print(f"\n[SMART] 智能点击: '{text}'")

        elem = await self.wait_for_element(by, text, timeout)
        if elem:
            await elem.click()
            await self.vnc.screenshot(f"clicked_{text}")
            return True
        return False

    async def fill_form(self, data: Dict[str, str]):
        """
        填写表单

        Args:
            data: 字段名和值的字典

        Example:
            await auto.fill_form({
                "用户名": "admin",
                "密码": "123456"
            })
        """
        print(f"\n[FORM] 填写表单")

        for field_name, value in data.items():
            # 查找字段标签
            label = self.find_element(By.NAME, field_name)
            if label:
                # 查找相邻的输入框
                edit = label.find_element(By.CONTROL_TYPE, "Edit") or self.find_element(
                    By.CONTROL_TYPE, "Edit"
                )
                if edit:
                    await edit.clear()
                    await edit.send_keys(value)
                    print(f"  ✓ {field_name}: {value}")
                else:
                    print(f"  ✗ {field_name}: 未找到输入框")
            else:
                print(f"  ✗ {field_name}: 未找到标签")

        await self.vnc.screenshot("form_filled")

    async def scroll_window(self, direction: str = "down", amount: str = "page"):
        """
        滚动窗口

        Args:
            direction: 方向 (down/up)
            amount: 数量 (page/line)
        """
        self.driver.execute_script("scroll", direction)
        await asyncio.sleep(0.5)

    # ==================== 上下文管理器 ====================

    async def __aenter__(self):
        """异步上下文管理器入口"""
        await self.start()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """异步上下文管理器出口"""
        self.print_logs()
        await self.stop()


# 便捷函数
async def quick_automation(app_name: str, actions: list = None):
    """
    快速自动化执行

    Args:
        app_name: 应用名称
        actions: 操作列表，每个操作是 (method, args, kwargs) 元组

    Example:
        await quick_automation("notepad", [
            ("send_keys", ["Hello World"], {}),
            ("click_menu", ["文件", "保存"], {}),
        ])
    """
    async with VisualDesktopAutomation() as auto:
        await auto.get(app_name)

        if actions:
            for action in actions:
                method_name, args, kwargs = action
                method = getattr(auto, method_name)
                if asyncio.iscoroutinefunction(method):
                    await method(*args, **kwargs)
                else:
                    method(*args, **kwargs)

        await asyncio.sleep(3)
