"""Deterministic climate normals over an already generated terrain."""

from dataclasses import dataclass
from math import cos, radians, sin

import numpy as np
from numpy.typing import NDArray
from scipy import ndimage

from .settings import ClimateConfig
from .terrain import Terrain


@dataclass(frozen=True, slots=True)
class Climate:
    temperature: NDArray[np.float64]
    sunlight: NDArray[np.float64]
    rainfall: NDArray[np.float64]
    evaporation: NDArray[np.float64]
    humidity: NDArray[np.float64]
    moisture: NDArray[np.float64]
    wind_east: NDArray[np.float64]
    wind_south: NDArray[np.float64]
    latitude: NDArray[np.float64]
    maritime: NDArray[np.float64]


def potential_evaporation(temperature: NDArray, sunlight: NDArray, rate: float) -> NDArray:
    return rate * np.clip((temperature + 5) / 34, 0, 2) * (0.25 + 0.75 * sunlight)


def estimate_climate(terrain: Terrain, ocean: NDArray, sea_level: float, config: ClimateConfig) -> Climate:
    height, width = terrain.elevation.shape
    shape = height, width
    latitude = np.broadcast_to(np.linspace(1, -1, height)[:, None], shape)
    latitude_heat = np.cos(latitude * np.pi / 2) ** 1.25
    maritime = np.zeros(shape)
    if ocean.any():
        coast_distance = ndimage.distance_transform_edt(~ocean, sampling=(1 / height, 1 / width))
        maritime = np.exp(-coast_distance / config.maritime_distance)

    continental = config.polar_temperature + (config.equatorial_temperature - config.polar_temperature) * latitude_heat
    marine = config.polar_temperature + (config.equatorial_temperature - config.polar_temperature) * (0.23 + 0.68 * latitude_heat)
    temperature = continental + config.maritime_strength * maritime * (marine - continental)
    relief = np.where(ocean, 0, np.maximum(terrain.elevation - sea_level, 0))
    temperature -= config.lapse_rate * relief

    bearing = radians(config.wind_direction)
    east, south = sin(bearing), -cos(bearing)
    smoothed = ndimage.gaussian_filter(relief, (height * 0.012, width * 0.012))
    dy, dx = np.gradient(smoothed, 1 / height, 1 / width)
    ascent = east * dx + south * dy
    uplift = np.tanh(np.maximum(ascent, 0) * 0.45)
    descent = np.tanh(np.maximum(-ascent, 0) * 0.45)
    # Advect an upslope rain-out signal downwind without wrapping the map.
    shadow = np.zeros(shape)
    for distance, weight in ((0.025, 0.45), (0.06, 0.35), (0.12, 0.20)):
        shift = south * distance * height, east * distance * width
        shadow += weight * ndimage.shift(uplift, shift, order=1, mode="constant", cval=0, prefilter=False)

    wind_effect = np.tanh(config.wind_strength / 7) * config.orographic_strength
    background = (0.32 + 0.56 * latitude_heat + 0.45 * maritime)
    rainfall = config.baseline_precipitation * background * (1 + wind_effect * uplift)
    rainfall *= np.exp(-wind_effect * (0.75 * descent + shadow * (1 - uplift)))
    sunlight = np.clip((0.24 + 0.76 * latitude_heat) * (1 - 0.22 * rainfall / (rainfall + 3)), 0, 1)
    evaporation = potential_evaporation(temperature, sunlight, config.evaporation_rate)
    moisture = rainfall / (rainfall + evaporation + 0.7)
    humidity = np.clip(0.15 + 0.70 * moisture + 0.18 * maritime, 0, 1)
    exposure = config.wind_strength * (0.68 + 0.20 * maritime + 0.25 * relief)
    return Climate(temperature, sunlight, rainfall, evaporation, humidity, moisture,
                   east * exposure, south * exposure, latitude, maritime)


def climate_runoff(climate: Climate) -> NDArray:
    """Runoff equivalents per cell, relative to 2 mm/day of effective rain."""
    return np.maximum(climate.rainfall - 0.55 * climate.evaporation, 0) / 2.0
