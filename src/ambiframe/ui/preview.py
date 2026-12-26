from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QPainter, QPen, QRadialGradient
from PyQt6.QtWidgets import QWidget


class Preview(QWidget):
    def __init__(self, layout, frame_source, brightness):
        super().__init__()
        self.led_layout, self.frame_source, self.brightness = layout, frame_source, brightness
        self.image, self.hide_picture = None, False
        self.setMinimumSize(480, 380)

    def paintEvent(self, _):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        rect = self._frame_rect()
        leds = [
            (QPointF(rect.left() + x * rect.width(), rect.top() + y * rect.height()), c)
            for (_, x, y), c in zip(self.led_layout.positions(), self.frame_source())
        ]
        self._draw_glow(painter, leds)
        if self.hide_picture or not self.image:
            self._draw_leds(painter, rect, leds)
        else:
            self._draw_picture(painter, rect)

    def _frame_rect(self):
        ratio = self.image.width() / self.image.height() if self.image else 1.5
        w = min(self.width() * 0.68, self.height() * 0.68 * ratio)
        h = w / ratio
        return QRectF((self.width() - w) / 2, (self.height() - h) / 2, w, h)

    def _draw_glow(self, painter, leds):
        alpha = int(110 * (self.brightness() / 100) ** 0.5)
        radius = min(self.width(), self.height()) * 0.17
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setCompositionMode(QPainter.CompositionMode.CompositionMode_Plus)
        for point, color in leds:
            gradient = QRadialGradient(point, radius)
            gradient.setColorAt(0, QColor(*color, alpha))
            gradient.setColorAt(1, QColor(*color, 0))
            painter.setBrush(gradient)
            painter.drawEllipse(point, radius, radius)
        painter.setCompositionMode(QPainter.CompositionMode.CompositionMode_SourceOver)

    def _draw_leds(self, painter, rect, leds):
        for point, color in leds:
            painter.setBrush(QColor(*color))
            painter.drawEllipse(point, 3.5, 3.5)
        if not self.image:
            painter.setPen(QColor("#ccc"))
            painter.drawText(rect, Qt.AlignmentFlag.AlignCenter, "Abra uma imagem para começar")

    def _draw_picture(self, painter, rect):
        painter.drawImage(rect, self.image)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(QPen(QColor("#2b2622"), 12))
        painter.drawRect(rect.adjusted(-6, -6, 6, 6))
