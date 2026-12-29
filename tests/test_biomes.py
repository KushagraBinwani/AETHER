from dataclasses import replace

import numpy as np

from aether.environment.biomes import Biome, classify_biomes
from aether.environment.config import WorldConfig
from aether.environment.settings import BiomeConfig, ClimateConfig
from aether.environment.world import generate_world


def test_water_habitats_follow_hydrology_and_are_seeded():
    cfg = WorldConfig(width=151, height=92, seed=7)
    world = generate_world(cfg)
    water = world.hydrology
    np.testing.assert_array_equal(world.biomes == Biome.OCEAN, water.ocean)
    np.testing.assert_array_equal(world.biomes == Biome.FRESHWATER, (water.lake_id > 0) | water.river)
    np.testing.assert_array_equal(world.biomes, generate_world(cfg).biomes)


def test_climate_extremes_change_ground_habitats():
    cfg = WorldConfig(width=136, height=109, sea_level=0.24)
    desert = generate_world(replace(cfg, climate=ClimateConfig(equatorial_temperature=37, polar_temperature=24,
                                                              baseline_precipitation=0)))
    ice = generate_world(replace(cfg, climate=ClimateConfig(equatorial_temperature=-18, polar_temperature=-50)))
    assert np.all(desert.biomes[desert.soil.ground] == Biome.DESERT)
    assert np.all(ice.biomes[ice.soil.ground] == Biome.ICE)


def test_habitat_thresholds_and_precedence_are_configurable():
    cfg = WorldConfig(width=95, height=81)
    world = generate_world(cfg)
    shape = world.terrain.elevation.shape
    temp = np.full(shape, 18.0)
    climate = replace(world.climate, temperature=temp, rainfall=np.full(shape, 4.0),
                      evaporation=np.full(shape, 1.0), moisture=np.full(shape, 0.8))
    extras = dict(wetland_moisture=1, alpine_height=1)

    def classify(settings):
        return classify_biomes(world.terrain, world.hydrology, climate, world.soil, cfg.sea_level, settings)

    assert np.all(classify(BiomeConfig(**extras))[world.soil.ground] == Biome.TEMPERATE)
    assert np.all(classify(BiomeConfig(boreal_temperature=19, **extras))[world.soil.ground] == Biome.BOREAL)
    assert np.all(classify(BiomeConfig(tropical_temperature=16, **extras))[world.soil.ground] == Biome.TROPICAL)
    wet = classify(BiomeConfig(wetland_moisture=0, wetland_slope=1, alpine_height=1))
    assert np.all(wet[world.soil.ground] == Biome.WETLAND)
