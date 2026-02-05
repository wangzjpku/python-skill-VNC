"""
Playwright + VNC-in-Browser Controller
通过 Playwright 控制浏览器内的 VNC 客户端，实现浏览器即桌面

架构:
    Playwright -> 浏览器 -> noVNC客户端 -> VNC服务器 -> 桌面程序
"""

import asyncio
import time
import base64
from typing import Optional, Dict, List, Tuple, Union, Any
from dataclasses import dataclass
from pathlib import Path

from playwright.async_api import async_playwright, Page, Browser, BrowserContext


@dataclass
class VNCConfig:
    """VNC 配置"""

    host: str = "localhost"
    port: int = 5900
    password: str = ""
    websocket_port: int = 6080
    novnc_path: str = "/vnc.html"
    scale: float = 1.0


class VNCBridge:
    """
    VNC 桥接器 - 通过 Playwright 操作浏览器内的 VNC
    """

    def __init__(self, page: Page, config: VNCConfig):
        self.page = page
        self.config = config
        self._initialized = False

    async def initialize(self):
        """初始化 VNC 连接"""
        novnc_url = f"http://{self.config.host}:{self.config.websocket_port}{self.config.novnc_path}"
        novnc_url += f"?host={self.config.host}&port={self.config.websocket_port}"

        if self.config.password:
            novnc_url += f"&password={self.config.password}"

        print(f"[*] Opening noVNC: {novnc_url}")
        await self.page.goto(novnc_url)
        await self.page.wait_for_timeout(3000)

        await self._inject_vnc_controller()
        self._initialized = True
        print("[*] VNC bridge initialized")

    async def _inject_vnc_controller(self):
        """注入 JavaScript 控制器"""
        vnc_controller_js = """
        window.vncController = {
            getRFB: function() {
                return window.rfb || document.querySelector('canvas')?._rfb;
            },
            
            sendMouse: function(x, y, button, action) {
                const rfb = this.getRFB();
                if (!rfb) return false;
                
                if (action === 'down') {
                    rfb.mouseButtonMask |= button;
                } else if (action === 'up') {
                    rfb.mouseButtonMask &= ~button;
                }
                
                rfb.sendMouse(x, y, rfb.mouseButtonMask);
                return true;
            },
            
            click: function(x, y, button = 0) {
                this.sendMouse(x, y, 1 << button, 'down');
                setTimeout(() => this.sendMouse(x, y, 1 << button, 'up'), 50);
                return true;
            },
            
            doubleClick: function(x, y, button = 0) {
                this.click(x, y, button);
                setTimeout(() => this.click(x, y, button), 100);
                return true;
            },
            
            drag: function(x1, y1, x2, y2, button = 0) {
                this.sendMouse(x1, y1, 1 << button, 'down');
                setTimeout(() => {
                    this.sendMouse(x2, y2, 1 << button, 'move');
                    setTimeout(() => this.sendMouse(x2, y2, 0, 'up'), 50);
                }, 50);
                return true;
            },
            
            sendKey: function(key, down) {
                const rfb = this.getRFB();
                if (!rfb) return false;
                rfb.sendKey(key, down);
                return true;
            },
            
            sendText: function(text) {
                const rfb = this.getRFB();
                if (!rfb) return false;
                
                for (let char of text) {
                    const code = char.charCodeAt(0);
                    rfb.sendKey(code, true);
                    rfb.sendKey(code, false);
                }
                return true;
            },
            
            hotkey: function(...keys) {
                const rfb = this.getRFB();
                if (!rfb) return false;
                
                const keyMap = {
                    'ctrl': 0xFFE3, 'control': 0xFFE3,
                    'alt': 0xFFE9,
                    'shift': 0xFFE1,
                    'meta': 0xFFEB, 'win': 0xFFEB, 'cmd': 0xFFEB,
                    'enter': 0xFF0D, 'return': 0xFF0D,
                    'esc': 0xFF1B, 'escape': 0xFF1B,
                    'tab': 0xFF09,
                    'space': 0x0020,
                    'backspace': 0xFF08,
                    'delete': 0xFFFF,
                    'up': 0xFF52, 'down': 0xFF54,
                    'left': 0xFF51, 'right': 0xFF53,
                    'home': 0xFF50, 'end': 0xFF57,
                    'pageup': 0xFF55, 'pagedown': 0xFF56,
                };
                
                const codes = keys.map(k => {
                    const lower = k.toLowerCase();
                    if (keyMap[lower]) return keyMap[lower];
                    if (k.length === 1) return k.charCodeAt(0);
                    return 0;
                }).filter(c => c !== 0);
                
                codes.forEach(code => rfb.sendKey(code, true));
                
                setTimeout(() => {
                    codes.reverse().forEach(code => rfb.sendKey(code, false));
                }, 100);
                
                return true;
            },
            
            getCanvasInfo: function() {
                const canvas = document.querySelector('canvas');
                if (!canvas) return null;
                
                const rect = canvas.getBoundingClientRect();
                return {
                    width: canvas.width,
                    height: canvas.height,
                    displayWidth: rect.width,
                    displayHeight: rect.height,
                    scaleX: canvas.width / rect.width,
                    scaleY: canvas.height / rect.height
                };
            },
            
            screenshot: function() {
                const canvas = document.querySelector('canvas');
                if (!canvas) return null;
                return canvas.toDataURL('image/png');
            },
            
            isConnected: function() {
                const rfb = this.getRFB();
                return rfb ? rfb._rfbConnectionState === 'connected' : false;
            }
        };
        console.log('VNC Controller injected');
        """

        await self.page.add_init_script(vnc_controller_js)
        await self.page.evaluate(vnc_controller_js)

        for _ in range(10):
            is_connected = await self.page.evaluate(
                "() => window.vncController?.isConnected() || false"
            )
            if is_connected:
                print("[*] VNC connected")
                break
            await self.page.wait_for_timeout(1000)

    async def click(self, x: int, y: int, button: int = 0):
        """点击坐标"""
        result = await self.page.evaluate(
            "([x, y, btn]) => window.vncController.click(x, y, btn)", [x, y, button]
        )
        await self.page.wait_for_timeout(100)
        return result

    async def double_click(self, x: int, y: int, button: int = 0):
        """双击坐标"""
        result = await self.page.evaluate(
            "([x, y, btn]) => window.vncController.doubleClick(x, y, btn)",
            [x, y, button],
        )
        await self.page.wait_for_timeout(200)
        return result

    async def right_click(self, x: int, y: int):
        """右键点击"""
        return await self.click(x, y, button=2)

    async def drag(self, x1: int, y1: int, x2: int, y2: int, button: int = 0):
        """拖拽"""
        result = await self.page.evaluate(
            "([x1, y1, x2, y2, btn]) => window.vncController.drag(x1, y1, x2, y2, btn)",
            [x1, y1, x2, y2, button],
        )
        await self.page.wait_for_timeout(300)
        return result

    async def type_text(self, text: str):
        """输入文本"""
        result = await self.page.evaluate(
            "(text) => window.vncController.sendText(text)", text
        )
        await self.page.wait_for_timeout(len(text) * 50)
        return result

    async def press_key(self, key: str):
        """按下单个按键"""
        result = await self.page.evaluate(
            "(key) => window.vncController.hotkey(key)", key
        )
        await self.page.wait_for_timeout(100)
        return result

    async def hotkey(self, *keys: str):
        """组合键"""
        result = await self.page.evaluate(
            "(keys) => window.vncController.hotkey(...keys)", list(keys)
        )
        await self.page.wait_for_timeout(200)
        return result

    async def screenshot(self) -> Optional[bytes]:
        """截图 VNC 画面"""
        data_url = await self.page.evaluate("() => window.vncController.screenshot()")
        if data_url and data_url.startswith("data:image/png;base64,"):
            base64_data = data_url.split(",")[1]
            return base64.b64decode(base64_data)
        return None

    async def get_canvas_info(self) -> Optional[Dict]:
        """获取画布信息"""
        return await self.page.evaluate("() => window.vncController.getCanvasInfo()")


class PlaywrightVNCController:
    """
    Playwright + VNC 混合控制器
    """

    def __init__(
        self,
        vnc_config: Optional[VNCConfig] = None,
        browser_type: str = "chromium",
        headless: bool = False,
        viewport: Optional[Dict[str, int]] = None,
    ):
        self.vnc_config = vnc_config or VNCConfig()
        self.browser_type = browser_type
        self.headless = headless
        self.viewport = viewport or {"width": 1400, "height": 900}

        self._playwright = None
        self._browser: Optional[Browser] = None
        self._context: Optional[BrowserContext] = None

        self._pages: Dict[str, Page] = {}
        self._vnc_page: Optional[Page] = None
        self._vnc_bridge: Optional[VNCBridge] = None

        print(f"[*] PlaywrightVNCController initialized")
        print(f"    Browser: {browser_type}, Headless: {headless}")
        print(f"    VNC: {self.vnc_config.host}:{self.vnc_config.port}")

    async def start(self):
        """启动控制器"""
        print("[*] Starting Playwright VNC controller...")

        self._playwright = await async_playwright().start()

        if self.browser_type == "chromium":
            self._browser = await self._playwright.chromium.launch(
                headless=self.headless
            )
        elif self.browser_type == "firefox":
            self._browser = await self._playwright.firefox.launch(
                headless=self.headless
            )
        elif self.browser_type == "webkit":
            self._browser = await self._playwright.webkit.launch(headless=self.headless)

        if not self._browser:
            raise RuntimeError("Failed to launch browser")

        # Create context with proper viewport
        self._context = await self._browser.new_context(
            viewport={
                "width": int(self.viewport["width"]),
                "height": int(self.viewport["height"]),
            },
            record_video_dir="./videos" if not self.headless else None,
        )

        if not self._context:
            raise RuntimeError("Failed to create browser context")

        self._vnc_page = await self._context.new_page()
        self._pages["vnc"] = self._vnc_page

        self._vnc_bridge = VNCBridge(self._vnc_page, self.vnc_config)
        await self._vnc_bridge.initialize()

        print("[*] Controller started")
        return self

    async def stop(self):
        """停止控制器"""
        print("[*] Stopping controller...")

        if self._context:
            await self._context.close()
        if self._browser:
            await self._browser.close()
        if self._playwright:
            await self._playwright.stop()

        print("[*] Controller stopped")

    async def __aenter__(self):
        await self.start()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.stop()

    # ==================== Browser Page Management ====================

    async def new_page(self, name: Optional[str] = None) -> Page:
        """Create new page"""
        if not self._context:
            raise RuntimeError("Browser context not initialized. Call start() first.")
        page = await self._context.new_page()
        if name:
            self._pages[name] = page
        return page

    def get_page(self, name: str = "vnc") -> Optional[Page]:
        """Get page by name"""
        return self._pages.get(name)

    @property
    def vnc_page(self) -> Optional[Page]:
        """Get VNC page"""
        return self._vnc_page

    @property
    def browser_context(self) -> Optional[BrowserContext]:
        """Get browser context"""
        return self._context

    # ==================== VNC Desktop Control ====================

    @property
    def vnc(self) -> Optional[VNCBridge]:
        """Get VNC bridge"""
        return self._vnc_bridge

    async def vnc_click(self, x: int, y: int):
        """VNC click"""
        if self._vnc_bridge:
            return await self._vnc_bridge.click(x, y)

    async def vnc_double_click(self, x: int, y: int):
        """VNC double click"""
        if self._vnc_bridge:
            return await self._vnc_bridge.double_click(x, y)

    async def vnc_right_click(self, x: int, y: int):
        """VNC right click"""
        if self._vnc_bridge:
            return await self._vnc_bridge.right_click(x, y)

    async def vnc_drag(self, x1: int, y1: int, x2: int, y2: int):
        """VNC drag"""
        if self._vnc_bridge:
            return await self._vnc_bridge.drag(x1, y1, x2, y2)

    async def vnc_type(self, text: str):
        """VNC type text"""
        if self._vnc_bridge:
            return await self._vnc_bridge.type_text(text)

    async def vnc_press_key(self, key: str):
        """VNC press single key"""
        if self._vnc_bridge:
            return await self._vnc_bridge.press_key(key)

    async def vnc_hotkey(self, *keys: str):
        """VNC hotkey"""
        if self._vnc_bridge:
            return await self._vnc_bridge.hotkey(*keys)

    async def vnc_screenshot(self, path: Optional[str] = None) -> Optional[bytes]:
        """VNC screenshot"""
        if self._vnc_bridge:
            data = await self._vnc_bridge.screenshot()
            if path and data:
                Path(path).write_bytes(data)
            return data
        return None

    async def vnc_wait(self, ms: int):
        """VNC wait"""
        if self._vnc_page:
            await self._vnc_page.wait_for_timeout(ms)

    # ==================== Advanced Features ====================

    async def switch_to_vnc(self):
        """Switch to VNC page"""
        if self._vnc_page:
            await self._vnc_page.bring_to_front()

    async def execute_in_browser(self, js_code: str, page_name: str = "vnc"):
        """Execute JavaScript in browser"""
        page = self.get_page(page_name)
        if page:
            return await page.evaluate(js_code)


# ==================== Convenience Functions ====================


async def create_vnc_session(
    vnc_host: str = "localhost",
    vnc_port: int = 5900,
    vnc_password: str = "",
    novnc_port: int = 6080,
    headless: bool = False,
):
    """Quickly create VNC session"""
    config = VNCConfig(
        host=vnc_host, port=vnc_port, password=vnc_password, websocket_port=novnc_port
    )

    controller = PlaywrightVNCController(vnc_config=config, headless=headless)

    await controller.start()
    return controller


if __name__ == "__main__":

    async def demo():
        async with PlaywrightVNCController() as ctrl:
            web_page = await ctrl.new_page("web")
            await web_page.goto("https://www.google.com")

            await ctrl.switch_to_vnc()
            await ctrl.vnc_click(100, 100)
            await ctrl.vnc_type("Hello from VNC!")
            await ctrl.vnc_hotkey("ctrl", "alt", "t")

            await ctrl.vnc_screenshot("vnc_screenshot.png")

            await asyncio.sleep(5)

    asyncio.run(demo())
