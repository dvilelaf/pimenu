#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""Font definitions for e-Paper UI"""

import os
from PIL import ImageFont

# Path to Waveshare fonts
from core.config import ASSETS_DIR

FONT_PATH = ASSETS_DIR / "Font.ttc"


def _load_font(size):
    """Load font at specified size, fallback to default if not found."""
    if os.path.exists(FONT_PATH):
        return ImageFont.truetype(FONT_PATH, size)
    return ImageFont.load_default()


# Pre-defined font sizes
Tiny = _load_font(10)
Small = _load_font(12)
Medium = _load_font(14)
Bold = _load_font(16)
Large = _load_font(20)
Huge = _load_font(24)
Giant = _load_font(32)


def get_font(size):
    """Get font at custom size."""
    return _load_font(size)
