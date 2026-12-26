import json
from pathlib import Path


class Config:
    PATH = Path.home() / ".config" / "ambiframe.json"
    DEFAULTS = dict(
        ip="ambilight.local",
        top=20,
        right=14,
        bottom=20,
        left=14,
        offset=0,
        reverse=False,
        auto=True,
        bright=60,
        mode=0,
        speed=10,
        power=50,
        sat=120,
        history=[],
    )

    def __init__(self):
        self.data = {
            key: value.copy() if isinstance(value, list) else value
            for key, value in self.DEFAULTS.items()
        }
        try:
            self.data.update(json.loads(self.PATH.read_text()))
        except (OSError, ValueError):
            pass

    def __getitem__(self, key):
        return self.data[key]

    def __setitem__(self, key, value):
        self.data[key] = value

    def remember(self, path):
        others = [p for p in self["history"] if p != path]
        self["history"] = [path, *others][:20]

    def save(self):
        self.PATH.parent.mkdir(parents=True, exist_ok=True)
        self.PATH.write_text(json.dumps(self.data))
