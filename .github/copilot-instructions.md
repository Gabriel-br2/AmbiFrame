# Copilot instructions

## Project layout and architecture

- `main.py` is the desktop application entry point. It creates the PyQt6 `QApplication`, applies `STYLE`, and shows `MainWindow`.
- `src/ambiframe/ui/window.py` owns the application state and coordinates the image preview, configuration, sampler, and ESP32 client.
- `src/ambiframe/sampler.py` scales an image and averages the edge pixels for each LED. `src/ambiframe/layout.py` converts the four side counts into logical LED positions and maps logical LED order to physical strip order.
- `src/ambiframe/device.py` sends HTTP requests to the ESP32. `src/ambiframe_esp32.ino` implements the matching Wi-Fi, HTTP, LED, and persistence endpoints.
- `src/ambiframe/animations.py` defines preview animations. The animation list order is the protocol mode number sent to the ESP32.
- `src/ambiframe/ui/panels.py` contains configuration controls and the image gallery; `src/ambiframe/ui/preview.py` renders the picture and LED glow.

## Running and checking

The root `requirements.txt` declares runtime and development dependencies.
`pyproject.toml` configures pytest and Ruff; the project has no build or release
script. See `README.md` for setup and `CONTRIBUTING.md` for contributor checks.

```bash
# Run the desktop app from the repository root
.venv/bin/python main.py

# Check Python syntax
.venv/bin/python -m compileall -q main.py src/ambiframe

# Run all unit tests
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 QT_QPA_PLATFORM=offscreen .venv/bin/python -m pytest

# Run one test module or test
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 QT_QPA_PLATFORM=offscreen .venv/bin/python -m pytest tests/test_layout.py
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 QT_QPA_PLATFORM=offscreen .venv/bin/python -m pytest tests/test_layout.py::test_layout_count_and_positions

# Run pre-commit checks
.venv/bin/pre-commit run --all-files

# Install PyQt6 in a new environment when .venv is unavailable
python3 -m pip install PyQt6
```

The firmware in `src/ambiframe_esp32.ino` requires Arduino ESP32 support and the `FastLED` library. Before uploading, set `SSID`, `PASS`, and `PIN` in that file. The desktop app uses HTTP port 80 on `http://<ip>/ping` and `http://<ip>/set`.

## Repository conventions

- Keep runtime configuration in `~/.config/ambiframe.json`; `Config` owns loading, saving, and the 20-entry image history.
- Preserve the split between logical LED order and physical strip order: `LedLayout.to_physical()` is used before sending colors, while `to_logical()` is used to restore preview order after animation.
- Changes to ESP32 protocol arguments or response data must be applied consistently in `Esp32Client` and `src/ambiframe_esp32.ino`. The `b`, `m`, `s`, `p`, and `c` parameters are brightness, mode, speed, power, and hexadecimal RGB data.
- When adding an animation, append it to `ANIMATIONS` and add the corresponding firmware mode in `src/ambiframe_esp32.ino`; the list index is part of the protocol.
- Use Qt signal/slot callbacks and the existing `change(key, value)` path in `MainWindow` when configuration values affect the UI or device.
- Rebuild derived counts or samples after side-count, offset, reverse, or saturation changes; `MainWindow.RESAMPLE_KEYS` lists the settings that trigger re-sampling.
- UI labels, status text, and firmware messages are predominantly Portuguese. Match that language and use the existing simple PyQt6 layout helpers in `ui/widgets.py` and `ui/panels.py`.
- Work from `src/` and `main.py`. `ambiframe_projeto.zip` is a packaged copy and should not be treated as an editable source of truth unless it is intentionally regenerated.
