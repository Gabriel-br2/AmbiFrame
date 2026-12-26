from src.ambiframe.device import Esp32Client


class ConfigStub:
    ip = "192.168.1.25"
    bright = 50
    mode = 2
    speed = 10
    power = 50

    def __getitem__(self, key):
        return getattr(self, key)


def test_ping_requests_ping_endpoint(monkeypatch):
    client = Esp32Client(ConfigStub())
    calls = []
    monkeypatch.setattr(client, "_request", lambda path, data=None: calls.append((path, data)))

    client.ping()

    assert calls == [("/ping", None)]


def test_send_encodes_brightness_mode_and_rgb(monkeypatch):
    client = Esp32Client(ConfigStub())
    calls = []
    monkeypatch.setattr(client, "_request", lambda path, data=None: calls.append((path, data)))

    client.send([(255, 0, 16), (0, 128, 255)])

    assert calls == [
        (
            "/set",
            {
                "b": 127,
                "m": 2,
                "s": 10,
                "p": 50,
                "c": "ff00100080ff",
            },
        )
    ]
