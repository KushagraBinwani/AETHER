"""Fixed-step environmental updates over precomputed world fields."""

from .config import WorldConfig
from .resources import initialize_resources, update_resources
from .world import World


class Environment:
    step_days = 1 / 24

    def __init__(self, world: World, config: WorldConfig) -> None:
        self.world = world
        self.config = config
        self.tick = 0
        self.resources = initialize_resources(world.soil, world.hydrology, world.climate, config.resources)

    def step(self) -> None:
        climate = self.world.climate
        update_resources(self.resources, self.world.soil, self.world.hydrology.soil_moisture,
                         self.config.resources, climate.temperature, climate.sunlight,
                         climate.rainfall, climate.evaporation, self.step_days)
        self.tick += 1
