#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""e-Paper Touch UI Framework

A simple UI framework for Waveshare 2.13" Touch e-Paper HAT.

Usage:
    from ui import Screen, Text, Button

    screen = Screen(landscape=True)
    screen.add(Text("Hello!", x=10, y=10, size=24))
    screen.add(Button("Click Me", x=10, y=50, on_click=lambda: print("clicked")))
    screen.run()
"""

from .widgets import (
    Widget,
    Text,
    LabeledValue,
    Button,
    Line,
    Rect,
    ProgressBar,
)
from .touch import TouchHandler, TouchPoint
from .screen import Screen
from . import fonts, constants

__all__ = [
    "Screen",
    "Widget",
    "Text",
    "LabeledValue",
    "Button",
    "Line",
    "Rect",
    "ProgressBar",
    "TouchHandler",
    "TouchPoint",
    "fonts",
    "constants",
]
