# AmbiFrame

AmbiFrame is a PyQt6 desktop application that samples the edges of an image and
sends the resulting LED colors to an ESP32-controlled WS2812B strip. It includes
an image preview, LED layout controls, animations, and an image history.

## Requirements

- Python 3.12
- An ESP32 board and WS2812B-compatible LED strip to use the hardware features
- Arduino ESP32 support and the FastLED library to build the firmware

## Run the desktop app

From the repository root, create an environment and install the dependencies:

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python main.py
```

The app communicates with the ESP32 over HTTP on port 80. Its default device
address is `ambilight.local`; it can be changed in the app's network settings.

## ESP32 firmware

Open `src/ambiframe_esp32.ino` in the Arduino IDE or your Arduino build
environment. Install ESP32 board support and FastLED, then set `SSID` and `PASS`
to the local Wi-Fi credentials before uploading. The sketch uses GPIO 5 by
default; change `PIN` if needed for your hardware.

The firmware provides `/ping` and `/set` HTTP endpoints without authentication.
Use it only on a trusted local network and do not expose its port to the
internet. Do not commit your real Wi-Fi credentials.

## Configuration and images

The desktop app stores its settings and the paths of up to 20 recent images in
`~/.config/ambiframe.json` on Linux. The images themselves are not copied into
the repository or this configuration file. The most recently used image is
loaded again when the app starts.

## Development

Run the test suite from the repository root:

```bash
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 QT_QPA_PLATFORM=offscreen .venv/bin/python -m pytest
```

Install the repository's pre-commit hooks and run them against all files:

```bash
.venv/bin/pre-commit install
.venv/bin/pre-commit run --all-files
```

See [CONTRIBUTING.md](CONTRIBUTING.md) for development and review guidance.

## Project layout

- `main.py` starts the desktop application.
- `src/ambiframe/ui/` contains the PyQt6 window, panels, and preview.
- `src/ambiframe/sampler.py` samples image edge colors; `layout.py` maps
  logical LED positions and physical strip order.
- `src/ambiframe/animations.py` defines the animation modes.
- `src/ambiframe/device.py` communicates with the ESP32.
- `src/ambiframe_esp32.ino` contains the ESP32 firmware.
- `tests/` contains the Python unit tests.

## License

This project is licensed under the MIT License. See [LICENSE](LICENSE).
