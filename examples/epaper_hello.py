#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""Simple Hello World test for Waveshare 2.13" Touch e-Paper (V3)"""

from PIL import Image, ImageDraw, ImageFont
import sys
import os

# Setup library path
libdir = os.path.expanduser("~/pimenu/vendor/waveshare/lib")
fontdir = os.path.expanduser("~/pimenu/vendor/waveshare/pic")
sys.path.append(libdir)

from TP_lib import epd2in13_V3  # noqa: E402


def main():
    print("Initializing e-Paper display...")
    epd = epd2in13_V3.EPD()

    print("Clearing display...")
    epd.init(epd.FULL_UPDATE)
    epd.Clear(0xFF)

    # Create image in LANDSCAPE mode (250 x 122)
    # We swap width/height for landscape, then rotate before display
    width = epd.height  # 250
    height = epd.width  # 122
    image = Image.new("1", (width, height), 255)
    draw = ImageDraw.Draw(image)

    # Load font
    font_path = os.path.join(fontdir, "Font.ttc")
    if os.path.exists(font_path):
        font24 = ImageFont.truetype(font_path, 24)
        font16 = ImageFont.truetype(font_path, 16)
    else:
        font24 = ImageFont.load_default()  # type: ignore
        font16 = font24

    # Draw content (now in landscape: 250 wide x 122 tall)
    draw.rectangle((0, 0, width - 1, height - 1), outline=0)
    draw.text((10, 10), "Hello World!", font=font24, fill=0)
    draw.text((10, 45), "Raspberry Pi Zero 2W", font=font16, fill=0)
    draw.text((10, 70), "e-Paper OK! (Landscape)", font=font16, fill=0)
    draw.text((10, 95), f"{width}x{height} px", font=font16, fill=0)

    # Rotate 90 degrees for display (landscape -> portrait buffer)
    image = image.transpose(Image.ROTATE_90)

    # Display
    print("Displaying content (landscape mode)...")
    epd.display(epd.getbuffer(image))

    print("Entering sleep mode...")
    epd.sleep()

    print("Done!")


if __name__ == "__main__":
    main()
