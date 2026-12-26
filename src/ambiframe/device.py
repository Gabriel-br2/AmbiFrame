import threading
import urllib.parse
import urllib.request

from PyQt6.QtCore import QObject, pyqtSignal


class Esp32Client(QObject):
    status = pyqtSignal(str)

    def __init__(self, config):
        super().__init__()
        self.config = config

    def ping(self):
        self._request("/ping")

    def send(self, colors):
        c = self.config
        self._request(
            "/set",
            dict(
                b=c["bright"] * 255 // 100,
                m=c["mode"],
                s=c["speed"],
                p=c["power"],
                c="".join("%02x%02x%02x" % rgb for rgb in colors),
            ),
        )

    def _request(self, path, data=None):
        url = f"http://{self.config['ip']}{path}"
        body = urllib.parse.urlencode(data).encode() if data else None
        threading.Thread(target=self._work, args=(url, body), daemon=True).start()

    def _work(self, url, body):
        try:
            with urllib.request.urlopen(url, body, timeout=4) as r:
                self.status.emit("ESP32: " + r.read().decode()[:80])
        except OSError as e:
            self.status.emit(f"Sem resposta do ESP32. Confira o IP e o Wi-Fi ({e})")
