from dataclasses import replace

import numpy as np
import pytest

from aether.environment.config import WorldConfig
from aether.environment.seasons import weather_at
from aether.environment.settings import ClockConfig
from aether.environment.simulation import Environment
from aether.environment.world import generate_world


def test_seasons_reverse_between_hemispheres_and_change_rain_and_light():
    config = WorldConfig(width=95, height=71)
    c = generate_world(config).climate
    north_summer = weather_at(c, config.climate, config.clock, config.clock.year_days / 4 + 0.5)
    north_winter = weather_at(c, config.climate, config.clock, config.clock.year_days * 3 / 4 + 0.5)
    for name in ("temperature", "sunlight", "rainfall"):
        summer, winter = getattr(north_summer, name), getattr(north_winter, name)
        assert summer[7, 40] > winter[7, 40]
        assert summer[-8, 40] < winter[-8, 40]
    calm_clock = replace(config.clock, seasons=False, day_night=False)
    steady = weather_at(c, config.climate, calm_clock, 0)
    np.testing.assert_array_equal(steady.temperature, c.temperature)
    np.testing.assert_array_equal(steady.rainfall, c.rainfall)


def test_clock_pause_resume_single_step_and_tick_size_are_deterministic():
    config = WorldConfig(width=82, height=64, clock=ClockConfig(tick_hours=2, day_hours=20, initial_hour=0))
    world = generate_world(config)
    sim = Environment(world, config)
    assert sim.paused
    assert sim.advance(1) == 0 and sim.tick == 0
    assert not sim.weather.sunlight.any()
    sim.step()
    assert sim.tick == 1 and sim.hour == pytest.approx(2)
    sim.paused = False
    sim.speed = 2
    assert sim.advance(0.5) == 2
    assert sim.tick == 3 and sim.hour == pytest.approx(6)
    replay = Environment(world, config)
    for _ in range(3):
        replay.step()
    np.testing.assert_array_equal(sim.resources.nutrients, replay.resources.nutrients)
    np.testing.assert_array_equal(sim.weather.temperature, replay.weather.temperature)


def test_night_and_day_update_rate_and_snapshots_without_world_generation():
    config = WorldConfig(width=81, height=65, clock=ClockConfig(initial_hour=0, tick_hours=4, seasons=False))
    world = generate_world(config)
    sim = Environment(world, config)
    night_stock = sim.resources.nutrients.copy()
    sim.step()  # 04:00 is still dark.
    assert not sim.weather.sunlight.any()
    np.testing.assert_allclose(night_stock.sum(), sim.resources.nutrients.sum())
    for _ in range(2):
        sim.step()
    assert sim.hour == pytest.approx(12)
    assert sim.weather.sunlight.max() > 0.4
    assert sim.resources.nutrients.sum() > night_stock.sum()
    assert sim.world is world
