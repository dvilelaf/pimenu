#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""Helper library for Waveshare 2.13" Touch e-Paper (V3)"""

import sys
import os

from PIL import Image, ImageDraw, ImageFont

# Add Waveshare library path
libdir = os.path.expanduser("~/pimenu/vendor/waveshare/lib")
fontdir = os.path.expanduser("~/pimenu/vendor/waveshare/pic")
sys.path.append(libdir)

from TP_lib import epd2in13_V3  # noqa: E402


class EPaper:
    """Simple wrapper for the e-Paper display.

    Usage (portrait - default):
        with EPaper() as display:
            display.clear()
            display.text("Hello World!", x=10, y=20, size=24)
            display.show()

    Usage (landscape):
        with EPaper(landscape=True) as display:
            display.clear()
            display.text("Wide text!", x=10, y=20, size=24)
            display.show()
    """

    # Physical display dimensions
    DISPLAY_WIDTH = 122
    DISPLAY_HEIGHT = 250

    def __init__(self, landscape=False):
        """Initialize the e-Paper display.

        Args:
            landscape: If True, use landscape orientation (250x122).
                      If False (default), use portrait orientation (122x250).
        """
        self.epd = epd2in13_V3.EPD()
        self.landscape = landscape
        self.image = None
        self.draw = None
        self._fonts = {}

        # Set dimensions based on orientation
        if landscape:
            self.width = self.DISPLAY_HEIGHT  # 250
            self.height = self.DISPLAY_WIDTH  # 122
        else:
            self.width = self.DISPLAY_WIDTH  # 122
            self.height = self.DISPLAY_HEIGHT  # 250

        self._init_display()

    def _init_display(self):
        self.epd.init(self.epd.FULL_UPDATE)
        self.image = Image.new("1", (self.width, self.height), 255)
        self.draw = ImageDraw.Draw(self.image)

    def _get_font(self, size):
        if size not in self._fonts:
            font_path = os.path.join(fontdir, "Font.ttc")
            if os.path.exists(font_path):
                self._fonts[size] = ImageFont.truetype(font_path, size)
            else:
                self._fonts[size] = ImageFont.load_default()
        return self._fonts[size]

    def clear(self, color=255):
        """Clear the display buffer. 255=white, 0=black."""
        self.epd.Clear(color)
        self.image = Image.new("1", (self.width, self.height), color)
        self.draw = ImageDraw.Draw(self.image)

    def text(self, text, x=0, y=0, size=16, color=0):
        """Draw text at position (x, y).

        Args:
            text: String to display
            x: X coordinate (0 = left edge)
            y: Y coordinate (0 = top edge)
            size: Font size in pixels
            color: 0 = black, 255 = white
        """
        if self.draw is None:
            return
        font = self._get_font(size)
        self.draw.text((x, y), text, font=font, fill=color)

    def rectangle(self, x1, y1, x2, y2, outline=0, fill=None):
        """Draw a rectangle.

        Args:
            x1, y1: Top-left corner
            x2, y2: Bottom-right corner
            outline: Border color (0=black, 255=white)
            fill: Fill color (None=transparent, 0=black, 255=white)
        """
        if self.draw is None:
            return
        self.draw.rectangle((x1, y1, x2, y2), outline=outline, fill=fill)

    def line(self, x1, y1, x2, y2, color=0, width=1):
        """Draw a line.

        Args:
            x1, y1: Start point
            x2, y2: End point
            color: Line color (0=black)
            width: Line width in pixels
        """
        if self.draw is None:
            return
        self.draw.line((x1, y1, x2, y2), fill=color, width=width)

    def show(self):
        """Send the buffer to the display."""
        if self.image is None:
            return
        if self.landscape:
            # Rotate image for landscape display
            rotated = self.image.transpose(Image.ROTATE_90)
            self.epd.display(self.epd.getbuffer(rotated))
        else:
            self.epd.display(self.epd.getbuffer(self.image))

    def partial_update(self):
        """Enable partial update mode for faster refreshes."""
        self.epd.init(self.epd.PART_UPDATE)

    def full_update(self):
        """Enable full update mode (slower but no ghosting)."""
        self.epd.init(self.epd.FULL_UPDATE)

    def sleep(self):
        """Put the display in low-power sleep mode."""
        self.epd.sleep()

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.sleep()


# Example usage
if __name__ == "__main__":
    # Test landscape mode
    with EPaper(landscape=True) as display:
        display.clear()
        display.rectangle(0, 0, display.width - 1, display.height - 1, outline=0)
        display.text("Hello World!", x=10, y=10, size=24)
        display.text("Landscape mode", x=10, y=45, size=16)
        display.text(f"{display.width}x{display.height} px", x=10, y=70, size=16)
        display.show()
        print(f"Display updated! ({display.width}x{display.height}, landscape)")
