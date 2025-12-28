#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""Touch handler for Waveshare e-Paper GT1151 controller"""

import threading
import time

# Add Waveshare library path
from core.config import setup_paths

setup_paths()

from TP_lib import gt1151  # noqa: E402
from . import constants  # noqa: E402


class TouchPoint:
    """Represents a touch point."""

    def __init__(self, x=0, y=0, pressure=0):
        self.x = x
        self.y = y
        self.pressure = pressure


class TouchHandler:
    """Handles touch input from GT1151 controller.

    Usage:
        touch = TouchHandler()
        touch.on_touch = lambda x, y: print(f"Touch at {x}, {y}")
        touch.start()
        # ... later
        touch.stop()
    """

    def __init__(self, landscape=True):
        self.landscape = landscape
        self.gt = gt1151.GT1151()
        self.gt_dev = gt1151.GT_Development()
        self.gt_old = gt1151.GT_Development()

        # Callbacks
        self.on_touch = None  # Called with (x, y) when touch detected
        self.on_release = None  # Called when touch released
        self.on_move = None  # Called with (x, y) during drag
        self.on_swipe = None  # Called with direction ("UP", "DOWN", "LEFT", "RIGHT")

        self._running = False
        self._thread = None
        self._last_touch = None
        self._initialized = False

        # Swipe detection state
        self._swipe_start_pos = None
        self._swipe_start_time = 0

    def init(self):
        """Initialize the touch controller."""
        if not self._initialized:
            self.gt.GT_Init()
            self._initialized = True

    def start(self):
        """Start touch polling in background thread."""
        if self._running:
            return

        self.init()
        self._running = True
        self._thread = threading.Thread(target=self._poll_loop, daemon=True)
        self._thread.start()

    def stop(self):
        """Stop touch polling."""
        self._running = False
        if self._thread:
            self._thread.join(timeout=1.0)
            self._thread = None

    def _poll_loop(self):
        """Background polling loop."""
        while self._running:
            self._check_touch()
            time.sleep(0.05)  # Poll at 20Hz

    def _check_touch(self):
        """Check for touch events."""
        # Check interrupt pin
        if self.gt.digital_read(self.gt.INT) == 0:
            self.gt_dev.Touch = 1
        else:
            self.gt_dev.Touch = 0

        # Scan for touch data
        self.gt.GT_Scan(self.gt_dev, self.gt_old)

        if self.gt_dev.TouchCount > 0:
            # Get first touch point
            x = self.gt_dev.X[0]
            y = self.gt_dev.Y[0]

            # Transform for landscape mode
            if self.landscape:
                # Reverting to the logic user confirmed as "working" (Step 577)
                # Raw X seems to map to UI Y
                # Raw Y seems to map to UI X (inverted)

                raw_x = x
                raw_y = y

                x = constants.EPD_HEIGHT - raw_y
                y = raw_x

                # Clamp boundaries
                x = max(0, min(x, constants.EPD_HEIGHT))
                y = max(0, min(y, constants.EPD_WIDTH))

            touch = TouchPoint(x, y, self.gt_dev.S[0])

            if self._last_touch is None:
                # New touch
                if self.on_touch:
                    self.on_touch(x, y)

                # Start tracking swipe
                self._swipe_start_pos = (x, y)
                self._swipe_start_time = time.time()
            else:
                # Continued touch (drag)
                if self.on_move:
                    self.on_move(x, y)

            self._last_touch = touch
        else:
            if self._last_touch is not None:
                # Touch released
                if self.on_release:
                    self.on_release()

                # Check for swipe
                if self._swipe_start_pos and self.on_swipe:
                    end_time = time.time()
                    dt = end_time - self._swipe_start_time

                    if dt < constants.SWIPE_MAX_TIME:
                        start_x, start_y = self._swipe_start_pos
                        last_x = self._last_touch.x
                        last_y = self._last_touch.y

                        dx = last_x - start_x
                        dy = last_y - start_y

                        dist_x = abs(dx)
                        dist_y = abs(dy)

                        if max(dist_x, dist_y) > constants.SWIPE_MIN_DIST:
                            direction = None
                            if dist_x > dist_y:
                                direction = "RIGHT" if dx > 0 else "LEFT"
                            else:
                                direction = "DOWN" if dy > 0 else "UP"

                            if direction:
                                self.on_swipe(direction)

                self._last_touch = None
                self._swipe_start_pos = None

    def poll_once(self):
        """Poll touch once (for manual polling)."""
        self.init()
        self._check_touch()
        return self._last_touch

    def get_touch(self):
        """Get current touch point or None."""
        return self._last_touch
