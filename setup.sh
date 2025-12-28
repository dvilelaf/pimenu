#!/bin/bash
# Waveshare 2.13" Touch e-Paper HAT - Automated Setup Script
# For Raspberry Pi Zero 2W
# Installs everything to ~/epaper

set -e

INSTALL_DIR="$HOME/epaper"

echo "=== Waveshare 2.13\" Touch e-Paper Setup ==="
echo "Install directory: $INSTALL_DIR"
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

success() { echo -e "${GREEN}✓ $1${NC}"; }
warning() { echo -e "${YELLOW}⚠ $1${NC}"; }
error() { echo -e "${RED}✗ $1${NC}"; }

# Check if running on Raspberry Pi
if [[ ! -f /proc/device-tree/model ]] || ! grep -q "Raspberry Pi" /proc/device-tree/model 2>/dev/null; then
    warning "This doesn't appear to be a Raspberry Pi. Continuing anyway..."
fi

echo "Step 1/6: Checking SPI and I2C interfaces..."
if ls /dev/spidev* >/dev/null 2>&1; then
    success "SPI is enabled"
else
    warning "SPI not enabled. Enabling now..."
    sudo raspi-config nonint do_spi 0
    NEEDS_REBOOT=1
fi

if ls /dev/i2c* >/dev/null 2>&1; then
    success "I2C is enabled"
else
    warning "I2C not enabled. Enabling now..."
    sudo raspi-config nonint do_i2c 0
    NEEDS_REBOOT=1
fi

if [[ "$NEEDS_REBOOT" == "1" ]]; then
    error "Please reboot and run this script again: sudo reboot"
    exit 1
fi

echo ""
echo "Step 2/6: Installing Python dependencies..."
sudo apt-get update -qq
sudo apt-get install -y -qq python3-pip python3-pil python3-numpy \
    python3-gpiozero python3-spidev python3-smbus python3-lgpio wget
success "Python dependencies installed"

echo ""
echo "Step 3/6: Adding user to hardware groups..."
sudo usermod -a -G spi,i2c,gpio "$USER" 2>/dev/null || true
success "User added to spi, i2c, gpio groups"

echo ""
echo ""
echo "Step 4/6: Verifying vendored code..."
mkdir -p "$INSTALL_DIR"
cd "$INSTALL_DIR"

if [[ -d "$INSTALL_DIR/vendor/waveshare" ]]; then
    success "Vendored Waveshare code found in $INSTALL_DIR/vendor/waveshare"
else
    warning "Vendored code not found. Ensure you deploy the full repo (using 'just deploy')."
fi

echo ""
echo "Step 5/6: Creating helper scripts..."

# Create the hello world script
cat > "$INSTALL_DIR/epaper_hello.py" << 'EPAPER_HELLO'
#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""Simple Hello World test for Waveshare 2.13" Touch e-Paper (V3)"""

import sys
import os

# Setup library path
libdir = os.path.expanduser('~/epaper/vendor/waveshare/lib')
fontdir = os.path.expanduser('~/epaper/vendor/waveshare/pic')
sys.path.append(libdir)

from TP_lib import epd2in13_V3
from PIL import Image, ImageDraw, ImageFont

def main():
    print("Initializing e-Paper display...")
    epd = epd2in13_V3.EPD()

    print("Clearing display...")
    epd.init(epd.FULL_UPDATE)
    epd.Clear(0xFF)

    # Create image in LANDSCAPE mode (250 x 122)
    width = epd.height  # 250
    height = epd.width  # 122
    image = Image.new('1', (width, height), 255)
    draw = ImageDraw.Draw(image)

    # Load font
    font_path = os.path.join(fontdir, 'Font.ttc')
    if os.path.exists(font_path):
        font24 = ImageFont.truetype(font_path, 24)
        font16 = ImageFont.truetype(font_path, 16)
    else:
        font24 = ImageFont.load_default()
        font16 = font24

    # Draw content
    draw.rectangle((0, 0, width-1, height-1), outline=0)
    draw.text((10, 10), "Hello World!", font=font24, fill=0)
    draw.text((10, 45), "Raspberry Pi Zero 2W", font=font16, fill=0)
    draw.text((10, 70), "e-Paper OK!", font=font16, fill=0)

    # Rotate for landscape display
    image = image.transpose(Image.ROTATE_90)

    print("Displaying content...")
    epd.display(epd.getbuffer(image))

    print("Entering sleep mode...")
    epd.sleep()
    print("Done!")

if __name__ == "__main__":
    main()
EPAPER_HELLO

chmod +x "$INSTALL_DIR/epaper_hello.py"
success "Created $INSTALL_DIR/epaper_hello.py"

# Create helper library
cat > "$INSTALL_DIR/epaper_lib.py" << 'EPAPER_LIB'
#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""Helper library for Waveshare 2.13" Touch e-Paper (V3)"""

import sys
import os

libdir = os.path.expanduser('~/epaper/vendor/waveshare/lib')
fontdir = os.path.expanduser('~/epaper/vendor/waveshare/pic')
sys.path.append(libdir)

from TP_lib import epd2in13_V3
from PIL import Image, ImageDraw, ImageFont


class EPaper:
    """Simple wrapper for the e-Paper display."""

    DISPLAY_WIDTH = 122
    DISPLAY_HEIGHT = 250

    def __init__(self, landscape=False):
        self.epd = epd2in13_V3.EPD()
        self.landscape = landscape
        self._fonts = {}

        if landscape:
            self.width = self.DISPLAY_HEIGHT
            self.height = self.DISPLAY_WIDTH
        else:
            self.width = self.DISPLAY_WIDTH
            self.height = self.DISPLAY_HEIGHT

        self._init_display()

    def _init_display(self):
        self.epd.init(self.epd.FULL_UPDATE)
        self.image = Image.new('1', (self.width, self.height), 255)
        self.draw = ImageDraw.Draw(self.image)

    def _get_font(self, size):
        if size not in self._fonts:
            font_path = os.path.join(fontdir, 'Font.ttc')
            if os.path.exists(font_path):
                self._fonts[size] = ImageFont.truetype(font_path, size)
            else:
                self._fonts[size] = ImageFont.load_default()
        return self._fonts[size]

    def clear(self, color=255):
        self.epd.Clear(color)
        self.image = Image.new('1', (self.width, self.height), color)
        self.draw = ImageDraw.Draw(self.image)

    def text(self, text, x=0, y=0, size=16, color=0):
        font = self._get_font(size)
        self.draw.text((x, y), text, font=font, fill=color)

    def rectangle(self, x1, y1, x2, y2, outline=0, fill=None):
        self.draw.rectangle((x1, y1, x2, y2), outline=outline, fill=fill)

    def line(self, x1, y1, x2, y2, color=0, width=1):
        self.draw.line((x1, y1, x2, y2), fill=color, width=width)

    def show(self):
        if self.landscape:
            rotated = self.image.transpose(Image.ROTATE_90)
            self.epd.display(self.epd.getbuffer(rotated))
        else:
            self.epd.display(self.epd.getbuffer(self.image))

    def sleep(self):
        self.epd.sleep()

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.sleep()


if __name__ == "__main__":
    with EPaper(landscape=True) as display:
        display.clear()
        display.rectangle(0, 0, display.width-1, display.height-1, outline=0)
        display.text("Hello World!", x=10, y=10, size=24)
        display.text("Landscape mode", x=10, y=45, size=16)
        display.show()
        print(f"Display updated! ({display.width}x{display.height})")
EPAPER_LIB

chmod +x "$INSTALL_DIR/epaper_lib.py"
success "Created $INSTALL_DIR/epaper_lib.py"

echo ""
echo "Step 6/6: Testing display..."

if groups | grep -q spi; then
    python3 "$INSTALL_DIR/epaper_hello.py"
    success "Display test completed!"
else
    warning "You need to log out and back in for group changes to take effect."
    echo "After re-login, run: python3 $INSTALL_DIR/epaper_hello.py"
fi

echo ""
echo "=== Setup Complete ==="
echo ""
echo "Files created in $INSTALL_DIR:"
echo "  epaper_hello.py       - Simple test script"
echo "  epaper_lib.py         - Helper library"
echo "  vendor/               - Vendored libraries"
echo ""
echo "To test: python3 ~/epaper/epaper_hello.py"

