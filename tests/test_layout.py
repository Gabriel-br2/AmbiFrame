import pytest

from src.ambiframe.layout import LedLayout


@pytest.fixture
def config():
    return {
        "top": 4,
        "right": 3,
        "bottom": 4,
        "left": 3,
        "offset": 0,
        "reverse": False,
    }


def test_layout_count_and_positions(config):
    layout = LedLayout(config)

    positions = list(layout.positions())

    assert layout.count() == 14
    assert len(positions) == 14
    assert positions[0] == ("top", pytest.approx(0.125), 0)
    assert positions[-1] == ("left", 0, pytest.approx(1 / 6))


def test_physical_and_logical_mapping_preserve_colors(config):
    layout = LedLayout(config)
    colors = list(range(14))

    physical = layout.to_physical(colors)
    logical = layout.to_logical(physical)

    assert logical == colors


def test_reverse_changes_physical_mapping(config):
    config["reverse"] = True
    layout = LedLayout(config)

    physical = layout.to_physical(["a", "b", "c"])

    assert physical == ["a", "c", "b"]
