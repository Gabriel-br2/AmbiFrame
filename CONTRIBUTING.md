# Contributing

Thanks for contributing to AmbiFrame. The desktop application is Python 3.12
and PyQt6; the ESP32 firmware is an Arduino sketch using FastLED.

## Set up the development environment

From the repository root:

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

Run the application with `.venv/bin/python main.py`.

## Checks

Run the full test suite with Qt configured for headless use:

```bash
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 QT_QPA_PLATFORM=offscreen .venv/bin/python -m pytest
```

Run a focused test module when appropriate, for example:

```bash
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 QT_QPA_PLATFORM=offscreen .venv/bin/python -m pytest tests/test_layout.py
```

Install and run the configured pre-commit hooks:

```bash
.venv/bin/pre-commit install
.venv/bin/pre-commit run --all-files
```

The GitHub Actions workflow runs the test suite on pushes and pull requests
using Python 3.12. The pre-commit configuration runs whitespace, YAML, large
file, and Ruff checks.

## Changes

- Keep source changes in `main.py` and `src/`; `ambiframe_projeto.zip`, if
  present, is a packaged copy rather than the source of truth.
- Keep ESP32 protocol changes consistent between `src/ambiframe/device.py` and
  `src/ambiframe_esp32.ino`.
- Do not commit personal Wi-Fi credentials or other secrets. Configure them
  locally in the firmware before uploading.
- Before submitting a change, run the relevant tests and pre-commit checks and
  describe user-visible behavior changes.

## Firmware testing

Firmware changes require an Arduino ESP32 toolchain and the FastLED library.
Hardware behavior cannot be covered by the Python test suite; test firmware
changes on the target hardware when available.
