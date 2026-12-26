from src.ambiframe.animations import ANIMATIONS, Animation


def test_animation_registry_is_indexed_by_protocol_mode():
    assert ANIMATIONS[0].name == "Estático"
    assert len(ANIMATIONS) == 15
    assert all(isinstance(animation, Animation) for animation in ANIMATIONS)


def test_static_animation_preserves_rgb_colors():
    colors = [(12, 34, 56), (78, 90, 123)]

    result = ANIMATIONS[0].apply(colors, t=10, k=0.5)

    assert result == colors
