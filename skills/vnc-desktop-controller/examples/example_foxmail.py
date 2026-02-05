"""
示例 3: Foxmail 自动化
启动 Foxmail 并收取邮件
"""

import asyncio
import sys
from pathlib import Path

# 添加 skill 到路径
sys.path.insert(0, str(Path(__file__).parent.parent / "scripts"))

from vnc_desktop_controller import VNCDesktopController


async def main():
    """Foxmail 自动化示例"""
    print("=" * 60)
    print("示例: Foxmail 自动化")
    print("=" * 60)

    controller = VNCDesktopController(
        viewport_split="left", window_width=1600, window_height=1000
    )

    try:
        await controller.start()

        # 启动 Foxmail
        print("\n[*] 启动 Foxmail...")
        await controller.launch_app("foxmail", wait_time=8)

        # 点击收邮件按钮（工具栏位置）
        print("\n[*] 点击收邮件按钮...")
        await controller.click(120, 80)
        await controller.wait(5)

        # 截图
        await controller.screenshot("foxmail_receiving")

        # 点击收件箱
        print("\n[*] 查看收件箱...")
        await controller.click(80, 150)
        await controller.wait(3)

        await controller.screenshot("foxmail_inbox")

        print("\n" + "=" * 60)
        print("✅ Foxmail 示例完成！")
        print("=" * 60)
        print(f"\n截图保存在: {controller.screenshot_dir}")

        # 保持运行
        print("\n保持运行中，按 Ctrl+C 结束...")
        while True:
            await asyncio.sleep(1)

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
