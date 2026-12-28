"""Fixed-clock weather approximations, evaluated from static climate normals."""

from dataclasses import dataclass
from math import cos, pi, sin

import numpy as np
from numpy.typing import NDArray

from .climate import Climate, potential_evaporation
from .settings import ClimateConfig, ClockConfig


@dataclass(frozen=True, slots=True)
class Weather:
    temperature: NDArray
    sunlight: NDArray
    rainfall: NDArray
    evaporation: NDArray
    humidity: NDArray


@dataclass(frozen=True, slots=True)
class WeatherDrivers:
    temperature: NDArray
    daily_temperature: NDArray
    annual_temperature: NDArray
    sunlight: NDArray
    annual_sunlight: NDArray
    rainfall: NDArray
    annual_rainfall: NDArray
    maritime_humidity: NDArray

    @classmethod
    def from_climate(cls, climate: Climate, clock: ClockConfig, dtype=np.float32) -> "WeatherDrivers":
        return cls(*(array.astype(dtype, copy=False) for array in (
            climate.temperature,
            clock.daily_temperature * (1 - 0.78 * climate.maritime),
            clock.seasonal_temperature * climate.latitude * (1 - 0.65 * climate.maritime),
            climate.sunlight,
            climate.sunlight * climate.latitude * clock.seasonal_sunlight,
            climate.rainfall,
            climate.rainfall * climate.latitude * clock.seasonal_rainfall,
            0.15 + 0.18 * climate.maritime,
        )))

    def at(self, climate_config: ClimateConfig, clock: ClockConfig, days: float) -> Weather:
        year_phase = 2 * pi * (days % clock.year_days) / clock.year_days
        day_phase = 2 * pi * (days % 1)
        season = sin(year_phase) if clock.seasons else 0.0
        day_sun = max(0.0, -cos(day_phase)) if clock.day_night else 1.0
        daily = -cos(day_phase - pi / 6) if clock.day_night else 0.0
        temperature = self.temperature + season * self.annual_temperature + daily * self.daily_temperature
        if day_sun == 0:
            sunlight = np.zeros_like(self.sunlight)
        else:
            sunlight = np.clip((self.sunlight + season * self.annual_sunlight) * day_sun, 0, 1)
        rainfall = self.rainfall + season * self.annual_rainfall
        evaporation = potential_evaporation(temperature, sunlight, climate_config.evaporation_rate)
        humidity = np.clip(self.maritime_humidity + 0.70 * rainfall / (rainfall + evaporation + 0.7), 0, 1)
        return Weather(temperature, sunlight, rainfall, evaporation, humidity)


def weather_at(climate: Climate, climate_config: ClimateConfig, clock: ClockConfig, days: float) -> Weather:
    return WeatherDrivers.from_climate(climate, clock, np.float64).at(climate_config, clock, days)
