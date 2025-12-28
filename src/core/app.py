import sys
import time
import signal
import logging
from .config import setup_paths

# Ensure paths are set before importing UI
setup_paths()

from ui.screen import Screen  # noqa: E402
from menu.page import PageManager  # noqa: E402
from menu.pages.home import HomePage  # noqa: E402
from menu.pages.storage import StoragePage  # noqa: E402


class App:
    def __init__(self):
        self.running = False
        self.screen = None
        self.manager = None
        self._setup_logging()
        self._setup_signal_handlers()

    def _setup_logging(self):
        logging.basicConfig(
            filename="/home/david/menu.log",
            level=logging.INFO,
            format="%(asctime)s %(levelname)s: %(message)s",
        )

    def _setup_signal_handlers(self):
        signal.signal(signal.SIGTERM, self._handle_shutdown)
        signal.signal(signal.SIGINT, self._handle_shutdown)

    def _handle_shutdown(self, signum, frame):
        logging.info(f"Signal {signum} received. Shutting down...")
        self.stop()
        sys.exit(0)

    def initialize(self):
        """Initialize hardware and UI components."""
        logging.info("Initializing App...")
        try:
            self.screen = Screen(landscape=True)
            self.manager = PageManager(self.screen)

            # Register Pages
            self.manager.add_page(HomePage(self.screen))
            self.manager.add_page(StoragePage(self.screen))

            # Initial Setup
            self.manager.set_page(0)

            # Force BASE render to clear artifacts
            logging.info("Performing initial BASE render...")
            self.screen.epd.init(self.screen.epd.FULL_UPDATE)
            self.screen.epd.Clear(0xFF)
            self.screen._render(update_mode="BASE")

            self.screen.touch.start()
            self.running = True
            logging.info("App Initialized Successfully")

        except Exception as e:
            logging.error(f"Initialization Failed: {e}", exc_info=True)
            raise

    def run(self):
        """Main Event Loop."""
        if not self.running:
            self.initialize()

        logging.info("Starting Main Loop")
        refresh_count = 0
        last_update_time = 0

        try:
            while self.running:
                # 1. UI Rendering (Fast Loop)
                if self.screen._needs_refresh:
                    refresh_count += 1
                    if getattr(self.screen, "_force_next_full", False) or refresh_count >= 10:
                        self.screen._render(update_mode="FULL")
                        refresh_count = 0
                        self.screen._force_next_full = False
                    else:
                        self.screen._render(update_mode="PARTIAL")

                # 2. Logic Updates (Slow Loop - 1Hz)
                now = time.time()
                if now - last_update_time >= 1.0:
                    if self.manager.active_page and self.manager.update():
                        self.screen.refresh()
                    last_update_time = now

                time.sleep(0.05)

        except Exception as e:
            logging.error(f"Runtime Error: {e}", exc_info=True)
        finally:
            self.stop()

    def stop(self):
        """Cleanup resources."""
        self.running = False
        if self.screen:
            try:
                logging.info("Clearing screen on exit...")
                self.screen.epd.init(self.screen.epd.FULL_UPDATE)
                self.screen.epd.Clear(0xFF)
                self.screen.epd.sleep()
                self.screen.stop()
            except Exception as e:
                logging.error(f"Cleanup Error: {e}")
