#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""Screen manager combining display and touch handling"""

import time

from PIL import Image, ImageDraw

from core.config import setup_paths

setup_paths()  # Ensure lib is available


from TP_lib import epd2in13_V3, epdconfig  # noqa: E402
from .touch import TouchHandler  # noqa: E402
from . import constants  # noqa: E402


class Screen:
    """Main screen manager combining display and touch.

    Usage:
        screen = Screen(landscape=True)
        screen.add(Text("Hello!", x=10, y=10))
        screen.add(Button("Click", x=10, y=50, on_click=lambda: print("clicked")))
        screen.run()
    """

    def __init__(self, landscape=True):
        self.landscape = landscape

        # Set logical dimensions
        if landscape:
            self.width = constants.EPD_HEIGHT  # 250
            self.height = constants.EPD_WIDTH  # 122
        else:
            self.width = constants.EPD_WIDTH  # 122
            self.height = constants.EPD_HEIGHT  # 250

        # Initialize display
        self.epd = epd2in13_V3.EPD()
        self.epd.init(self.epd.FULL_UPDATE)

        # Initialize touch
        self.touch = TouchHandler(landscape=landscape)
        self.touch.on_touch = self._handle_touch
        self.touch.on_release = self._handle_release

        # Widget list
        self.widgets = []

        # State
        self._pressed_widget = None
        self._needs_refresh = True
        self._running = False

    def add(self, widget):
        """Add a widget to the screen."""
        self.widgets.append(widget)
        self._needs_refresh = True
        return widget

    def remove(self, widget):
        """Remove a widget from the screen."""
        if widget in self.widgets:
            self.widgets.remove(widget)
            self._needs_refresh = True

    def clear(self):
        """Remove all widgets."""
        self.widgets.clear()
        self._needs_refresh = True

    def refresh(self, force_full=False):
        """Force a display refresh.

        Args:
            force_full: If True, force a full update (clears ghosting).
        """
        self._needs_refresh = True
        if force_full:
            self._force_next_full = True

    def _render(self, update_mode="FULL"):
        """Render all widgets to the display.

        Args:
            update_mode: 'FULL', 'BASE', or 'PARTIAL'
        """
        # Reset flag at start to avoid clobbering concurrent refresh requests
        self._needs_refresh = False

        # Create image buffer
        image = Image.new("1", (self.width, self.height), 255)
        drawer = ImageDraw.Draw(image)

        # Draw all widgets
        for widget in self.widgets:
            widget.draw(image, drawer)

        # Rotate for landscape if needed
        if self.landscape:
            image = image.transpose(Image.ROTATE_90)

        # Get buffer
        buf = self.epd.getbuffer(image)

        if update_mode == "BASE":
            # Full update and set as base for partials
            self.epd.init(self.epd.FULL_UPDATE)
            self.epd.displayPartBaseImage(buf)

        elif update_mode == "PARTIAL":
            self.epd.init(self.epd.PART_UPDATE)
            self.epd.displayPartial(buf)

        else:  # FULL
            self.epd.init(self.epd.FULL_UPDATE)
            self.epd.display(buf)

    def _handle_touch(self, x, y):
        """Handle touch event."""
        # Find widget at touch position
        for widget in reversed(self.widgets):  # Top widgets first
            if widget.contains(x, y):
                self._pressed_widget = widget

                # Visual feedback for buttons
                if hasattr(widget, "set_pressed"):
                    widget.set_pressed(True)
                    self._needs_refresh = True

                # TRIGGER CALLBACK ON PRESS (Better for e-Paper lag)
                if hasattr(widget, "on_touch") and widget.on_touch:
                    widget.on_touch()

                break

    def _handle_release(self):
        """Handle touch release event."""
        if self._pressed_widget:
            # We already triggered on press, so just reset visual state

            # Reset visual state
            if hasattr(self._pressed_widget, "set_pressed"):
                self._pressed_widget.set_pressed(False)
                self._needs_refresh = True

            self._pressed_widget = None

    def run(self, poll_interval=0.1):
        """Run the main loop with touch handling."""
        self._running = True
        self.touch.start()

        self._force_next_full = False

        try:
            # 1. Clear screen to remove ghosts/previous artifacts
            self.epd.init(self.epd.FULL_UPDATE)
            self.epd.Clear(0xFF)

            # 2. Render initial state as BASE for partial updates
            self._render(update_mode="BASE")

            refresh_count = 0

            while self._running:
                # Refresh display if needed
                if self._needs_refresh:
                    refresh_count += 1

                    # Determine update mode
                    if self._force_next_full or refresh_count >= 10:
                        self._render(update_mode="FULL")
                        refresh_count = 0
                        self._force_next_full = False
                    else:
                        self._render(update_mode="PARTIAL")

                time.sleep(poll_interval)

        except KeyboardInterrupt:
            pass
        finally:
            self.stop()

    def run_once(self):
        """Render once without touch loop (for static displays)."""
        self._render()
        self.sleep()

    def stop(self):
        """Stop the main loop and clean up."""
        self._running = False
        self.touch.stop()
        self.epd.sleep()
        # Clean up GPIOs
        epdconfig.module_exit()

    def sleep(self):
        """Put display in low-power mode."""
        self.epd.sleep()

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.stop()
