import time
from pathlib import Path

from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QColor, QImage, QPainter
from PyQt6.QtWidgets import (
    QCheckBox,
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from ..animations import ANIMATIONS
from ..config import Config
from ..device import Esp32Client
from ..layout import LedLayout
from ..sampler import EdgeSampler
from .panels import GallerySection, LightSection, NetworkSection
from .preview import Preview
from .widgets import button


class MainWindow(QWidget):
    RESAMPLE_KEYS = {"top", "right", "bottom", "left", "sat"}

    def __init__(self):
        super().__init__()
        self.config = Config()
        self.layout_leds = LedLayout(self.config)
        self.sampler = EdgeSampler(self.config, self.layout_leds)
        self.device = Esp32Client(self.config)
        self.colors, self.start = [], time.monotonic()
        self.setWindowTitle("AmbiFrame")
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.resize(1100, 700)
        self.debounce = QTimer(self, singleShot=True, interval=300)
        self.debounce.timeout.connect(self.send)
        self._build_ui()
        self._restore_history()
        self.timer = QTimer(self, interval=40)
        self.timer.timeout.connect(self.preview.update)
        self.timer.start()

    def _build_ui(self):
        self.preview = Preview(self.layout_leds, self.current_frame, lambda: self.config["bright"])
        self.status = QLabel("Pronto")
        self.device.status.connect(self.status.setText)
        left = QVBoxLayout()
        left.addLayout(self._build_toolbar())
        left.addWidget(self.preview, 1)
        left.addWidget(self.status)
        root = QHBoxLayout(self)
        root.addLayout(left, 1)
        root.addWidget(self._build_side_panel())

    def _build_toolbar(self):
        bar = QHBoxLayout()
        bar.addWidget(button("Abrir imagem", self.open_image))
        bar.addWidget(button("Abrir pasta", self.open_folder))
        hide = QCheckBox("Esconder retrato")
        hide.toggled.connect(lambda v: setattr(self.preview, "hide_picture", v))
        bar.addWidget(hide)
        bar.addStretch()
        bar.addWidget(button("Painel", lambda: self.panel.setVisible(not self.panel.isVisible())))
        return bar

    def _build_side_panel(self):
        self.gallery = GallerySection()
        self.gallery.selected.connect(self.load_image)
        content = QWidget()
        column = QVBoxLayout(content)
        for section in (
            NetworkSection(self.config, self.change, self.device.ping, self.send),
            LightSection(self.config, self.change),
            self.gallery,
        ):
            column.addWidget(section)
        column.addStretch()
        self.panel = QScrollArea(widgetResizable=True)
        self.panel.setWidget(content)
        self.panel.setFixedWidth(330)
        return self.panel

    def _restore_history(self):
        history = self.config["history"]
        self.gallery.show_paths(history)
        if history:
            self.load_image(history[0], remember=False)

    def current_frame(self):
        if not self.colors:
            return [(60, 60, 70)] * self.layout_leds.count()
        t = (time.monotonic() - self.start) * self.config["speed"] / 10
        physical = self.layout_leds.to_physical(self.colors)
        frame = ANIMATIONS[self.config["mode"]].apply(physical, t, self.config["power"] / 100)
        return self.layout_leds.to_logical(frame)

    def change(self, key, value):
        self.config[key] = value
        if key in self.RESAMPLE_KEYS and self.preview.image:
            self.colors = self.sampler.sample(self.preview.image)
        if key != "ip" and self.config["auto"]:
            self.debounce.start()

    def load_image(self, path, remember=True):
        image = QImage(path)
        if image.isNull():
            self.status.setText("Não foi possível abrir essa imagem. Escolha outra.")
            return
        self.preview.image, self.colors = image, self.sampler.sample(image)
        if remember:
            if path not in self.config["history"]:
                self.gallery.add(path)
            self.config.remember(path)
            if self.config["auto"]:
                self.debounce.start()

    def open_image(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Abrir imagem", "", "Imagens (*.jpg *.jpeg *.png *.bmp *.webp)"
        )
        if path:
            self.load_image(path)

    def open_folder(self):
        folder = QFileDialog.getExistingDirectory(self, "Pasta de imagens")
        if folder:
            self.gallery.show_folder(Path(folder))

    def send(self):
        if not self.colors:
            self.status.setText("Abra uma imagem antes de enviar.")
            return
        self.device.send(self.layout_leds.to_physical(self.colors))

    def paintEvent(self, _):
        QPainter(self).fillRect(self.rect(), QColor(0, 0, 0, 191))

    def closeEvent(self, event):
        self.config.save()
        event.accept()
