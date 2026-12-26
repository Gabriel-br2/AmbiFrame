from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor


class EdgeSampler:
    SIZE, DEPTH = 100, 12

    def __init__(self, config, layout):
        self.config, self.layout = config, layout

    def sample(self, image):
        small = image.scaled(
            self.SIZE,
            self.SIZE,
            Qt.AspectRatioMode.IgnoreAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        )
        return [self._led_color(small, *led) for led in self.layout.positions()]

    def _span(self, center, width):
        a = int((center - width / 2) * self.SIZE)
        b = int((center + width / 2) * self.SIZE)
        return range(max(a, 0), min(max(b, a + 1), self.SIZE))

    def _led_color(self, image, side, x, y):
        width = 1 / self.config[side]
        depth = range(self.DEPTH)
        if side in ("top", "bottom"):
            xs = self._span(x, width)
            ys = depth if side == "top" else [self.SIZE - 1 - d for d in depth]
        else:
            ys = self._span(y, width)
            xs = depth if side == "left" else [self.SIZE - 1 - d for d in depth]
        pixels = [image.pixelColor(i, j) for i in xs for j in ys]
        rgb = [sum(v) // len(pixels) for v in zip(*(p.getRgb()[:3] for p in pixels))]
        return self._saturate(*rgb)

    def _saturate(self, r, g, b):
        h, s, v, _ = QColor(r, g, b).getHsv()
        s = min(255, s * self.config["sat"] // 100)
        return QColor.fromHsv(max(h, 0), s, v).getRgb()[:3]
