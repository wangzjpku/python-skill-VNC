#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
KiCad 自动化测试 - 使用 Playwright + VNC 打开 KiCad 并新建项目

此脚本演示如何通过浏览器内的 VNC 控制 KiCad 应用程序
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
    print("\n[Step 1/5] Checking VNC server...")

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


async def kicad_workflow(ctrl):
    """
    KiCad 工作流程：
    1. 打开 KiCad
    2. 创建新项目
    3. 打开原理图编辑器
    4. 添加元件
    5. 保存
    """

    print("\n[Step 3/5] Starting KiCad...")

    # Open run dialog
    print("   - Opening Run dialog (Win+R)")
    await ctrl.vnc_hotkey("win", "r")
    await ctrl.vnc_wait(1000)

    # Type KiCad command
    print("   - Typing 'kicad'")
    await ctrl.vnc_type("kicad")
    await ctrl.vnc_wait(500)

    # Press Enter to launch
    print("   - Launching KiCad...")
    await ctrl.vnc_hotkey("return")
    await ctrl.vnc_wait(8000)  # Wait for KiCad to start

    # Take screenshot of KiCad main window
    print("   - Taking screenshot: 01_kicad_main.png")
    await ctrl.vnc_screenshot("01_kicad_main.png")

    print("\n[Step 4/5] Creating new project...")

    # Click "New Project" button (approximate coordinates)
    # These coordinates assume 1280x800 resolution
    print("   - Clicking 'New Project' button")
    await ctrl.vnc_click(200, 150)
    await ctrl.vnc_wait(1000)

    # Type project name
    project_name = "test_project"
    print(f"   - Typing project name: {project_name}")
    await ctrl.vnc_type(project_name)
    await ctrl.vnc_wait(500)

    # Click Save
    print("   - Clicking Save button")
    await ctrl.vnc_hotkey("return")
    await ctrl.vnc_wait(3000)

    # Take screenshot
    print("   - Taking screenshot: 02_project_created.png")
    await ctrl.vnc_screenshot("02_project_created.png")

    print("\n[Step 5/5] Opening schematic editor...")

    # Click on Schematic Editor button
    print("   - Clicking 'Schematic Editor' button")
    await ctrl.vnc_click(150, 200)
    await ctrl.vnc_wait(5000)

    # Take screenshot
    print("   - Taking screenshot: 03_schematic_editor.png")
    await ctrl.vnc_screenshot("03_schematic_editor.png")

    # Add a simple note or close
    print("   - Closing schematic editor (Ctrl+Q)")
    await ctrl.vnc_hotkey("ctrl", "q")
    await ctrl.vnc_wait(1000)

    # If save dialog appears, don't save
    await ctrl.vnc_hotkey("n")
    await ctrl.vnc_wait(500)

    print("\n" + "=" * 60)
    print(" KiCad workflow completed!")
    print("=" * 60)
    print("\nGenerated screenshots:")
    print("  - 01_kicad_main.png      (KiCad main window)")
    print("  - 02_project_created.png (Project created)")
    print("  - 03_schematic_editor.png (Schematic editor)")


async def run_kicad_test():
    """Run KiCad automation test"""

    print("\n[Step 2/5] Starting Playwright + VNC Controller...")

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
        # Run KiCad workflow
        await kicad_workflow(ctrl)
        return True

    except Exception as e:
        print(f"\nError during KiCad workflow: {e}")
        import traceback

        traceback.print_exc()
        return False

    finally:
        print("\n[*] Stopping controller...")
        await ctrl.stop()


def main():
    print("=" * 60)
    print(" KiCad Automation Test - Playwright + VNC")
    print("=" * 60)
    print("\nThis test will:")
    print("  1. Connect to VNC server")
    print("  2. Launch KiCad through VNC")
    print("  3. Create a new project")
    print("  4. Open schematic editor")
    print("  5. Take screenshots at each step")
    print("\nPress Ctrl+C to interrupt\n")

    # Check VNC
    if not check_vnc_server():
        print("\nPlease ensure VNC server is running on localhost:6080")
        return 1

    try:
        # Run test
        success = asyncio.run(run_kicad_test())

        if success:
            print("\n" + "=" * 60)
            print(" Test completed successfully!")
            print(" Playwright successfully controlled KiCad via VNC")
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
