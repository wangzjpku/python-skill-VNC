"""
VNC 桌面控制器 - 通过 Playwright 控制 Windows 桌面

使用方式:
    controller = VNCDesktopController()
    await controller.start()
    await controller.launch_app("kicad")
    await controller.click(400, 300)
    await controller.stop()
"""

import asyncio
import os
import json
import subprocess
import time
from datetime import datetime
from typing import Optional, Tuple, Dict, Any
from pathlib import Path

try:
    from playwright.async_api import async_playwright, Page, Browser, BrowserContext
except ImportError:
    print("[错误] 请先安装 Playwright: pip install playwright")
    print("然后运行: playwright install chromium")
    raise


class VNCDesktopController:
    """
    VNC 桌面控制器 - 像操作浏览器一样操作 Windows 桌面

    核心功能:
    - 在浏览器中实时显示 Windows 桌面
    - 使用鼠标和键盘控制桌面
    - 启动和操作应用程序
    - 截图保存操作过程
    """

    def __init__(
        self,
        vnc_host: str = "localhost",
        vnc_port: int = 6080,
        vnc_password: str = "123456",
        viewport_split: str = "left",
        window_width: int = 1600,
        window_height: int = 1000,
        auto_connect: bool = True,
        screenshot_dir: Optional[str] = None,
        headless: bool = False,
    ):
        """
        初始化 VNC 桌面控制器

        Args:
            vnc_host: VNC 服务器主机名
            vnc_port: WebSocket 端口
            vnc_password: VNC 密码
            viewport_split: 分屏模式 ("left", "right", "fullscreen")
            window_width: 浏览器窗口宽度
            window_height: 浏览器窗口高度
            auto_connect: 是否自动连接 VNC
            screenshot_dir: 截图保存目录
            headless: 是否无头模式（建议 False 以便观察）
        """
        self.vnc_host = vnc_host
        self.vnc_port = vnc_port
        self.vnc_password = vnc_password
        self.viewport_split = viewport_split
        self.window_width = window_width
        self.window_height = window_height
        self.auto_connect = auto_connect
        self.headless = headless

        # Playwright 对象
        self._playwright = None
        self._browser: Optional[Browser] = None
        self._context: Optional[BrowserContext] = None
        self._page: Optional[Page] = None

        # VNC 画布边界
        self._canvas_bounds: Optional[Dict[str, float]] = None

        # 截图目录
        if screenshot_dir:
            self.screenshot_dir = Path(screenshot_dir)
        else:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            self.screenshot_dir = Path(f"results/vnc_controller_{timestamp}")
        self.screenshot_dir.mkdir(parents=True, exist_ok=True)

        # 截图计数
        self._screenshot_count = 0

        print(f"[*] VNCDesktopController 初始化完成")
        print(f"    VNC: {vnc_host}:{vnc_port}")
        print(f"    窗口: {window_width}x{window_height}")
        print(f"    截图目录: {self.screenshot_dir}")

    async def start(self) -> bool:
        """
        启动浏览器并连接 VNC

        Returns:
            是否成功连接
        """
        print("\n" + "=" * 60)
        print("启动 VNC 桌面控制器")
        print("=" * 60)

        # 1. 启动 Playwright
        print("\n[1/4] 启动 Playwright...")
        self._playwright = await async_playwright().start()

        # 2. 启动浏览器
        print("[2/4] 启动 Chromium 浏览器...")
        self._browser = await self._playwright.chromium.launch(
            headless=self.headless,
            args=["--disable-blink-features=AutomationControlled"],
        )

        # 3. 创建上下文和页面
        print("[3/4] 创建浏览器上下文...")

        # 根据分屏模式设置窗口位置
        if self.viewport_split == "left":
            # 左半屏
            self._context = await self._browser.new_context(
                viewport={"width": self.window_width, "height": self.window_height},
                screen={"width": self.window_width, "height": self.window_height},
            )
        elif self.viewport_split == "right":
            # 右半屏
            self._context = await self._browser.new_context(
                viewport={"width": self.window_width, "height": self.window_height},
                screen={"width": self.window_width, "height": self.window_height},
            )
        else:
            # 全屏
            self._context = await self._browser.new_context(
                viewport={"width": self.window_width, "height": self.window_height}
            )

        self._page = await self._context.new_page()

        # 4. 连接 VNC
        if self.auto_connect:
            print("[4/4] 连接 VNC...")
            success = await self._connect_vnc()
            if not success:
                print("[X] VNC 连接失败")
                return False

        print("\n" + "=" * 60)
        print("✅ VNC 桌面控制器已就绪！")
        print("=" * 60)
        return True

    async def _connect_vnc(self) -> bool:
        """
        连接到 noVNC

        Returns:
            是否成功连接
        """
        novnc_url = f"http://{self.vnc_host}:{self.vnc_port}/vnc.html"

        # 构建带参数的 URL
        params = f"?host={self.vnc_host}&port={self.vnc_port}&autoconnect=true&password={self.vnc_password}&reconnect=true&resize=scale"
        full_url = novnc_url + params

        print(f"    访问: {novnc_url}")

        try:
            await self._page.goto(full_url, wait_until="networkidle", timeout=30000)
        except Exception as e:
            print(f"    [警告] 页面加载超时，继续等待... ({e})")

        # 等待连接建立
        print("    等待 VNC 连接...")
        await asyncio.sleep(3)

        # 检查是否需要手动点击连接按钮
        try:
            connect_btn = await self._page.query_selector("input#noVNC_connect_button")
            if connect_btn:
                visible = await connect_btn.is_visible()
                if visible:
                    print("    点击 Connect 按钮...")
                    await connect_btn.click()
                    await asyncio.sleep(3)
        except:
            pass

        # 等待画布加载
        for i in range(20):
            await asyncio.sleep(1)
            canvas = await self._page.query_selector("canvas#noVNC_canvas")
            if canvas:
                try:
                    box = await canvas.bounding_box()
                    if box and box["width"] > 100:
                        self._canvas_bounds = box
                        print(
                            f"    [OK] VNC 已连接，画布大小: {int(box['width'])}x{int(box['height'])}"
                        )
                        await self.screenshot("01_connected")
                        return True
                except:
                    pass

            if i % 5 == 0:
                print(f"    等待中... ({i}s)")

        print("    [警告] VNC 可能未完全连接，但将继续")
        return False

    async def stop(self):
        """关闭浏览器和连接"""
        print("\n[*] 正在关闭 VNC 桌面控制器...")

        if self._browser:
            await self._browser.close()
            self._browser = None

        if self._playwright:
            await self._playwright.stop()
            self._playwright = None

        self._page = None
        self._context = None

        print("[OK] 已关闭")

    # ==================== 鼠标控制 ====================

    async def click(self, x: int, y: int, button: str = "left") -> bool:
        """
        在指定位置点击鼠标

        Args:
            x: X 坐标（相对于 VNC 画布）
            y: Y 坐标（相对于 VNC 画布）
            button: 鼠标按钮 ("left", "right", "middle")

        Returns:
            是否成功
        """
        abs_x, abs_y = self._get_absolute_coords(x, y)
        print(f"[点击] ({x}, {y}) -> ({int(abs_x)}, {int(abs_y)}), 按钮: {button}")

        try:
            await self._page.mouse.click(abs_x, abs_y, button=button)
            return True
        except Exception as e:
            print(f"[错误] 点击失败: {e}")
            return False

    async def double_click(self, x: int, y: int) -> bool:
        """双击指定位置"""
        abs_x, abs_y = self._get_absolute_coords(x, y)
        print(f"[双击] ({x}, {y}) -> ({int(abs_x)}, {int(abs_y)})")

        try:
            await self._page.mouse.dblclick(abs_x, abs_y)
            return True
        except Exception as e:
            print(f"[错误] 双击失败: {e}")
            return False

    async def right_click(self, x: int, y: int) -> bool:
        """右键点击指定位置"""
        return await self.click(x, y, button="right")

    async def move_mouse(self, x: int, y: int) -> bool:
        """
        移动鼠标到指定位置

        Args:
            x: X 坐标
            y: Y 坐标
        """
        abs_x, abs_y = self._get_absolute_coords(x, y)

        try:
            await self._page.mouse.move(abs_x, abs_y)
            return True
        except Exception as e:
            print(f"[错误] 移动鼠标失败: {e}")
            return False

    async def drag(self, from_x: int, from_y: int, to_x: int, to_y: int) -> bool:
        """
        拖拽操作

        Args:
            from_x: 起始 X 坐标
            from_y: 起始 Y 坐标
            to_x: 目标 X 坐标
            to_y: 目标 Y 坐标
        """
        from_abs_x, from_abs_y = self._get_absolute_coords(from_x, from_y)
        to_abs_x, to_abs_y = self._get_absolute_coords(to_x, to_y)

        print(f"[拖拽] ({from_x}, {from_y}) -> ({to_x}, {to_y})")

        try:
            await self._page.mouse.move(from_abs_x, from_abs_y)
            await self._page.mouse.down()
            await asyncio.sleep(0.2)
            await self._page.mouse.move(to_abs_x, to_abs_y)
            await asyncio.sleep(0.2)
            await self._page.mouse.up()
            return True
        except Exception as e:
            print(f"[错误] 拖拽失败: {e}")
            return False

    # ==================== 键盘控制 ====================

    async def type(self, text: str, delay: int = 50) -> bool:
        """
        输入文字

        Args:
            text: 要输入的文字
            delay: 每个字符之间的延迟（毫秒）
        """
        print(f"[输入] '{text}' (delay: {delay}ms)")

        try:
            await self._page.keyboard.type(text, delay=delay)
            return True
        except Exception as e:
            print(f"[错误] 输入失败: {e}")
            return False

    async def press(self, key: str) -> bool:
        """
        按下并释放按键

        Args:
            key: 按键名 ("enter", "esc", "meta", "control", "alt", "shift", "tab", etc.)
        """
        print(f"[按键] {key}")

        try:
            await self._page.keyboard.press(key)
            return True
        except Exception as e:
            print(f"[错误] 按键失败: {e}")
            return False

    async def hotkey(self, *keys: str) -> bool:
        """
        组合键操作

        Args:
            *keys: 按键序列，如 hotkey("ctrl", "o")

        Example:
            await controller.hotkey("ctrl", "o")  # Ctrl+O
            await controller.hotkey("ctrl", "shift", "s")  # Ctrl+Shift+S
            await controller.hotkey("alt", "f4")  # Alt+F4
        """
        print(f"[组合键] {' + '.join(keys)}")

        try:
            # 按下所有键
            for key in keys:
                await self._page.keyboard.down(key)
                await asyncio.sleep(0.05)

            # 释放所有键（逆序）
            for key in reversed(keys):
                await self._page.keyboard.up(key)
                await asyncio.sleep(0.05)

            return True
        except Exception as e:
            print(f"[错误] 组合键失败: {e}")
            return False

    async def hold_key(self, key: str) -> bool:
        """按住某个键不放"""
        print(f"[按住] {key}")
        try:
            await self._page.keyboard.down(key)
            return True
        except Exception as e:
            print(f"[错误] 按住键失败: {e}")
            return False

    async def release_key(self, key: str) -> bool:
        """释放某个键"""
        print(f"[释放] {key}")
        try:
            await self._page.keyboard.up(key)
            return True
        except Exception as e:
            print(f"[错误] 释放键失败: {e}")
            return False

    # ==================== 应用控制 ====================

    async def launch_app(self, app_name: str, wait_time: int = 8) -> bool:
        """
        从开始菜单启动应用程序

        Args:
            app_name: 应用名称（如 "kicad", "notepad", "foxmail"）
            wait_time: 等待应用启动的时间（秒）
        """
        print(f"\n[启动应用] {app_name}")

        # 1. 按 Win 键打开开始菜单
        await self.press("meta")
        await self.wait(1.5)

        # 2. 输入应用名称
        await self.type(app_name)
        await self.wait(2)

        # 3. 按回车启动
        await self.press("enter")

        # 4. 等待应用启动
        print(f"    等待 {wait_time} 秒...")
        await self.wait(wait_time)

        await self.screenshot(f"app_{app_name}_launched")
        print(f"[OK] {app_name} 已启动")
        return True

    async def launch_app_from_desktop(self, app_name: str) -> bool:
        """
        从桌面启动应用程序（双击桌面图标）

        Args:
            app_name: 应用名称（桌面图标名称）
        """
        print(f"\n[从桌面启动] {app_name}")

        # 显示桌面
        await self.hotkey("win", "d")
        await self.wait(1)

        # TODO: 实现桌面图标识别和点击
        # 这需要图像识别来定位图标位置
        print("[!] 桌面启动功能需要图像识别支持")
        return False

    async def focus_window(self, window_title: str) -> bool:
        """
        通过 Alt+Tab 切换到指定窗口

        Args:
            window_title: 窗口标题关键词
        """
        print(f"\n[聚焦窗口] {window_title}")

        # 使用 Alt+Tab 切换窗口
        await self.hold_key("alt")
        await self.press("tab")
        await self.release_key("alt")
        await self.wait(1)

        # TODO: 实现窗口标题识别
        print("[!] 窗口聚焦功能需要额外实现")
        return True

    # ==================== 辅助功能 ====================

    async def screenshot(self, filename: Optional[str] = None) -> str:
        """
        截图保存

        Args:
            filename: 文件名（不含扩展名），如为 None 则自动生成

        Returns:
            截图文件的完整路径
        """
        if filename is None:
            self._screenshot_count += 1
            filename = f"screenshot_{self._screenshot_count:03d}"

        filepath = self.screenshot_dir / f"{filename}.png"

        try:
            await self._page.screenshot(path=str(filepath), full_page=True)
            print(f"[截图] {filepath.name}")
            return str(filepath)
        except Exception as e:
            print(f"[错误] 截图失败: {e}")
            return ""

    async def wait(self, seconds: float):
        """
        等待指定时间

        Args:
            seconds: 等待秒数
        """
        await asyncio.sleep(seconds)

    def get_canvas_bounds(self) -> Optional[Dict[str, float]]:
        """
        获取 VNC 画布的边界信息

        Returns:
            包含 x, y, width, height 的字典
        """
        return self._canvas_bounds

    def is_connected(self) -> bool:
        """
        检查是否已连接 VNC

        Returns:
            是否已连接
        """
        return self._page is not None and self._canvas_bounds is not None

    # ==================== 内部方法 ====================

    def _get_absolute_coords(self, x: int, y: int) -> Tuple[float, float]:
        """
        将相对坐标转换为绝对坐标

        Args:
            x: 相对于 VNC 画布的 X 坐标
            y: 相对于 VNC 画布的 Y 坐标

        Returns:
            (绝对 X, 绝对 Y)
        """
        if self._canvas_bounds:
            abs_x = self._canvas_bounds["x"] + x
            abs_y = self._canvas_bounds["y"] + y
            return abs_x, abs_y
        else:
            # 如果不知道画布边界，假设从窗口原点开始
            return float(x), float(y)

    async def __aenter__(self):
        """异步上下文管理器入口"""
        await self.start()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """异步上下文管理器出口"""
        await self.stop()


# ==================== 快捷函数 ====================


async def quick_launch(app_name: str, action=None, screenshot_prefix: str = None):
    """
    快速启动应用并执行操作的便捷函数

    Args:
        app_name: 应用名称
        action: 可选的异步函数，接收 controller 作为参数
        screenshot_prefix: 截图文件名前缀

    Example:
        # 简单启动
        await quick_launch("notepad")

        # 启动并执行操作
        async def write_text(controller):
            await controller.type("Hello World!")

        await quick_launch("notepad", write_text)
    """
    controller = VNCDesktopController()

    try:
        await controller.start()
        await controller.launch_app(app_name)

        if action:
            await action(controller)

        if screenshot_prefix:
            await controller.screenshot(screenshot_prefix)

        await controller.wait(3)

    finally:
        await controller.stop()


# ==================== 命令行入口 ====================

if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="VNC 桌面控制器")
    parser.add_argument("--app", type=str, help="要启动的应用名称")
    parser.add_argument("--host", type=str, default="localhost", help="VNC 主机")
    parser.add_argument("--port", type=int, default=6080, help="VNC 端口")
    parser.add_argument("--password", type=str, default="123456", help="VNC 密码")
    parser.add_argument("--headless", action="store_true", help="无头模式")

    args = parser.parse_args()

    async def main():
        controller = VNCDesktopController(
            vnc_host=args.host,
            vnc_port=args.port,
            vnc_password=args.password,
            headless=args.headless,
        )

        await controller.start()

        if args.app:
            await controller.launch_app(args.app)
            await controller.wait(5)

        print("\n按 Ctrl+C 结束...")
        try:
            while True:
                await asyncio.sleep(1)
        except KeyboardInterrupt:
            pass

        await controller.stop()

    asyncio.run(main())
