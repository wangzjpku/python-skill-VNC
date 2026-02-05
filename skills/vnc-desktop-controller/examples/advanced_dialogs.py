"""
高级示例 3: 对话框和警告处理
展示如何自动识别和处理各种对话框
"""

import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "scripts"))

from visual_desktop_automation import VisualDesktopAutomation
from desktop_driver import By


async def main():
    """对话框处理示例"""
    print("=" * 70)
    print("高级示例: 对话框和警告处理")
    print("=" * 70)

    async with VisualDesktopAutomation() as auto:
        # 1. 启动记事本
        print("\n[*] 启动记事本...")
        await auto.get("notepad")

        # 2. 输入一些内容
        edit = auto.find_element(By.CLASS_NAME, "Edit")
        if edit:
            await edit.send_keys("这是一个测试文档\n用于测试对话框处理")

        # 3. 触发保存对话框
        print("\n[*] 触发保存对话框...")
        await auto.click_menu("文件", "另存为")

        # 4. 等待并分析对话框
        print("\n[*] 等待对话框...")
        dialog = await auto.wait_for_dialog(timeout=5)

        if dialog:
            print(f"\n对话框信息:")
            print(f"  标题: {dialog.name}")
            print(f"  位置: {dialog.location}")

            # 获取所有子元素
            print(f"\n对话框内容:")

            # 查找所有文本
            texts = dialog.find_elements(By.CONTROL_TYPE, "Text")
            for text in texts[:5]:
                print(f"  文本: {text.name}")

            # 查找所有按钮
            buttons = dialog.find_elements(By.CONTROL_TYPE, "Button")
            print(f"\n找到 {len(buttons)} 个按钮:")
            for btn in buttons:
                print(f"  - {btn.name} (位置: {btn.location.center})")

            # 查找输入框
            edits = dialog.find_elements(By.CONTROL_TYPE, "Edit")
            print(f"\n找到 {len(edits)} 个输入框")

            if edits:
                # 输入文件名
                await edits[0].clear()
                await edits[0].send_keys("dialog_test.txt")
                print("✅ 文件名已输入")

            # 5. 取消对话框
            print("\n[*] 点击取消...")
            await auto.dismiss_alert()
            print("✅ 对话框已关闭")

        # 6. 尝试触发确认对话框
        print("\n[*] 触发退出确认对话框...")

        # 输入内容但不保存
        if edit:
            await edit.send_keys("\n\n更多未保存的内容...")

        # 直接关闭窗口（会触发保存提示）
        await auto.vnc.hotkey("alt", "f4")
        await asyncio.sleep(2)

        # 7. 处理确认对话框
        print("\n[*] 处理确认对话框...")

        confirm_dialog = await auto.wait_for_dialog(timeout=5)
        if confirm_dialog:
            print(f"确认对话框: {confirm_dialog.name}")

            # 获取对话框文本
            dialog_text = await auto.get_alert_text()
            print(f"提示文本: {dialog_text}")

            # 选择 "不保存"
            dont_save_btn = auto.find_element(By.NAME, "不保存")
            if dont_save_btn:
                await dont_save_btn.click()
                print("✅ 点击 '不保存'")
            else:
                # 尝试点击取消
                await auto.dismiss_alert()

        # 8. 打印所有操作日志
        print("\n" + "=" * 70)
        print("操作日志摘要:")
        print("=" * 70)

        logs = auto.get_logs("all")
        for log in logs[-10:]:  # 最后10条
            print(f"[{log['action']:10}] {log['message']}")

        print("\n" + "=" * 70)
        print("✅ 对话框处理示例完成！")
        print("=" * 70)
        print("\n本示例展示:")
        print("  - 等待对话框出现")
        print("  - 获取对话框信息")
        print("  - 查找对话框内的元素")
        print("  - 获取对话框文本")
        print("  - 点击确定/取消按钮")
        print("  - 完整的操作日志")


if __name__ == "__main__":
    asyncio.run(main())
