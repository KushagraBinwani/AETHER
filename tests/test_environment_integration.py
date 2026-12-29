from dataclasses import replace

import numpy as np
import pytest

from aether.environment.presets import load_preset
from aether.environment.simulation import Environment
from aether.environment.world import generate_world


@pytest.mark.parametrize("preset,seed,width,height", [("arid", 321, 57, 43), ("tropical", 222, 108, 62),
                                                     ("frozen", 73, 2, 3), ("water", 8, 59, 91)])
def test_year_scale_updates_are_finite_bounded_and_reuse_world(preset, seed, width, height):
    cfg = replace(load_preset(preset), seed=seed, width=width, height=height)
    cfg = replace(cfg, clock=replace(cfg.clock, tick_hours=12, year_days=48))
    world = generate_world(cfg)
    simulation = Environment(world, cfg)
    runoff = world.hydrology.accumulation.copy()
    habitat = world.biomes.copy()
    seasons = set()
    for _ in range(104):
        simulation.step()
        seasons.add(simulation.season)
        weather = simulation.weather
        resources = simulation.resources
        assert np.isfinite(weather.temperature).all()
        assert (weather.rainfall >= 0).all() and (weather.evaporation >= 0).all()
        for field in (weather.sunlight, weather.humidity, resources.moisture, resources.productivity):
            assert ((field >= 0) & (field <= 1)).all()
        assert ((resources.nutrients >= 0) & (resources.nutrients <= world.soil.capacity)).all()
    assert len(seasons) == 4 and simulation.world is world
    np.testing.assert_array_equal(world.hydrology.accumulation, runoff)
    np.testing.assert_array_equal(world.biomes, habitat)
