"""
示例 1: 记事本自动化
打开记事本并输入一段文字
"""

import asyncio
import sys
from pathlib import Path

# 添加 skill 到路径
sys.path.insert(0, str(Path(__file__).parent.parent / "scripts"))

from vnc_desktop_controller import VNCDesktopController


async def main():
    """记事本自动化示例"""
    print("=" * 60)
    print("示例: 记事本自动化")
    print("=" * 60)

    # 创建控制器
    controller = VNCDesktopController(
        viewport_split="left",  # 左半窗口显示 VNC
        window_width=1600,
        window_height=1000,
    )

    try:
        # 启动并连接
        print("\n[*] 启动 VNC 桌面控制器...")
        await controller.start()

        # 启动记事本
        print("\n[*] 启动记事本...")
        await controller.launch_app("notepad", wait_time=3)

        # 输入文字
        print("\n[*] 输入文字...")
        text = """Hello, VNC Desktop Controller!

这是一个自动化测试示例。
通过 Playwright + VNC 控制 Windows 桌面。

功能特点:
1. 可视化操作 - 实时看到控制过程
2. 浏览器式 API - 熟悉的 click、type、press
3. 应用自动化 - 控制任意 Windows 程序

操作完成！
"""
        await controller.type(text, delay=30)
        await controller.wait(2)

        # 截图保存
        await controller.screenshot("notepad_demo_complete")

        print("\n" + "=" * 60)
        print("✅ 示例完成！")
        print("=" * 60)
        print(f"\n截图保存在: {controller.screenshot_dir}")
        print("\n按 Ctrl+C 结束，或等待 10 秒后自动关闭...")

        await controller.wait(10)

    except KeyboardInterrupt:
        print("\n[!] 用户中断")
    except Exception as e:
        print(f"\n[错误] {e}")
        import traceback

        traceback.print_exc()
    finally:
        await controller.stop()


if __name__ == "__main__":
    asyncio.run(main())
