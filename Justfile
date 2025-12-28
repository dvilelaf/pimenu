# PiMenu - Waveshare e-Paper Justfile
# Usage: just <command>

# Default target
default:
    @just --list

# Raspberry Pi SSH host
PI_HOST := "pi0_wifi"
PI_DIR := "~/pimenu"

# ============================================================
# Development
# ============================================================

# Format code (ruff)
format:
    uv run ruff check --fix
    uv run ruff format

# Check code (lint + types)
check:
    uv run ruff check
    uv run mypy .

# ============================================================
# Raspberry Pi - Connection
# ============================================================

# SSH into the Pi
ssh:
    @ssh {{PI_HOST}}

# Show Pi system info
info:
    @ssh {{PI_HOST}} "echo 'Hostname:' && hostname && echo '' && echo 'IP:' && hostname -I && echo '' && echo 'Uptime:' && uptime && echo '' && echo 'Memory:' && free -h | head -2"

# ============================================================
# Raspberry Pi - Deployment
# ============================================================

# Deploy vendor libraries (Waveshare)
deploy-vendor:
    @echo "Deploying vendor libraries..."
    @ssh {{PI_HOST}} "mkdir -p {{PI_DIR}}/vendor"
    @rsync -avz -e ssh src/vendor/ {{PI_HOST}}:{{PI_DIR}}/vendor/

# Deploy UI framework to Pi
deploy-ui:
    @echo "Deploying UI framework to {{PI_HOST}}..."
    @ssh {{PI_HOST}} "mkdir -p {{PI_DIR}}/ui {{PI_DIR}}/examples"
    @cat src/ui/__init__.py | ssh {{PI_HOST}} "cat > {{PI_DIR}}/ui/__init__.py"
    @cat src/ui/constants.py | ssh {{PI_HOST}} "cat > {{PI_DIR}}/ui/constants.py"
    @cat src/ui/fonts.py | ssh {{PI_HOST}} "cat > {{PI_DIR}}/ui/fonts.py"
    @cat src/ui/widgets.py | ssh {{PI_HOST}} "cat > {{PI_DIR}}/ui/widgets.py"
    @cat src/ui/touch.py | ssh {{PI_HOST}} "cat > {{PI_DIR}}/ui/touch.py"
    @cat src/ui/screen.py | ssh {{PI_HOST}} "cat > {{PI_DIR}}/ui/screen.py"
    @cat examples/hello_touch.py | ssh {{PI_HOST}} "cat > {{PI_DIR}}/examples/hello_touch.py"
    @cat examples/menu_demo.py | ssh {{PI_HOST}} "cat > {{PI_DIR}}/examples/menu_demo.py"
    @cat examples/epaper_hello.py | ssh {{PI_HOST}} "cat > {{PI_DIR}}/examples/epaper_hello.py"
    @cat examples/epaper_lib.py | ssh {{PI_HOST}} "cat > {{PI_DIR}}/examples/epaper_lib.py"
    @echo "UI framework deployed!"

# Deploy Menu Application (full deployment)
deploy-menu: deploy-vendor deploy-ui
    @echo "Deploying Menu App to {{PI_HOST}}..."
    @ssh {{PI_HOST}} "mkdir -p {{PI_DIR}}/menu/pages {{PI_DIR}}/core {{PI_DIR}}/services"
    @cat src/menu/page.py | ssh {{PI_HOST}} "cat > {{PI_DIR}}/menu/page.py"
    @cat src/menu/pages/home.py | ssh {{PI_HOST}} "cat > {{PI_DIR}}/menu/pages/home.py"
    @cat src/menu/pages/storage.py | ssh {{PI_HOST}} "cat > {{PI_DIR}}/menu/pages/storage.py"
    @cat src/core/__init__.py | ssh {{PI_HOST}} "cat > {{PI_DIR}}/core/__init__.py"
    @cat src/core/config.py | ssh {{PI_HOST}} "cat > {{PI_DIR}}/core/config.py"
    @cat src/core/app.py | ssh {{PI_HOST}} "cat > {{PI_DIR}}/core/app.py"
    @cat src/main.py | ssh {{PI_HOST}} "cat > {{PI_DIR}}/main.py"
    @cat services/epaper-menu.service | ssh {{PI_HOST}} "cat > {{PI_DIR}}/services/epaper-menu.service"
    @echo "Menu App deployed!"

# Run full setup on the Pi (installs dependencies)
setup:
    @echo "Running setup on {{PI_HOST}}..."
    @cat setup.sh | ssh {{PI_HOST}} "bash -s"

# ============================================================
# Raspberry Pi - Service Management
# ============================================================

# Install Systemd Service (requires sudo on Pi)
install-service: deploy-menu
    @echo "Installing systemd service on {{PI_HOST}}..."
    @echo "Run these commands on the Pi:"
    @echo "  sudo cp ~/pimenu/services/epaper-menu.service /etc/systemd/system/"
    @echo "  sudo systemctl daemon-reload"
    @echo "  sudo systemctl enable epaper-menu"
    @echo "  sudo systemctl start epaper-menu"

# Stop Systemd Service
stop-service:
    @ssh {{PI_HOST}} "sudo systemctl stop epaper-menu 2>/dev/null || pkill -f 'python3.*main'"

# Restart Systemd Service
restart-service:
    @ssh {{PI_HOST}} "sudo systemctl restart epaper-menu"

# Show service status
service-status:
    @ssh {{PI_HOST}} "systemctl status epaper-menu --no-pager || ps aux | grep -E 'python.*main'"

# ============================================================
# Raspberry Pi - Demos
# ============================================================

# Run touch demo (interactive - shows touch coordinates)
touch-demo: stop-service
    @sleep 2
    ssh {{PI_HOST}} "python3 {{PI_DIR}}/examples/hello_touch.py"

# Run menu demo (interactive - touchable buttons)
menu-demo: stop-service
    @sleep 2
    ssh {{PI_HOST}} "python3 {{PI_DIR}}/examples/menu_demo.py"

# Run hello world demo
hello: stop-service
    @sleep 2
    ssh {{PI_HOST}} "python3 {{PI_DIR}}/examples/epaper_hello.py"

# Clear the e-Paper display
clear: stop-service
    @sleep 2
    ssh {{PI_HOST}} "python3 -c \"import sys; sys.path.append('/home/david/pimenu/vendor/waveshare/lib'); from TP_lib import epd2in13_V3; epd = epd2in13_V3.EPD(); epd.init(epd.FULL_UPDATE); epd.Clear(0xFF); epd.sleep(); print('Display cleared')\""

# Display custom text on the e-Paper
show TEXT: stop-service
    @sleep 2
    ssh {{PI_HOST}} "python3 -c \"import sys; sys.path.append('/home/david/pimenu/vendor/waveshare/lib'); from TP_lib import epd2in13_V3; from PIL import Image, ImageDraw, ImageFont; epd = epd2in13_V3.EPD(); epd.init(epd.FULL_UPDATE); epd.Clear(0xFF); img = Image.new('1', (250, 122), 255); draw = ImageDraw.Draw(img); font = ImageFont.truetype('/home/david/pimenu/vendor/waveshare/pic/Font.ttc', 20); draw.text((10, 50), '{{TEXT}}', font=font, fill=0); epd.display(epd.getbuffer(img.transpose(Image.ROTATE_90))); epd.sleep(); print('Displayed: {{TEXT}}')\""
