"""
高级示例 2: KiCad PCB 自动化
展示如何处理复杂的 GUI 应用程序
"""

import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "scripts"))

from visual_desktop_automation import VisualDesktopAutomation
from desktop_driver import By


async def main():
    """KiCad 自动化示例"""
    print("=" * 70)
    print("高级示例: KiCad PCB 自动化")
    print("=" * 70)

    async with VisualDesktopAutomation(window_width=1920, window_height=1080) as auto:
        # 1. 启动 KiCad
        print("\n[*] 启动 KiCad...")
        await auto.get("kicad", wait_time=10)

        print(f"窗口标题: {auto.title}")

        # 2. 查找主界面元素
        print("\n[*] 分析主界面...")

        # 获取所有可点击元素
        buttons = auto.find_elements(By.CONTROL_TYPE, "Button")
        print(f"找到 {len(buttons)} 个按钮")

        for btn in buttons[:5]:
            print(f"  - {btn.name}: {btn.location}")

        # 3. 尝试打开 PCB Editor
        print("\n[*] 尝试打开 PCB Editor...")

        # 查找 PCB Editor 按钮
        pcb_btn = auto.find_element(By.NAME, "PCB Editor")
        if pcb_btn:
            await pcb_btn.click()
            await asyncio.sleep(5)
        else:
            # 如果没找到，通过 VNC 点击坐标
            await auto.vnc.click(400, 250)
            await asyncio.sleep(5)

        # 4. 操作菜单
        print("\n[*] 操作菜单...")

        # 尝试点击文件菜单
        await auto.click_menu("文件")
        await asyncio.sleep(1)

        # 5. 查找工具栏
        print("\n[*] 查找工具栏...")

        toolbars = auto.find_elements(By.CONTROL_TYPE, "ToolBar")
        print(f"找到 {len(toolbars)} 个工具栏")

        for toolbar in toolbars:
            print(f"\n工具栏: {toolbar.name}")
            # 查找工具栏内的按钮
            toolbar_buttons = toolbar.find_elements(By.CONTROL_TYPE, "Button")
            for btn in toolbar_buttons[:3]:
                print(f"  - {btn.name}")

        # 6. 尝试运行 DRC
        print("\n[*] 尝试运行 DRC...")

        # 通过菜单访问
        try:
            await auto.click_menu("检查", "设计规则检查")
            await asyncio.sleep(3)

            # 等待 DRC 对话框
            drc_dialog = await auto.wait_for_dialog(timeout=5)
            if drc_dialog:
                print(f"DRC 对话框: {drc_dialog.name}")

                # 查找 "运行 DRC" 按钮
                run_btn = auto.find_element(By.NAME, "运行 DRC")
                if run_btn:
                    await run_btn.click()
                    await asyncio.sleep(5)

                    # 获取结果
                    result_text = auto.get_page_text()
                    print(f"DRC 结果: {result_text[:500]}")

                # 关闭对话框
                await auto.dismiss_alert()
        except Exception as e:
            print(f"DRC 操作失败: {e}")

        # 7. 打印控件树
        print("\n[*] 控件树信息...")
        tree = auto.page_source
        print(f"控件树大小: {len(tree)} 字符")

        # 8. 保存截图
        await asyncio.sleep(3)

        print("\n" + "=" * 70)
        print("✅ KiCad 自动化完成！")
        print("=" * 70)


if __name__ == "__main__":
    asyncio.run(main())
