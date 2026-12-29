from dataclasses import replace

import numpy as np
import pytest

from aether.environment.config import WorldConfig
from aether.environment.resources import Soil, _diffuse, productivity
from aether.environment.settings import ResourceConfig
from aether.environment.simulation import Environment
from aether.environment.world import generate_world


def test_diffusion_conserves_totals_respects_capacity_and_does_not_cross_water():
    capacity = np.array([[2, 1, 0, 1], [1, 2, 0, 1]], dtype=float)
    stock = np.array([[2, 0, 0, 0], [1, 0, 0, 0]], dtype=float)
    for _ in range(30):
        _diffuse(stock, capacity, 20, 1)
        assert np.all(stock >= 0) and np.all(stock <= capacity)
    assert stock.sum() == pytest.approx(3)
    assert not stock[:, 2:].any()
    assert stock[1, 1] > 0


def test_productivity_responds_to_sun_moisture_temperature_and_fertility():
    soil = Soil(np.array([[1, 1, 1, 1, 0.4]]), np.ones((1, 5)), np.ones((1, 5)), np.ones((1, 5), bool))
    result = productivity(soil, np.array([[0.5, 0.5, 0.04, 0.5, 0.5]]),
                          np.array([[22, 22, 22, -20, 22]]), np.array([[1, 0, 1, 1, 1]]))[0]
    assert result[0] == pytest.approx(1)
    assert result[1] == result[3] == 0
    assert 0 < result[2] < result[4] < result[0]


def test_environment_updates_resources_without_rebuilding_static_fields():
    cfg = WorldConfig(width=123, height=86, seed=121, resources=ResourceConfig(initial_stock=0.1))
    world = generate_world(cfg)
    sim = Environment(world, cfg)
    other = Environment(world, cfg)
    total = sim.resources.nutrients.sum()
    for _ in range(30):
        sim.step()
        other.step()
    assert sim.tick == 30 and sim.world is world
    assert sim.resources.nutrients.sum() > total
    np.testing.assert_array_equal(sim.resources.nutrients, other.resources.nutrients)
    np.testing.assert_array_equal(sim.resources.moisture, other.resources.moisture)
    for array in (world.soil.fertility, world.soil.retention, sim.resources.moisture, sim.resources.productivity):
        assert np.isfinite(array).all() and ((array >= 0) & (array <= 1)).all()
    assert ((sim.resources.nutrients >= 0) & (sim.resources.nutrients <= world.soil.capacity)).all()
    assert not sim.resources.nutrients[~world.soil.ground].any()
    flooded = generate_world(replace(cfg, sea_level=1))
    ocean = Environment(flooded, cfg)
    ocean.step()
    assert not ocean.resources.nutrients.any()


def test_resource_settings_allow_disabling_regrowth_and_diffusion():
    cfg = WorldConfig(width=81, height=66, resources=ResourceConfig(regeneration_rate=0, diffusion_rate=0))
    world = generate_world(cfg)
    sim = Environment(world, cfg)
    stock = sim.resources.nutrients.copy()
    sim.step()
    np.testing.assert_array_equal(sim.resources.nutrients, stock)
