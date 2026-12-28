"""Build the terrain and its derived hydrology as a single world."""

from dataclasses import dataclass

from .climate import Climate, climate_runoff, estimate_climate
from .config import WorldConfig
from .hydrology import Hydrology, calculate_hydrology, classify_ocean
from .resources import Soil, derive_soil
from .terrain import Terrain, generate_terrain


@dataclass(frozen=True, slots=True)
class World:
    terrain: Terrain
    hydrology: Hydrology
    climate: Climate
    soil: Soil


def generate_world(config: WorldConfig) -> World:
    terrain = generate_terrain(config)
    ocean = classify_ocean(terrain)
    climate = estimate_climate(terrain, ocean, config.sea_level, config.climate)
    runoff = climate_runoff(climate) if config.climate.runoff_mode == "climate" else None
    cell_area = 512**2 / terrain.elevation.size
    hydrology = calculate_hydrology(terrain, config.sea_level, config.hydrology,
                                    cell_area=cell_area, ocean=ocean, runoff=runoff)
    soil = derive_soil(terrain, hydrology, climate, config.resources)
    return World(terrain, hydrology, climate, soil)
