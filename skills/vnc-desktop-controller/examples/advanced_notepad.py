"""
高级示例 1: 记事本完整操作
展示如何使用 VisualDesktopAutomation 进行完整的浏览器式操作
"""

import asyncio
import sys
from pathlib import Path

# 添加路径
sys.path.insert(0, str(Path(__file__).parent.parent / "scripts"))

from visual_desktop_automation import VisualDesktopAutomation
from desktop_driver import By


async def main():
    """记事本完整操作示例"""
    print("=" * 70)
    print("高级示例: 记事本完整操作（浏览器式 API）")
    print("=" * 70)
    print("\n本示例展示:")
    print("  1. 启动应用")
    print("  2. 查找元素（按钮、菜单、编辑框）")
    print("  3. 获取元素属性（位置、文本、状态）")
    print("  4. 执行操作（点击、输入）")
    print("  5. 处理对话框")
    print("  6. 获取操作日志")
    print("\n")

    # 使用上下文管理器自动管理生命周期
    async with VisualDesktopAutomation() as auto:
        # ========== 1. 启动应用 ==========
        print("\n" + "=" * 70)
        print("步骤 1: 启动记事本")
        print("=" * 70)

        await auto.get("notepad", wait_time=3)

        # 获取窗口信息
        print(f"\n窗口标题: {auto.title}")
        print(f"窗口句柄: {auto.current_window_handle}")

        # ========== 2. 查找编辑区域 ==========
        print("\n" + "=" * 70)
        print("步骤 2: 查找编辑区域")
        print("=" * 70)

        # 通过类名查找编辑框
        edit_area = auto.find_element(By.CLASS_NAME, "Edit")

        if edit_area:
            print(f"\n元素信息:")
            print(f"  名称: {edit_area.name}")
            print(f"  类型: {edit_area.tag_name}")
            print(f"  位置: {edit_area.location}")
            print(f"  大小: {edit_area.size}")
            print(f"  是否可用: {edit_area.is_enabled}")
            print(f"  是否可见: {edit_area.is_displayed}")

        # ========== 3. 输入文字 ==========
        print("\n" + "=" * 70)
        print("步骤 3: 输入文字")
        print("=" * 70)

        if edit_area:
            text = """Hello, Visual Desktop Automation!

这是一个高级示例，展示类似浏览器的 API：

1. find_element(By.NAME, "xxx") - 查找元素
2. element.click() - 点击元素  
3. element.send_keys("xxx") - 输入文字
4. driver.title - 获取标题
5. get_logs() - 获取操作日志

就像操作浏览器一样操作桌面程序！
"""
            await edit_area.send_keys(text)
            print("✅ 文字输入完成")

        # ========== 4. 操作菜单 ==========
        print("\n" + "=" * 70)
        print("步骤 4: 操作菜单")
        print("=" * 70)

        # 点击文件菜单
        await auto.click_menu("文件", "另存为")

        # 等待保存对话框
        await asyncio.sleep(2)

        # ========== 5. 处理对话框 ==========
        print("\n" + "=" * 70)
        print("步骤 5: 处理保存对话框")
        print("=" * 70)

        # 查找保存对话框
        save_dialog = await auto.wait_for_dialog(timeout=5)

        if save_dialog:
            print(f"\n对话框信息:")
            print(f"  标题: {save_dialog.name}")

            # 获取对话框文本
            dialog_text = await auto.get_alert_text()
            print(f"  文本: {dialog_text}")

            # 查找文件名输入框
            filename_input = auto.find_element(By.CLASS_NAME, "Edit")
            if filename_input:
                await filename_input.clear()
                await filename_input.send_keys("test_document.txt")
                print("✅ 文件名已输入")

            # 点击保存按钮
            await auto.accept_alert()

        # ========== 6. 打印控件树 ==========
        print("\n" + "=" * 70)
        print("步骤 6: 控件树（类似 HTML DOM）")
        print("=" * 70)

        # 获取控件树
        control_tree = auto.page_source
        print(f"\n控件树长度: {len(control_tree)} 字符")
        print("\n前 1000 字符:")
        print(control_tree[:1000])

        # ========== 7. 查找所有按钮 ==========
        print("\n" + "=" * 70)
        print("步骤 7: 查找所有按钮")
        print("=" * 70)

        buttons = auto.find_elements(By.CONTROL_TYPE, "Button")
        print(f"\n找到 {len(buttons)} 个按钮:")
        for i, btn in enumerate(buttons[:5]):  # 只显示前5个
            print(f"  [{i + 1}] {btn.name} - 位置: {btn.location}")

        # ========== 8. 智能点击 ==========
        print("\n" + "=" * 70)
        print("步骤 8: 智能点击 '取消' 按钮")
        print("=" * 70)

        # 智能点击会自动查找并点击
        await auto.smart_click("取消", By.NAME)

        # ========== 9. 等待并截图 ==========
        print("\n" + "=" * 70)
        print("步骤 9: 等待并截图")
        print("=" * 70)

        await asyncio.sleep(3)
        print("✅ 最终截图已保存")

        # ========== 10. 打印日志 ==========
        print("\n" + "=" * 70)
        print("步骤 10: 操作日志")
        print("=" * 70)

        auto.print_logs()

        print("\n" + "=" * 70)
        print("✅ 示例完成！")
        print("=" * 70)
        print("\n你可以看到:")
        print("  - 左半窗口：VNC 实时显示操作过程")
        print("  - 右半窗口：Python 代码和日志输出")
        print("  - 完整日志：记录了每一步操作")


if __name__ == "__main__":
    asyncio.run(main())
