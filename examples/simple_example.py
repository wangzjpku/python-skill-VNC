#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Simple Example - Playwright + VNC Hybrid Automation

This example demonstrates how to:
1. Control browser with Playwright
2. Control desktop through VNC in browser
3. Switch between them seamlessly
"""

import asyncio
import sys
from pathlib import Path

# Add scripts to path
scripts_dir = Path(__file__).parent.parent / "scripts"
sys.path.insert(0, str(scripts_dir))

from playwright_vnc_controller import PlaywrightVNCController, VNCConfig


async def main():
    """Main example"""

    # Configure VNC connection
    config = VNCConfig(
        host="localhost", port=5900, websocket_port=6080, password="password"
    )

    # Start controller
    async with PlaywrightVNCController(
        vnc_config=config,
        headless=False,  # Set True for headless mode
    ) as ctrl:
        print("=" * 60)
        print("Playwright + VNC Example")
        print("=" * 60)

        # Example 1: Control desktop through VNC
        print("\n[1] Controlling desktop via VNC...")
        print("    - Clicking at (100, 100)")
        await ctrl.vnc_click(100, 100)
        await ctrl.vnc_wait(500)

        print("    - Typing 'Hello World'")
        await ctrl.vnc_type("Hello World")
        await ctrl.vnc_wait(500)

        print("    - Taking screenshot")
        await ctrl.vnc_screenshot("desktop.png")

        # Example 2: Open application in VNC
        print("\n[2] Opening Notepad via VNC...")
        print("    - Pressing Win+R")
        await ctrl.vnc_hotkey("win", "r")
        await ctrl.vnc_wait(500)

        print("    - Typing 'notepad'")
        await ctrl.vnc_type("notepad")
        await ctrl.vnc_wait(200)

        print("    - Pressing Enter")
        await ctrl.vnc_hotkey("return")
        await ctrl.vnc_wait(1500)  # Wait for Notepad

        print("    - Typing into Notepad")
        await ctrl.vnc_type("Hello from Playwright + VNC!")
        await ctrl.vnc_screenshot("notepad.png")

        print("    - Closing Notepad (Alt+F4)")
        await ctrl.vnc_hotkey("alt", "f4")
        await ctrl.vnc_wait(500)
        await ctrl.vnc_hotkey("n")  # Don't save

        # Example 3: Control web page
        print("\n[3] Controlling web page...")
        print("    - Creating new page")
        page = await ctrl.new_page("web")

        print("    - Navigating to example.com")
        await page.goto("https://example.com")
        await page.wait_for_timeout(2000)

        print("    - Taking screenshot")
        await page.screenshot(path="webpage.png")

        print("\n" + "=" * 60)
        print("Example completed!")
        print("Generated files: desktop.png, notepad.png, webpage.png")
        print("=" * 60)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n\nInterrupted by user")
    except Exception as e:
        print(f"\nError: {e}")
        import traceback

        traceback.print_exc()
