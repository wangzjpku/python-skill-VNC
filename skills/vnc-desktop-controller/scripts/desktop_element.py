"""
Desktop Element - 类似 WebElement 的桌面元素类
提供元素定位、属性获取、操作等方法
"""

from typing import Optional, List, Dict, Any, Tuple
from dataclasses import dataclass
import asyncio


@dataclass
class ElementRect:
    """元素矩形区域"""

    x: int
    y: int
    width: int
    height: int

    @property
    def center(self) -> Tuple[int, int]:
        """中心点坐标"""
        return (self.x + self.width // 2, self.y + self.height // 2)

    @property
    def top_left(self) -> Tuple[int, int]:
        """左上角坐标"""
        return (self.x, self.y)

    @property
    def bottom_right(self) -> Tuple[int, int]:
        """右下角坐标"""
        return (self.x + self.width, self.y + self.height)


class DesktopElement:
    """
    桌面元素类 - 类似 Selenium WebElement

    提供以下能力：
    - 获取元素属性（名称、文本、位置等）
    - 执行操作（点击、输入等）
    - 查找子元素
    - 获取元素状态
    """

    def __init__(self, wrapper, controller=None):
        """
        初始化桌面元素

        Args:
            wrapper: pywinauto 控件包装器
            controller: VNCDesktopController 实例（用于可视化操作）
        """
        self._wrapper = wrapper
        self._controller = controller
        self._properties = None

    @property
    def element_info(self) -> Dict[str, Any]:
        """获取元素详细信息"""
        if self._properties is None:
            self._properties = self._get_properties()
        return self._properties

    def _get_properties(self) -> Dict[str, Any]:
        """提取控件属性"""
        props = {}
        try:
            props["name"] = (
                self._wrapper.window_text()
                if hasattr(self._wrapper, "window_text")
                else ""
            )
        except:
            props["name"] = ""

        try:
            props["class_name"] = (
                self._wrapper.class_name()
                if hasattr(self._wrapper, "class_name")
                else ""
            )
        except:
            props["class_name"] = ""

        try:
            props["control_type"] = (
                self._wrapper.element_info.control_type
                if hasattr(self._wrapper, "element_info")
                else ""
            )
        except:
            props["control_type"] = ""

        try:
            props["automation_id"] = (
                self._wrapper.element_info.automation_id
                if hasattr(self._wrapper, "element_info")
                else ""
            )
        except:
            props["automation_id"] = ""

        try:
            rect = self._wrapper.rectangle()
            props["rect"] = ElementRect(
                rect.left, rect.top, rect.width(), rect.height()
            )
        except:
            props["rect"] = None

        try:
            props["is_enabled"] = (
                self._wrapper.is_enabled()
                if hasattr(self._wrapper, "is_enabled")
                else True
            )
        except:
            props["is_enabled"] = True

        try:
            props["is_visible"] = (
                self._wrapper.is_visible()
                if hasattr(self._wrapper, "is_visible")
                else True
            )
        except:
            props["is_visible"] = True

        try:
            # 尝试获取文本内容
            if hasattr(self._wrapper, "texts"):
                texts = self._wrapper.texts()
                props["text"] = texts[0] if texts else ""
            elif hasattr(self._wrapper, "window_text"):
                props["text"] = self._wrapper.window_text()
            else:
                props["text"] = ""
        except:
            props["text"] = ""

        return props

    # ==================== 属性访问 ====================

    @property
    def text(self) -> str:
        """获取元素文本"""
        return self.element_info.get("text", "")

    @property
    def name(self) -> str:
        """获取元素名称"""
        return self.element_info.get("name", "")

    @property
    def tag_name(self) -> str:
        """获取控件类型（类似 HTML tag）"""
        return self.element_info.get("control_type", "")

    @property
    def location(self) -> Optional[ElementRect]:
        """获取元素位置和大小"""
        return self.element_info.get("rect")

    @property
    def size(self) -> Tuple[int, int]:
        """获取元素大小"""
        rect = self.location
        if rect:
            return (rect.width, rect.height)
        return (0, 0)

    @property
    def is_enabled(self) -> bool:
        """元素是否可用"""
        return self.element_info.get("is_enabled", True)

    @property
    def is_displayed(self) -> bool:
        """元素是否可见"""
        return self.element_info.get("is_visible", True)

    # ==================== 操作方法 ====================

    async def click(self, double: bool = False, right: bool = False) -> bool:
        """
        点击元素

        Args:
            double: 是否双击
            right: 是否右键

        Returns:
            是否成功
        """
        try:
            # 优先使用 VNC 控制器（可视化）
            if self._controller and self.location:
                x, y = self.location.center
                if double:
                    await self._controller.double_click(x, y)
                elif right:
                    await self._controller.right_click(x, y)
                else:
                    await self._controller.click(x, y)
                return True
            else:
                # 使用 pywinauto 原生方法
                if double:
                    self._wrapper.double_click_input()
                elif right:
                    self._wrapper.right_click_input()
                else:
                    self._wrapper.click_input()
                return True
        except Exception as e:
            print(f"[错误] 点击失败: {e}")
            return False

    async def send_keys(self, keys: str, clear_first: bool = False) -> bool:
        """
        输入文字

        Args:
            keys: 要输入的文字
            clear_first: 是否先清空现有内容
        """
        try:
            if clear_first:
                self._wrapper.type_keys("^a")  # Ctrl+A 全选
                await asyncio.sleep(0.1)

            # 优先使用 VNC 控制器
            if self._controller:
                await self._controller.type(keys)
            else:
                self._wrapper.type_keys(keys, with_spaces=True)
            return True
        except Exception as e:
            print(f"[错误] 输入失败: {e}")
            return False

    def clear(self) -> bool:
        """清空输入框内容"""
        try:
            self._wrapper.type_keys("^a")  # Ctrl+A
            self._wrapper.type_keys("{DELETE}")
            return True
        except Exception as e:
            print(f"[错误] 清空失败: {e}")
            return False

    def submit(self) -> bool:
        """提交表单（按回车）"""
        try:
            self._wrapper.type_keys("{ENTER}")
            return True
        except Exception as e:
            print(f"[错误] 提交失败: {e}")
            return False

    # ==================== 查找子元素 ====================

    def find_element(self, by: str, value: str) -> Optional["DesktopElement"]:
        """
        查找单个子元素

        Args:
            by: 查找方式 ("name", "class_name", "control_type", "automation_id")
            value: 查找值

        Returns:
            DesktopElement 或 None
        """
        try:
            children = self._wrapper.children()
            for child in children:
                child_elem = DesktopElement(child, self._controller)
                info = child_elem.element_info

                if by == "name" and value.lower() in info.get("name", "").lower():
                    return child_elem
                elif (
                    by == "class_name"
                    and value.lower() in info.get("class_name", "").lower()
                ):
                    return child_elem
                elif (
                    by == "control_type"
                    and value.lower() in info.get("control_type", "").lower()
                ):
                    return child_elem
                elif by == "automation_id" and value == info.get("automation_id", ""):
                    return child_elem

            return None
        except Exception as e:
            print(f"[错误] 查找元素失败: {e}")
            return None

    def find_elements(self, by: str, value: str) -> List["DesktopElement"]:
        """
        查找多个子元素

        Args:
            by: 查找方式
            value: 查找值

        Returns:
            DesktopElement 列表
        """
        results = []
        try:
            children = self._wrapper.children()
            for child in children:
                child_elem = DesktopElement(child, self._controller)
                info = child_elem.element_info

                match = False
                if by == "name" and value.lower() in info.get("name", "").lower():
                    match = True
                elif (
                    by == "class_name"
                    and value.lower() in info.get("class_name", "").lower()
                ):
                    match = True
                elif (
                    by == "control_type"
                    and value.lower() in info.get("control_type", "").lower()
                ):
                    match = True
                elif by == "automation_id" and value == info.get("automation_id", ""):
                    match = True

                if match:
                    results.append(child_elem)

            return results
        except Exception as e:
            print(f"[错误] 查找元素失败: {e}")
            return []

    # ==================== 获取属性 ====================

    def get_attribute(self, name: str) -> Any:
        """获取指定属性"""
        return self.element_info.get(name)

    def get_property(self, name: str) -> Any:
        """获取控件属性（pywinauto 原生）"""
        try:
            if hasattr(self._wrapper, "get_properties"):
                props = self._wrapper.get_properties()
                return props.get(name)
        except:
            pass
        return None

    # ==================== 输出信息 ====================

    def __str__(self) -> str:
        """字符串表示"""
        info = self.element_info
        return f"<DesktopElement name='{info.get('name')}' type='{info.get('control_type')}' rect={info.get('rect')}>"

    def __repr__(self) -> str:
        """详细表示"""
        return self.__str__()

    def print_info(self):
        """打印元素详细信息"""
        print("=" * 60)
        print("元素信息:")
        print("=" * 60)
        for key, value in self.element_info.items():
            print(f"  {key}: {value}")
        print("=" * 60)
