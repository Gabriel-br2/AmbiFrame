from PyQt6.QtCore import QSize, Qt, pyqtSignal
from PyQt6.QtGui import QIcon, QPixmap
from PyQt6.QtWidgets import QCheckBox, QComboBox, QLineEdit, QListWidget, QListWidgetItem, QSpinBox

from ..animations import ANIMATIONS
from .widgets import Section, button, slider


class NetworkSection(Section):
    title = "Rede e LEDs"

    def __init__(self, config, change, ping, send):
        super().__init__()
        ip = QLineEdit(config["ip"])
        ip.textChanged.connect(lambda s: change("ip", s.strip()))
        self.form.addRow("IP do ESP32", ip)
        for key, label, low, high in (
            ("top", "LEDs em cima", 1, 75),
            ("right", "LEDs à direita", 1, 75),
            ("bottom", "LEDs embaixo", 1, 75),
            ("left", "LEDs à esquerda", 1, 75),
            ("offset", "LED inicial", 0, 299),
        ):
            box = QSpinBox(minimum=low, maximum=high)
            box.setValue(config[key])
            box.valueChanged.connect(lambda v, k=key: change(k, v))
            self.form.addRow(label, box)
        for key, label in (
            ("reverse", "Fita no sentido anti-horário"),
            ("auto", "Enviar automaticamente"),
        ):
            check = QCheckBox(label, checked=config[key])
            check.toggled.connect(lambda v, k=key: change(k, v))
            self.form.addRow(check)
        self.form.addRow(button("Testar conexão", ping))
        self.form.addRow(button("Enviar para o ESP32", send))


class LightSection(Section):
    title = "Luz e animação"

    def __init__(self, config, change):
        super().__init__()
        mode = QComboBox()
        mode.addItems([a.name for a in ANIMATIONS])
        mode.setCurrentIndex(config["mode"])
        mode.currentIndexChanged.connect(lambda i: change("mode", i))
        self.form.addRow("Animação", mode)
        for key, label, low, high in (
            ("bright", "Brilho", 0, 100),
            ("speed", "Velocidade", 1, 30),
            ("power", "Potência", 0, 100),
            ("sat", "Saturação", 50, 200),
        ):
            self.form.addRow(label, slider(config[key], low, high, lambda v, k=key: change(k, v)))


class GallerySection(Section):
    title = "Imagens"
    selected = pyqtSignal(str)
    EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}

    def __init__(self):
        super().__init__()
        self.items = QListWidget()
        self.items.setViewMode(QListWidget.ViewMode.IconMode)
        self.items.setResizeMode(QListWidget.ResizeMode.Adjust)
        self.items.setIconSize(QSize(80, 60))
        self.items.setMinimumHeight(180)
        self.items.itemClicked.connect(
            lambda it: self.selected.emit(it.data(Qt.ItemDataRole.UserRole))
        )
        self.form.addRow(self.items)

    def add(self, path):
        pixmap = QPixmap(path)
        if pixmap.isNull():
            return
        icon = QIcon(pixmap.scaled(160, 120, Qt.AspectRatioMode.KeepAspectRatio))
        item = QListWidgetItem(icon, "")
        item.setData(Qt.ItemDataRole.UserRole, path)
        item.setToolTip(path)
        self.items.addItem(item)

    def show_paths(self, paths):
        self.items.clear()
        for path in paths:
            self.add(path)

    def show_folder(self, folder):
        files = sorted(p for p in folder.iterdir() if p.suffix.lower() in self.EXTENSIONS)
        self.show_paths([str(p) for p in files[:200]])
