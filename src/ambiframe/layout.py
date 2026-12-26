class LedLayout:
    """Posição dos LEDs (horário, a partir do canto superior esquerdo) e ordem na fita."""

    SIDES = ("top", "right", "bottom", "left")

    def __init__(self, config):
        self.config = config

    def count(self):
        return sum(self.config[s] for s in self.SIDES)

    def positions(self):
        """Lista de (lado, x, y), com x e y entre 0 e 1."""
        for side in self.SIDES:
            n = self.config[side]
            for i in range(n):
                f = (i + 0.5) / n
                x, y = {"top": (f, 0), "right": (1, f), "bottom": (1 - f, 1), "left": (0, 1 - f)}[
                    side
                ]
                yield side, x, y

    def _order(self, n):
        step = -1 if self.config["reverse"] else 1
        return [(self.config["offset"] + step * i) % n for i in range(n)]

    def to_physical(self, colors):
        out = list(colors)
        for color, j in zip(colors, self._order(len(colors))):
            out[j] = color
        return out

    def to_logical(self, colors):
        return [colors[j] for j in self._order(len(colors))]
