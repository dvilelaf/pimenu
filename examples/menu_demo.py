#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""Interactive menu demo with touchable buttons"""

import sys
import os
current_dir = os.path.dirname(os.path.abspath(__file__))
src_dir = os.path.join(current_dir, '..', 'src')
sys.path.append(src_dir)

from src.ui import Screen, Button, Text, Line  # noqa: E402
from src.ui import fonts  # noqa: E402


# Selected option state
selected = [None]


def main():
    print("Starting menu demo...")
    print("Touch buttons to select options")
    print("Press Ctrl+C to exit")

    screen = Screen(landscape=True)

    # Title
    screen.add(Text("Menu Demo", x=80, y=5, font=fonts.Large))
    screen.add(Line(0, 28, 249, 28))

    # Status text
    status = Text("Select an option:", x=10, y=95, font=fonts.Small)
    screen.add(status)

    def make_callback(option_name):
        def callback():
            selected[0] = option_name
            status.value = f"Selected: {option_name}"
            screen.refresh()
            print(f"Selected: {option_name}")

        return callback

    # Menu buttons
    buttons = [
        ("Option 1", 10, 35),
        ("Option 2", 10, 60),
        ("Option 3", 130, 35),
        ("Option 4", 130, 60),
    ]

    for label, x, y in buttons:
        btn = Button(label=label, x=x, y=y, width=100, height=22, on_click=make_callback(label))
        screen.add(btn)

    # Run main loop
    try:
        screen.run()
    except KeyboardInterrupt:
        print("\nExiting...")
    finally:
        screen.stop()


if __name__ == "__main__":
    main()
