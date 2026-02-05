"""
示例 2: KiCad 自动化
启动 KiCad 并执行基本操作
"""

import asyncio
import sys
from pathlib import Path

# 添加 skill 到路径
sys.path.insert(0, str(Path(__file__).parent.parent / "scripts"))

from vnc_desktop_controller import VNCDesktopController


async def main():
    """KiCad 自动化示例"""
    print("=" * 60)
    print("示例: KiCad 自动化")
    print("=" * 60)

    controller = VNCDesktopController(
        viewport_split="left", window_width=1920, window_height=1080
    )

    try:
        await controller.start()

        # 启动 KiCad
        print("\n[*] 启动 KiCad...")
        await controller.launch_app("kicad", wait_time=10)

        # 点击 PCB Editor（假设在右侧）
        print("\n[*] 打开 PCB Editor...")
        await controller.click(400, 250)
        await controller.wait(5)

        # 截图
        await controller.screenshot("kicad_pcb_editor")

        # 打开文件菜单
        print("\n[*] 测试菜单操作...")
        await controller.click(45, 70)  # File 菜单
        await controller.wait(1)
        await controller.screenshot("kicad_file_menu")

        # 按 Escape 关闭菜单
        await controller.press("esc")
        await controller.wait(1)

        print("\n" + "=" * 60)
        print("✅ KiCad 示例完成！")
        print("=" * 60)
        print(f"\n截图保存在: {controller.screenshot_dir}")

        # 保持运行以便观察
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
