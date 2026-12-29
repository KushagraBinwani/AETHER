from dataclasses import replace

import numpy as np
import pytest

from aether.environment.biomes import Biome
from aether.environment.presets import PRESETS, load_preset
from aether.environment.world import generate_world


@pytest.mark.parametrize("name", PRESETS)
def test_presets_generate_deterministically_using_shared_engine(name):
    cfg = replace(load_preset(name), width=131, height=89)
    first, second = generate_world(cfg), generate_world(cfg)
    np.testing.assert_array_equal(first.terrain.elevation, second.terrain.elevation)
    np.testing.assert_array_equal(first.biomes, second.biomes)
    np.testing.assert_array_equal(first.hydrology.accumulation, second.hydrology.accumulation)


def test_presets_make_distinct_environments():
    worlds = {name: generate_world(replace(load_preset(name), width=163, height=119)) for name in PRESETS}
    assert worlds["water"].hydrology.ocean.mean() > worlds["temperate"].hydrology.ocean.mean()
    assert worlds["tropical"].climate.temperature.mean() > worlds["temperate"].climate.temperature.mean()
    assert worlds["arid"].climate.rainfall.mean() < worlds["temperate"].climate.rainfall.mean()
    assert (worlds["frozen"].biomes == Biome.ICE).any()
    assert (worlds["mountainous"].biomes == Biome.ALPINE).any()


def test_unknown_preset_is_rejected():
    with pytest.raises(ValueError, match="Unknown world preset"):
        load_preset("missing")
