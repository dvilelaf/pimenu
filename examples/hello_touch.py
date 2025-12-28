#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""Simple touch demo - shows touch coordinates on screen"""

import sys
import os
import time

# Add src to path to find ui module
current_dir = os.path.dirname(os.path.abspath(__file__))
src_dir = os.path.join(current_dir, '..', 'src')
sys.path.append(src_dir)

from src.ui import Screen, Text, Rect, fonts  # noqa: E402


def main():
    print("Starting touch demo...")
    print("Touch the screen to see coordinates")
    print("Press Ctrl+C to exit")

    screen = Screen(landscape=True)

    # Title
    title = Text("Touch Demo", x=10, y=5, font=fonts.Large)
    screen.add(title)

    # Border
    screen.add(Rect(0, 0, screen.width - 1, screen.height - 1, outline=0))

    # Status text (will be updated)
    status = Text("Touch anywhere...", x=10, y=40, font=fonts.Medium)
    screen.add(status)

    # Coordinate display
    coords = Text("X: --- Y: ---", x=10, y=70, font=fonts.Bold)
    screen.add(coords)

    # Touch counter
    touch_count = [0]
    count_text = Text("Touches: 0", x=10, y=95, font=fonts.Small)
    screen.add(count_text)

    def on_touch(x, y):
        touch_count[0] += 1
        status.value = "Touched!"
        coords.value = f"X: {x:3d} Y: {y:3d}"
        count_text.value = f"Touches: {touch_count[0]}"
        screen.refresh()
        print(f"Touch at ({x}, {y}) [RAW X/Y]")

    def on_release():
        status.value = "Released"
        screen.refresh()

    def on_swipe(direction):
        # 1. Clear previous text (Partial update writes white)
        status.value = " "
        coords.value = " "
        screen.refresh()

        # 2. Wait for clear to act
        time.sleep(0.2)

        # 3. Write new text
        status.value = f"SWIPE {direction}!"
        coords.value = f"SWIPE {direction}!"
        screen.refresh()

        print(f"Swipe detected: {direction}")

    # Set touch callbacks
    screen.touch.on_touch = on_touch
    screen.touch.on_swipe = on_swipe
    # screen.touch.on_release = on_release  # Disabled to avoid interference

    # Run main loop
    try:
        screen.run()
    except KeyboardInterrupt:
        print("\nExiting...")
    finally:
        screen.stop()


if __name__ == "__main__":
    main()
