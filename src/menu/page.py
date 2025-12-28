import time
from ui import Screen


class Page:
    """Base class for menu pages."""

    def __init__(self, screen):
        self.screen = screen
        self.name = "Page"

    def update(self):
        """Update page data (called periodically). Returns True if redraw needed."""
        return False

    def render(self):
        """Render page content to screen."""
        pass

    def on_enter(self):
        """Called when page becomes active."""
        pass

    def on_exit(self):
        """Called when page is left."""
        pass


class PageManager:
    """Manages pages and navigation."""

    def __init__(self, screen: Screen):
        self.screen = screen
        self.pages: list[Page] = []
        self.current_index = 0
        self.active_page = None

        # Bind swipe handler
        self.screen.touch.on_swipe = self.on_swipe

        # Last update time for periodic updates
        self._last_update = 0

    def add_page(self, page: Page):
        self.pages.append(page)
        if len(self.pages) == 1:
            self.set_page(0)

    def set_page(self, index):
        if 0 <= index < len(self.pages):
            if self.active_page:
                self.active_page.on_exit()

            self.current_index = index
            self.active_page = self.pages[index]
            self.active_page.on_enter()

            # Initial render
            self.draw_page()

    def draw_page(self):
        """Draw current page with Cleansing (Double-Partial) refresh."""
        self.screen.clear()

        # 1. Clear text/content (Double-Partial Strategy)
        # Note: screen.clear() removes widgets but doesn't force a white-out on screen
        # unless refresh is called. We want to wipe previous content.

        # Ideally, we should perform a "clean" refresh here if switching pages.
        # But since we're redrawing the whole UI, we can just clear widgets,
        # add new widgets, and let screen.refresh() handle it.
        # BUT for double-partial cleansing, we might want to refresh EMPTY first?

        # Strategy:
        # 1. screen.clear() -> Removes widgets
        # 2. screen.refresh() -> Draws white (clears previous ghosting)
        # 3. Wait 0.2s
        # 4. active_page.render() -> Adds new widgets
        # 5. screen.refresh() -> Draws new content

        self.screen.refresh()  # Clear (write white)
        time.sleep(0.3)

        self.active_page.render()
        self.screen.refresh()

    def on_swipe(self, direction):
        if direction == "LEFT":
            # Next page
            new_index = (self.current_index + 1) % len(self.pages)
            self.set_page(new_index)
            print(f"Swiped LEFT -> Page {new_index}")

        elif direction == "RIGHT":
            # Previous page
            new_index = (self.current_index - 1) % len(self.pages)
            self.set_page(new_index)
            print(f"Swiped RIGHT -> Page {new_index}")

    def update(self):
        """Periodic update loop."""
        if self.active_page:
            if self.active_page.update():
                # If page requests update, just refresh (no need to double-cleanse for minor updates)
                self.screen.refresh()
