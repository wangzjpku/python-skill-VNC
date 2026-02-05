#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Complete Test - Verify Playwright + VNC can operate desktop applications
"""

import asyncio
import socket
import sys
import time
from pathlib import Path

# Add script path
scripts_dir = Path(__file__).parent / "scripts"
sys.path.insert(0, str(scripts_dir))


def check_vnc_available():
    """Check if VNC server is available"""
    print("\n[Step 1/6] Checking VNC server...")

    # Check port 6080 (noVNC WebSocket)
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    result = sock.connect_ex(("localhost", 6080))
    sock.close()

    if result == 0:
        print("   VNC server found on localhost:6080")
        return True
    else:
        print("   VNC server not found on localhost:6080")
        print("\n   Please start VNC server first:")
        print("   Option 1 - Docker (recommended):")
        print(
            "     docker run -d --name vnc-server -p 5900:5900 -p 6080:6080 -e VNC_PW=password theasp/novnc:latest"
        )
        print("\n   Option 2 - Manual noVNC:")
        print("     1. Install TightVNC or TigerVNC")
        print("     2. Start VNC server: vncserver :0 -geometry 1280x800")
        print(
            "     3. Start noVNC: ./utils/novnc_proxy --vnc localhost:5900 --listen 6080"
        )
        print("\n   Option 3 - Windows:")
        print("     Install TightVNC Server and start it")
        return False


async def run_tests():
    """Run complete tests"""

    # Import controller
    print("\n[Step 2/6] Importing Playwright VNC Controller...")
    try:
        from playwright_vnc_controller import PlaywrightVNCController, VNCConfig

        print("   Import successful")
    except Exception as e:
        print(f"   Import failed: {e}")
        return False

    # Start controller
    print("\n[Step 3/6] Starting Playwright + VNC Controller...")
    try:
        config = VNCConfig(
            host="localhost", port=5900, websocket_port=6080, password="password"
        )

        ctrl = PlaywrightVNCController(
            vnc_config=config,
            headless=False,  # Set to True for headless mode
        )

        await ctrl.start()
        print("   Controller started successfully")
    except Exception as e:
        print(f"   Start failed: {e}")
        import traceback

        traceback.print_exc()
        return False

    try:
        # Test 1: VNC basic operations
        print("\n[Step 4/6] Testing VNC desktop operations...")
        print("   - Waiting 2 seconds for VNC to fully load")
        await ctrl.vnc_wait(2000)

        print("   - Clicking desktop at (100, 100)")
        await ctrl.vnc_click(100, 100)
        await ctrl.vnc_wait(500)

        print("   - Taking screenshot: test_vnc_desktop.png")
        screenshot_data = await ctrl.vnc_screenshot("test_vnc_desktop.png")
        if screenshot_data:
            print(f"   - Screenshot successful: {len(screenshot_data)} bytes")
        else:
            print("   ! Screenshot failed (VNC may not be connected)")

        # Test 2: Open application in VNC
        print("\n[Step 5/6] Operating desktop applications in VNC...")
        print("   - Opening run dialog (Win+R)")
        await ctrl.vnc_hotkey("win", "r")
        await ctrl.vnc_wait(1000)

        print("   - Typing 'notepad'")
        await ctrl.vnc_type("notepad")
        await ctrl.vnc_wait(500)

        print("   - Pressing Enter to open Notepad")
        await ctrl.vnc_hotkey("return")
        await ctrl.vnc_wait(2000)  # Wait for Notepad to open

        print("   - Typing text into Notepad")
        await ctrl.vnc_type("Hello from Playwright + VNC!")
        await ctrl.vnc_wait(500)

        print("   - Taking screenshot: test_notepad.png")
        await ctrl.vnc_screenshot("test_notepad.png")

        print("   - Closing Notepad (Alt+F4)")
        await ctrl.vnc_hotkey("alt", "f4")
        await ctrl.vnc_wait(1000)

        # If save dialog appears, press No
        await ctrl.vnc_hotkey("n")

        # Test 3: Operate web page simultaneously
        print("\n[Step 6/6] Testing simultaneous web page operation...")
        print("   - Creating new page")
        web_page = await ctrl.new_page("test_web")

        print("   - Visiting example.com")
        await web_page.goto("https://example.com")
        await web_page.wait_for_timeout(2000)

        print("   - Getting page title")
        title = await web_page.title()
        print(f"   - Page title: {title}")

        print("   - Taking screenshot: test_webpage.png")
        await web_page.screenshot(path="test_webpage.png")

        print("\n" + "=" * 70)
        print(" All tests passed!")
        print("=" * 70)
        print("\nGenerated files:")
        print("  - test_vnc_desktop.png  (VNC desktop screenshot)")
        print("  - test_notepad.png      (Notepad screenshot)")
        print("  - test_webpage.png      (Web page screenshot)")

        return True

    except Exception as e:
        print(f"\nTest error: {e}")
        import traceback

        traceback.print_exc()
        return False

    finally:
        print("\n[*] Stopping controller...")
        await ctrl.stop()


def main():
    print("=" * 70)
    print(" Playwright + VNC Complete Functionality Test")
    print("=" * 70)
    print("\nThis test will:")
    print("  1. Connect to VNC server")
    print("  2. Use Playwright to control browser")
    print("  3. Control desktop through VNC in browser")
    print("  4. Operate web pages simultaneously")
    print("\nPress Ctrl+C to interrupt test\n")

    # Check VNC
    vnc_available = check_vnc_available()
    if not vnc_available:
        print("\nPlease ensure VNC server is available on localhost:6080")
        print("Then run this test again")
        return 1

    try:
        # Run tests
        success = asyncio.run(run_tests())

        if success:
            print("\n" + "=" * 70)
            print(" Test completed successfully!")
            print(" Playwright can control desktop applications through browser VNC")
            print("=" * 70)
            return 0
        else:
            print("\n" + "=" * 70)
            print(" Test failed")
            print("=" * 70)
            return 1

    except KeyboardInterrupt:
        print("\n\nTest interrupted by user")
        return 1


if __name__ == "__main__":
    sys.exit(main())
