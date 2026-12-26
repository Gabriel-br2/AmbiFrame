from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QFormLayout, QPushButton, QSlider, QToolButton, QVBoxLayout, QWidget


def button(text, action):
    b = QPushButton(text)
    b.clicked.connect(lambda _: action())
    return b


def slider(value, low, high, action):
    s = QSlider(Qt.Orientation.Horizontal, minimum=low, maximum=high)
    s.setValue(value)
    s.valueChanged.connect(action)
    return s


class Section(QWidget):
    """Bloco colapsável. Subclasses adicionam linhas em self.form."""

    title = ""

    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        self.header = QToolButton(text=self.title, checkable=True, checked=True)
        self.header.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextBesideIcon)
        self.header.setArrowType(Qt.ArrowType.DownArrow)
        self.body = QWidget()
        self.form = QFormLayout(self.body)
        self.header.toggled.connect(self._toggle)
        layout.addWidget(self.header)
        layout.addWidget(self.body)

    def _toggle(self, opened):
        self.body.setVisible(opened)
        arrow = Qt.ArrowType.DownArrow if opened else Qt.ArrowType.RightArrow
        self.header.setArrowType(arrow)
