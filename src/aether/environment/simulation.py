"""Fixed-step environmental updates over precomputed world fields."""

from .config import WorldConfig
from .resources import initialize_resources, update_resources
from .seasons import weather_at
from .world import World


class Environment:
    def __init__(self, world: World, config: WorldConfig) -> None:
        self.world = world
        self.config = config
        self.tick = 0
        self.paused = True
        self.speed = config.clock.initial_speed
        self._credit = 0.0
        self.step_days = config.clock.tick_hours / config.clock.day_hours
        self.start_days = config.clock.initial_day + config.clock.initial_hour / config.clock.day_hours
        self.weather = weather_at(world.climate, config.climate, config.clock, self.days)
        self.resources = initialize_resources(world.soil, world.hydrology, world.climate, config.resources)
        self._update_resources(0)

    @property
    def days(self) -> float:
        return self.start_days + self.tick * self.step_days

    @property
    def hour(self) -> float:
        return (self.days % 1) * self.config.clock.day_hours

    @property
    def season(self) -> str:
        if not self.config.clock.seasons:
            return "Fixed season"
        year = self.config.clock.year_days
        return ("N. spring", "N. summer", "N. autumn", "N. winter")[int((self.days % year) * 4 / year)]

    def step(self) -> None:
        self.tick += 1
        self.weather = weather_at(self.world.climate, self.config.climate, self.config.clock, self.days)
        self._update_resources(self.step_days)

    def _update_resources(self, duration: float) -> None:
        weather = self.weather
        update_resources(self.resources, self.world.soil, self.world.hydrology.soil_moisture,
                         self.config.resources, weather.temperature, weather.sunlight,
                         weather.rainfall, weather.evaporation, duration)

    def advance(self, real_seconds: float) -> int:
        if self.paused:
            return 0
        # Drop excess real-time backlog after a stall without changing simulation dt.
        self._credit = min(4.0, self._credit + max(0.0, real_seconds) * self.speed * 2)
        steps = int(self._credit)
        self._credit -= steps
        for _ in range(steps):
            self.step()
        return steps
