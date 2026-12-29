import pytest

from aether.environment.space import Space


def test_default_dimensions():
    space = Space()

    assert space.width == 512.0
    assert space.height == 512.0


def test_coordinate_conversion():
    space = Space()

    assert space.grid_index(
        128.5, 256.25, (512, 512)
    ) == (256, 128)


def test_resolution_independence():
    space = Space()

    assert space.grid_index(
        128.5, 256.25, (1024, 1024)
    ) == (512, 257)


def test_invalid_dimensions():
    with pytest.raises(ValueError):
        Space(width=-100)


def test_outside_world():
    space = Space()

    with pytest.raises(ValueError):
        space.grid_index(600, 100, (512, 512))