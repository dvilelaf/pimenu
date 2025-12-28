#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""Widget classes for e-Paper UI (inspired by Pwnagotchi)"""

from . import fonts


class Widget:
    """Base widget class."""

    def __init__(self, x=0, y=0, width=0, height=0, color=0, on_touch=None):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.color = color  # 0=black, 255=white
        self.on_touch = on_touch
        self.visible = True

    def contains(self, px, py):
        """Check if point (px, py) is inside this widget."""
        return self.x <= px <= self.x + self.width and self.y <= py <= self.y + self.height

    def draw(self, canvas, drawer):
        """Draw the widget. Override in subclasses."""
        raise NotImplementedError


class Text(Widget):
    """Text display widget."""

    def __init__(self, value="", x=0, y=0, font=None, color=0, **kwargs):
        super().__init__(x=x, y=y, color=color, **kwargs)
        self.value = value
        self.font = font or fonts.Medium

    def draw(self, canvas, drawer):
        if self.visible and self.value:
            drawer.text((self.x, self.y), self.value, font=self.font, fill=self.color)


class LabeledValue(Widget):
    """Label + value pair widget."""

    def __init__(
        self,
        label,
        value="",
        x=0,
        y=0,
        label_font=None,
        value_font=None,
        color=0,
        spacing=5,
        **kwargs,
    ):
        super().__init__(x=x, y=y, color=color, **kwargs)
        self.label = label
        self.value = value
        self.label_font = label_font or fonts.Bold
        self.value_font = value_font or fonts.Medium
        self.spacing = spacing

    def draw(self, canvas, drawer):
        if not self.visible:
            return
        # Draw label
        drawer.text((self.x, self.y), self.label, font=self.label_font, fill=self.color)
        # Calculate label width and draw value
        label_bbox = drawer.textbbox((0, 0), self.label, font=self.label_font)
        label_width = label_bbox[2] - label_bbox[0]
        drawer.text(
            (self.x + label_width + self.spacing, self.y),
            self.value,
            font=self.value_font,
            fill=self.color,
        )


class Button(Widget):
    """Touchable button widget."""

    def __init__(
        self,
        label,
        x=0,
        y=0,
        width=None,
        height=None,
        font=None,
        color=0,
        padding=4,
        on_click=None,
        **kwargs,
    ):
        self.label = label
        self.font = font or fonts.Medium
        self.padding = padding
        self._pressed = False

        # Calculate size from text if not specified
        super().__init__(x=x, y=y, color=color, on_touch=on_click, **kwargs)

        if width is None or height is None:
            # Estimate text size
            self.width = width or (len(label) * 8 + padding * 2)
            self.height = height or (16 + padding * 2)
        else:
            self.width = width
            self.height = height

    def draw(self, canvas, drawer):
        if not self.visible:
            return

        x1, y1 = self.x, self.y
        x2, y2 = self.x + self.width, self.y + self.height

        if self._pressed:
            # Inverted when pressed
            drawer.rectangle((x1, y1, x2, y2), fill=self.color)
            fill = 255 if self.color == 0 else 0
        else:
            drawer.rectangle((x1, y1, x2, y2), outline=self.color)
            fill = self.color

        # Center text in button
        text_x = x1 + self.padding
        text_y = y1 + self.padding
        drawer.text((text_x, text_y), self.label, font=self.font, fill=fill)

    def set_pressed(self, pressed):
        self._pressed = pressed


class Line(Widget):
    """Line widget."""

    def __init__(self, x1, y1, x2, y2, color=0, width=1, **kwargs):
        super().__init__(x=min(x1, x2), y=min(y1, y2), color=color, **kwargs)
        self.x1, self.y1 = x1, y1
        self.x2, self.y2 = x2, y2
        self.line_width = width

    def draw(self, canvas, drawer):
        if self.visible:
            drawer.line(
                (self.x1, self.y1, self.x2, self.y2), fill=self.color, width=self.line_width
            )


class Rect(Widget):
    """Rectangle widget."""

    def __init__(self, x, y, width, height, outline=0, fill=None, **kwargs):
        super().__init__(x=x, y=y, width=width, height=height, **kwargs)
        self.outline = outline
        self.fill_color = fill

    def draw(self, canvas, drawer):
        if self.visible:
            drawer.rectangle(
                (self.x, self.y, self.x + self.width, self.y + self.height),
                outline=self.outline,
                fill=self.fill_color,
            )


class ProgressBar(Widget):
    """Progress bar widget."""

    def __init__(self, x=0, y=0, width=100, height=10, value=0, max_value=100, color=0, **kwargs):
        super().__init__(x=x, y=y, width=width, height=height, color=color, **kwargs)
        self.value = value
        self.max_value = max_value

    def draw(self, canvas, drawer):
        if not self.visible:
            return
        # Draw outline
        drawer.rectangle(
            (self.x, self.y, self.x + self.width, self.y + self.height), outline=self.color
        )
        # Draw fill
        if self.max_value > 0:
            fill_width = int((self.value / self.max_value) * (self.width - 2))
            if fill_width > 0:
                drawer.rectangle(
                    (self.x + 1, self.y + 1, self.x + 1 + fill_width, self.y + self.height - 1),
                    fill=self.color,
                )
