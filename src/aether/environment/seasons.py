"""Fixed-clock weather approximations, evaluated from static climate normals."""

from dataclasses import dataclass
from math import cos, pi, sin

import numpy as np
from numpy.typing import NDArray

from .climate import Climate, potential_evaporation
from .settings import ClimateConfig, ClockConfig


@dataclass(frozen=True, slots=True)
class Weather:
    temperature: NDArray[np.float64]
    sunlight: NDArray[np.float64]
    rainfall: NDArray[np.float64]
    evaporation: NDArray[np.float64]
    humidity: NDArray[np.float64]


def weather_at(climate: Climate, climate_config: ClimateConfig, clock: ClockConfig, days: float) -> Weather:
    year_phase = 2 * pi * (days % clock.year_days) / clock.year_days
    day_phase = 2 * pi * (days % 1)
    tilt = sin(year_phase) * climate.latitude if clock.seasons else 0.0
    day_sun = max(0.0, -cos(day_phase)) if clock.day_night else 1.0
    daily = -cos(day_phase - pi / 6) if clock.day_night else 0.0
    temperature = climate.temperature + clock.seasonal_temperature * tilt * (1 - 0.65 * climate.maritime)
    temperature += clock.daily_temperature * daily * (1 - 0.78 * climate.maritime)
    sunlight = np.clip(climate.sunlight * (1 + clock.seasonal_sunlight * tilt) * day_sun, 0, 1)
    rainfall = climate.rainfall * (1 + clock.seasonal_rainfall * tilt)
    # Potential evaporation includes a residual nighttime term in the common formula.
    evaporation = potential_evaporation(temperature, sunlight, climate_config.evaporation_rate)
    humidity = np.clip(0.15 + 0.70 * rainfall / (rainfall + evaporation + 0.7) + 0.18 * climate.maritime, 0, 1)
    return Weather(temperature, sunlight, rainfall, evaporation, humidity)
