import shutil
from ui import Text, ProgressBar, fonts
from menu.page import Page


class StoragePage(Page):
    def __init__(self, screen):
        super().__init__(screen)
        self.name = "Storage"

    def get_disk_usage(self):
        total, used, free = shutil.disk_usage("/")
        gb = 1024**3
        return total / gb, used / gb, free / gb

    def render(self):
        total, used, free = self.get_disk_usage()
        percent = used / total

        # Title
        self.screen.add(Text("Disk Usage", x=10, y=5, font=fonts.Medium))

        # Progress Bar
        bar = ProgressBar(x=10, y=35, width=230, height=20, value=percent, max_value=1.0)
        self.screen.add(bar)

        # Details
        self.screen.add(
            Text(f"Used: {used:.1f} GB ({int(percent * 100)}%)", x=10, y=65, font=fonts.Small)
        )
        self.screen.add(Text(f"Free: {free:.1f} GB", x=10, y=85, font=fonts.Small))
        self.screen.add(Text(f"Total: {total:.1f} GB", x=10, y=105, font=fonts.Small))

    def update(self):
        # Disk usage doesn't change fast enough to poll constantly
        return False
