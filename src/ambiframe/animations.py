"""Para criar uma animação: herde Animation, registre em ANIMATIONS e
adicione o mesmo número de modo em render() no firmware."""

import math


class Animation:
    name = "Estático"

    def factor(self, i, n, t, k):
        return 1.0

    def apply(self, colors, t, k):
        n = len(colors)
        return [tuple(int(v * self.factor(i, n, t, k)) for v in c) for i, c in enumerate(colors)]


class Breathing(Animation):
    name = "Respiração"

    def factor(self, i, n, t, k):
        return 1 - k * 0.6 * (0.5 - 0.5 * math.cos(t * 1.6))


class Drift(Animation):
    name = "Deriva"

    def apply(self, colors, t, k):
        n, out = len(colors), []
        for i in range(n):
            p = (i + k * n * 0.08 * math.sin(t * 0.5)) % n
            a, w = int(p) % n, p - int(p)
            out.append(tuple(int(x + (y - x) * w) for x, y in zip(colors[a], colors[(a + 1) % n])))
        return out


class Shimmer(Animation):
    name = "Cintilar"

    def factor(self, i, n, t, k):
        noise = math.sin(t * 2.3 + i * 1.7) * math.sin(t * 1.1 + i * 0.6)
        return 1 - k * 0.5 * (0.5 + 0.5 * noise)


class Wave(Animation):
    name = "Onda"

    def factor(self, i, n, t, k):
        return 1 - k * 0.7 * (0.5 - 0.5 * math.cos(2 * math.pi * i / n - t * 1.2))


def blend(a, b, w):
    return tuple(int(x + (y - x) * w) for x, y in zip(a, b))


def color_at(colors, p):
    """Cor interpolada numa posição fracionária da fita."""
    n = len(colors)
    p %= n
    a = int(p)
    return blend(colors[a % n], colors[(a + 1) % n], p - a)


class Heartbeat(Animation):
    name = "Batimento"

    def factor(self, i, n, t, k):
        beat = max(0, math.sin(t * 2.5)) ** 12 + 0.6 * max(0, math.sin(t * 2.5 - 0.7)) ** 12
        return 1 - k * 0.5 * (1 - min(1, beat))


class Comet(Animation):
    name = "Cometa"

    def factor(self, i, n, t, k):
        tail = (t * 0.2 - i / n) % 1
        return 1 - k * 0.8 * (1 - math.exp(-tail * 8))


class Tide(Animation):
    name = "Maré"

    def factor(self, i, n, t, k):
        return 1 - k * 0.6 * (0.5 + 0.5 * math.cos(4 * math.pi * i / n) * math.sin(t))


class Candle(Animation):
    name = "Vela"

    def factor(self, i, n, t, k):
        flicker = 0.25 * math.sin(t * 7.3 + i * 0.4) + 0.25 * math.sin(t * 11.9 + i * 0.9)
        return 1 - k * 0.45 * (0.5 + flicker)


class Rotation(Animation):
    name = "Rotação"

    def apply(self, colors, t, k):
        n = len(colors)
        return [color_at(colors, i + t * k * n * 0.05) for i in range(n)]


class Fireflies(Animation):
    name = "Vagalumes"

    def factor(self, i, n, t, k):
        spark = max(0, math.sin(t * 0.9 + i * 2.399)) ** 6
        return 1 - k * 0.6 * (1 - spark)


class Aurora(Animation):
    name = "Aurora"

    def apply(self, colors, t, k):
        n = len(colors)
        return [
            tuple(
                int(v * (1 - k * 0.35 * (1 + math.sin(4 * math.pi * i / n + t * 0.6 + j * 2.1))))
                for j, v in enumerate(c)
            )
            for i, c in enumerate(colors)
        ]


class Rain(Animation):
    name = "Chuva"

    def factor(self, i, n, t, k):
        phase = (t * 0.35 + i * 0.618) % 1
        return 1 - k * 0.7 * (1 - math.exp(-phase * 6))


class Meeting(Animation):
    name = "Encontro"

    def factor(self, i, n, t, k):
        d = min(i / n, 1 - i / n) * 2
        return 1 - k * 0.6 * (0.5 - 0.5 * math.cos(2 * math.pi * d - t * 1.5))


class Melt(Animation):
    name = "Fusão"

    def apply(self, colors, t, k):
        n = len(colors)
        step = max(1, n // 8)
        w = k * (0.5 + 0.5 * math.sin(t * 0.8))
        return [
            blend(c, blend(colors[(i - step) % n], colors[(i + step) % n], 0.5), w)
            for i, c in enumerate(colors)
        ]


# A posição na lista é o número do modo enviado ao ESP32.
ANIMATIONS = [
    Animation(),
    Breathing(),
    Drift(),
    Shimmer(),
    Wave(),
    Heartbeat(),
    Comet(),
    Tide(),
    Candle(),
    Rotation(),
    Fireflies(),
    Aurora(),
    Rain(),
    Meeting(),
    Melt(),
]
