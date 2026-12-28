"""Build the terrain and its derived hydrology as a single world."""

from dataclasses import dataclass

from .config import WorldConfig
from .hydrology import Hydrology, calculate_hydrology
from .terrain import Terrain, generate_terrain


@dataclass(frozen=True, slots=True)
class World:
    terrain: Terrain
    hydrology: Hydrology


def generate_world(config: WorldConfig) -> World:
    terrain = generate_terrain(config)
    hydrology = calculate_hydrology(terrain, config.sea_level, config.hydrology)
    return World(terrain, hydrology)
