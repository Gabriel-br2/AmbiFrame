#!/usr/bin/env python3

import sys

from PyQt6.QtWidgets import QApplication

from src.ambiframe.ui.style import STYLE
from src.ambiframe.ui.window import MainWindow


def main():
    app = QApplication(sys.argv)
    app.setStyleSheet(STYLE)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
