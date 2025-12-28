from pathlib import Path
import sys

# Base Directory (Project Root)
# Assumes this file is in pimenu/core/config.py, so resolve parents[1]
BASE_DIR = Path(__file__).resolve().parent.parent

# Vendor Directory
VENDOR_DIR = BASE_DIR / "vendor" / "waveshare"
LIB_DIR = VENDOR_DIR / "lib"
ASSETS_DIR = VENDOR_DIR / "pic"

# Logs
LOG_FILE = Path("/home/david/menu.log")  # Kept as absolute for persistence outside repo


def setup_paths():
    """Inject vendor libraries into sys.path."""
    if str(LIB_DIR) not in sys.path:
        sys.path.insert(0, str(LIB_DIR))


# Constants
DISPLAY_WIDTH = 122
DISPLAY_HEIGHT = 250
