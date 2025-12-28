# PiMenu - Raspberry Pi Zero 2W e-Paper Interface

A modular, touch-enabled menu system for the Waveshare 2.13" Touch e-Paper HAT.

## Hardware

- **Display**: Waveshare 2.13" Touch e-Paper HAT (250×122 pixels)
- **Driver**: V3 (epd2in13_V3)
- **Touch Controller**: GT1151 (I2C)
- **Tested on**: Raspberry Pi Zero 2W with DietPi

## Project Structure

```
pimenu/
├── src/                    # Core application code
│   ├── main.py             # Application entry point
│   ├── core/               # Configuration and main app logic
│   ├── menu/               # Menu pages and logic
│   ├── ui/                 # Graphical framework (widgets, screen)
│   └── vendor/             # Waveshare drivers
├── examples/               # Standalone demo scripts
├── services/               # Systemd service file
├── Justfile                # Build and deploy commands
├── setup.sh                # Pi setup script
├── pyproject.toml          # Python project config
└── uv.lock                 # Dependency lock file
```

## Installation (Raspberry Pi)

### 1. Deploy to Pi
```bash
just deploy-menu
```

### 2. Install Service
SSH into the Pi and run:
```bash
sudo cp ~/pimenu/services/epaper-menu.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable epaper-menu
sudo systemctl start epaper-menu
```

The service runs as user `david` from `/home/david/pimenu`.

## Development

| Command | Description |
|---------|-------------|
| `just format` | Format code (ruff) |
| `just check` | Lint + type check |
| `just ssh` | SSH into the Pi |
| `just hello` | Run hello world demo |
| `just touch-demo` | Run touch coordinate tester |
| `just menu-demo` | Run interactive menu demo |
| `just clear` | Clear the display |
| `just show "text"` | Display custom text |

## UI Framework

The project includes a custom widget-based UI framework with touch support.

### Features

- **Partial Refresh**: Smooth updates without flickering
- **Touch Calibration**: Accurate touch in landscape mode
- **Widgets**: `Button`, `Text`, `Rect`, `Line`, `ProgressBar`, `LabeledValue`

### Usage

```python
from ui import Screen, Text, Button

def on_click():
    print("Clicked!")

screen = Screen(landscape=True)
screen.add(Text("My App", x=10, y=10, size=24))
screen.add(Button("Press Me", x=10, y=50, on_click=on_click))
screen.run()
```

## Manual Setup (if not using `just deploy`)

1. **Enable SPI and I2C**:
   ```bash
   sudo raspi-config nonint do_spi 0
   sudo raspi-config nonint do_i2c 0
   sudo reboot
   ```

2. **Install dependencies**:
   ```bash
   sudo apt-get install -y python3-pip python3-pil python3-numpy \
       python3-gpiozero python3-spidev python3-smbus python3-lgpio
   ```

3. **Add user to hardware groups**:
   ```bash
   sudo usermod -a -G spi,i2c,gpio $USER
   ```

## Troubleshooting

| Problem | Solution |
|---------|----------|
| Permission denied on `/dev/spidev*` | `sudo usermod -a -G spi,i2c,gpio $USER` then re-login |
| GPIO busy | Kill any running python processes: `pkill -f python3` |
| No module named 'lgpio' | `sudo apt-get install python3-lgpio` |

## Resources

- [Waveshare Wiki](https://www.waveshare.com/wiki/2.13inch_Touch_e-Paper_HAT_Manual)
- [Product Page](https://www.waveshare.com/product/raspberry-pi/displays/e-paper/2.13inch-touch-e-paper-hat-with-case.htm)

## License

MIT
