import time
import subprocess
import socket
from ui import Text, Line, fonts
from menu.page import Page


class HomePage(Page):
    def __init__(self, screen):
        super().__init__(screen)
        self.name = "Home"
        self._last_min = -1

        # Widgets
        self.time_txt = None
        self.date_txt = None
        self.ip_txt = None
        self.uptime_txt = None

    def get_ip(self):
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.connect(("8.8.8.8", 80))
            ip = s.getsockname()[0]
            s.close()
            return ip
        except Exception:
            return "No IP"

    def get_uptime(self):
        try:
            # Security: Use list args to avoid shell=True
            uptime = subprocess.check_output(["uptime", "-p"]).decode().strip()
            return uptime.replace("up ", "")
        except Exception:
            return "??"

    def render(self):
        # Layout:
        # |  12:34  |  IP: ...    |
        # |  Date   |  Up: ...    |

        WIDTH = self.screen.width  # 250
        HEIGHT = self.screen.height  # 122
        DIVIDER_X = 140

        # --- Left Side (Clock) ---
        now = time.localtime()
        time_str = time.strftime("%H:%M", now)
        date_str = time.strftime("%a, %d %b", now)

        # Big Time (Centered vertically in top 2/3 roughly)
        # Font Giant is ~32px high.
        self.time_txt = Text(time_str, x=10, y=30, font=fonts.Giant)
        self.date_txt = Text(date_str, x=15, y=70, font=fonts.Medium)

        self.screen.add(self.time_txt)
        self.screen.add(self.date_txt)

        # --- Divider ---
        self.screen.add(Line(DIVIDER_X, 10, DIVIDER_X, HEIGHT - 10, width=2))

        # --- Right Side (Stats) ---
        x_right = DIVIDER_X + 10

        # Network
        self.screen.add(Text("NETWORK", x=x_right, y=20, font=fonts.Tiny))
        ip = self.get_ip()
        self.ip_txt = Text(ip, x=x_right, y=35, font=fonts.Small)
        self.screen.add(self.ip_txt)

        # Divider small
        self.screen.add(Line(x_right, 60, WIDTH - 10, 60))

        # System
        self.screen.add(Text("SYSTEM UP", x=x_right, y=70, font=fonts.Tiny))
        uptime = self.get_uptime()
        # Truncate uptime if too long
        if len(uptime) > 15:
            uptime = uptime.split(",")[0]
        self.uptime_txt = Text(uptime, x=x_right, y=85, font=fonts.Small)
        self.screen.add(self.uptime_txt)

        self._last_min = now.tm_min

    def update(self):
        # Update every minute
        now = time.localtime()
        if now.tm_min != self._last_min:
            self.time_txt.value = time.strftime("%H:%M", now)
            self.date_txt.value = time.strftime("%a, %d %b", now)
            self.ip_txt.value = self.get_ip()

            uptime = self.get_uptime()
            if len(uptime) > 15:
                uptime = uptime.split(",")[0]
            self.uptime_txt.value = uptime

            self._last_min = now.tm_min
            return True  # Request redraw
        return False
