#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Foxmail 自动化测试 - 使用 Playwright + VNC 打开 Foxmail 并收取邮件

测试步骤：
1. 连接 VNC
2. 打开 Foxmail
3. 等待邮件收取
4. 截图查看结果
"""

import asyncio
import socket
import sys
import time
from pathlib import Path

# Add script path
scripts_dir = Path(__file__).parent.parent / "scripts"
sys.path.insert(0, str(scripts_dir))

from playwright_vnc_controller import PlaywrightVNCController, VNCConfig


def check_vnc_server():
    """Check if VNC server is running"""
    print("\n[Step 1/6] Checking VNC server...")

    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    result = sock.connect_ex(("localhost", 6080))
    sock.close()

    if result == 0:
        print("   VNC server found on localhost:6080")
        return True
    else:
        print("   VNC server not found!")
        print("\n   Please start VNC server:")
        print(
            "   docker run -d --name vnc-server -p 5900:5900 -p 6080:6080 -e VNC_PW=password theasp/novnc:latest"
        )
        return False


async def foxmail_workflow(ctrl):
    """
    Foxmail 工作流程：
    1. 打开 Foxmail
    2. 等待程序启动
    3. 点击收取邮件按钮（如果有）
    4. 等待邮件收取完成
    5. 截图查看结果
    """

    print("\n[Step 3/6] Opening Foxmail...")

    # Open run dialog
    print("   - Opening Run dialog (Win+R)")
    await ctrl.vnc_hotkey("win", "r")
    await ctrl.vnc_wait(1000)

    # Type Foxmail command
    print("   - Typing 'foxmail'")
    await ctrl.vnc_type("foxmail")
    await ctrl.vnc_wait(500)

    # Press Enter to launch
    print("   - Launching Foxmail...")
    await ctrl.vnc_hotkey("return")
    print("   - Waiting 10 seconds for Foxmail to start...")
    await ctrl.vnc_wait(10000)  # Wait for Foxmail to start

    # Take screenshot of Foxmail main window
    print("   - Taking screenshot: 01_foxmail_main.png")
    await ctrl.vnc_screenshot("01_foxmail_main.png")

    print("\n[Step 4/6] Checking mail status...")
    print("   - Waiting 5 seconds to check mail automatically...")
    await ctrl.vnc_wait(5000)

    # Try to find and click "收取邮件" button
    # Common button positions in Foxmail (adjust based on your resolution)
    print("   - Attempting to click '收取邮件' button...")
    print("   - Trying position 1: (200, 100)")
    await ctrl.vnc_click(200, 100)
    await ctrl.vnc_wait(3000)

    # Take another screenshot
    print("   - Taking screenshot: 02_after_click.png")
    await ctrl.vnc_screenshot("02_after_click.png")

    print("\n[Step 5/6] Waiting for mail collection...")
    print("   - Waiting 8 seconds for mail to be collected...")
    await ctrl.vnc_wait(8000)

    # Take final screenshot
    print("   - Taking screenshot: 03_mail_collected.png")
    await ctrl.vnc_screenshot("03_mail_collected.png")

    print("\n[Step 6/6] Testing keyboard shortcuts...")
    # Try F5 or Ctrl+M to refresh/collect mail
    print("   - Pressing F5 to refresh...")
    await ctrl.vnc_press_key("f5")
    await ctrl.vnc_wait(3000)

    print("   - Taking screenshot: 04_after_refresh.png")
    await ctrl.vnc_screenshot("04_after_refresh.png")

    print("\n" + "=" * 60)
    print(" Foxmail workflow completed!")
    print("=" * 60)
    print("\nGenerated screenshots:")
    print("  - 01_foxmail_main.png    (Foxmail main window)")
    print("  - 02_after_click.png     (After clicking collect)")
    print("  - 03_mail_collected.png  (Mail collected)")
    print("  - 04_after_refresh.png   (After refresh)")


async def run_foxmail_test():
    """Run Foxmail automation test"""

    print("\n[Step 2/6] Starting Playwright + VNC Controller...")

    # Configure VNC
    config = VNCConfig(
        host="localhost", port=5900, websocket_port=6080, password="password"
    )

    # Start controller
    ctrl = PlaywrightVNCController(
        vnc_config=config, headless=False, viewport={"width": 1400, "height": 900}
    )

    await ctrl.start()
    print("   Controller started successfully")

    try:
        # Run Foxmail workflow
        await foxmail_workflow(ctrl)
        return True

    except Exception as e:
        print(f"\nError during Foxmail workflow: {e}")
        import traceback

        traceback.print_exc()
        return False

    finally:
        print("\n[*] Stopping controller...")
        await ctrl.stop()


def main():
    print("=" * 60)
    print(" Foxmail Automation Test - Playwright + VNC")
    print("=" * 60)
    print("\nThis test will:")
    print("  1. Connect to VNC server")
    print("  2. Launch Foxmail through VNC")
    print("  3. Wait for mail to be collected")
    print("  4. Take screenshots at each step")
    print("\nPress Ctrl+C to interrupt\n")

    # Check VNC
    if not check_vnc_server():
        print("\nPlease ensure VNC server is running on localhost:6080")
        return 1

    try:
        # Run test
        success = asyncio.run(run_foxmail_test())

        if success:
            print("\n" + "=" * 60)
            print(" Test completed successfully!")
            print(" Playwright successfully controlled Foxmail via VNC")
            print("=" * 60)
            return 0
        else:
            print("\n" + "=" * 60)
            print(" Test failed")
            print("=" * 60)
            return 1

    except KeyboardInterrupt:
        print("\n\nTest interrupted by user")
        return 1


if __name__ == "__main__":
    sys.exit(main())
