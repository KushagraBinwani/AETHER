from dataclasses import replace
from pathlib import Path

import numpy as np
import pytest

from aether.environment.config import WorldConfig
from aether.environment.terrain import generate_terrain


def test_default_configuration_file_matches_code_defaults():
    config_path = Path(__file__).resolve().parents[1] / "configs" / "default.toml"
    assert WorldConfig.from_toml(config_path) == WorldConfig()


def test_seed_determines_all_fields():
    config = WorldConfig(width=84, height=52)
    first = generate_terrain(config)
    repeated = generate_terrain(config)
    different = generate_terrain(replace(config, seed=config.seed + 1))

    for field in ("elevation", "slope", "land", "water"):
        np.testing.assert_array_equal(getattr(first, field), getattr(repeated, field))
    assert not np.array_equal(first.elevation, different.elevation)


@pytest.mark.parametrize("width,height", [(512, 512), (91, 33), (2, 2)])
def test_field_dimensions_and_ranges(width, height):
    terrain = generate_terrain(WorldConfig(width=width, height=height))

    for field in (terrain.elevation, terrain.slope, terrain.land, terrain.water):
        assert field.shape == (height, width)
        assert np.isfinite(field).all()

    assert terrain.elevation.min() == 0
    assert terrain.elevation.max() == 1
    assert (terrain.slope >= 0).all()
    assert terrain.slope.max() > 0
    assert terrain.land.dtype == terrain.water.dtype == np.bool_


@pytest.mark.parametrize("sea_level", [0, 0.4, 1])
def test_land_and_water_follow_sea_level_without_changing_elevation(sea_level):
    config = WorldConfig(width=71, height=48)
    terrain = generate_terrain(replace(config, sea_level=sea_level))

    np.testing.assert_array_equal(terrain.water, terrain.elevation <= sea_level)
    np.testing.assert_array_equal(terrain.land, terrain.elevation > sea_level)
    np.testing.assert_array_equal(terrain.elevation, generate_terrain(config).elevation)


@pytest.mark.parametrize("overrides", [
    {"octaves": 1}, {"persistence": 0.75}, {"lacunarity": 1.6}, {"island": False},
])
def test_noise_and_island_settings_change_elevation(overrides):
    config = WorldConfig(width=71, height=48)
    default = generate_terrain(config)
    changed = generate_terrain(replace(config, **overrides))

    assert not np.allclose(default.elevation, changed.elevation)


def test_zero_persistence_matches_one_octave():
    config = WorldConfig(width=71, height=48)
    one_octave = generate_terrain(replace(config, octaves=1))
    zero_persistence = generate_terrain(replace(config, persistence=0))

    np.testing.assert_array_equal(one_octave.elevation, zero_persistence.elevation)


@pytest.mark.parametrize("overrides", [
    {"width": 1}, {"height": 0}, {"seed": -1}, {"sea_level": 1.1},
    {"sea_level": float("nan")}, {"octaves": 0}, {"persistence": -0.1},
    {"lacunarity": 1.0}, {"island": "false"},
])
def test_invalid_configuration_is_rejected(overrides):
    with pytest.raises(ValueError, match=next(iter(overrides))):
        WorldConfig(**overrides)
