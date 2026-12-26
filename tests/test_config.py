from pathlib import Path

from src.ambiframe.config import Config


def test_config_loads_defaults(monkeypatch, tmp_path):
    monkeypatch.setattr(Config, "PATH", tmp_path / "missing.json")

    config = Config()

    assert config["ip"] == "ambilight.local"
    assert config["history"] == []


def test_history_is_copied_and_bounded(monkeypatch, tmp_path):
    monkeypatch.setattr(Config, "PATH", tmp_path / "missing.json")
    config = Config()

    for i in range(25):
        config.remember(f"/image/{i}.jpg")

    assert len(config["history"]) == 20
    assert config["history"][0] == "/image/24.jpg"
    assert config["history"][-1] == "/image/5.jpg"


def test_save_and_load(monkeypatch, tmp_path):
    path = tmp_path / "ambiframe.json"
    monkeypatch.setattr(Config, "PATH", path)
    config = Config()
    config["ip"] = "192.168.1.50"

    config.save()
    loaded = Config()

    assert loaded["ip"] == "192.168.1.50"
    assert Path(path).is_file()
