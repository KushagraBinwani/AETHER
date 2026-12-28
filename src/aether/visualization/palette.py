"""Map geography fields to RGB pixels."""

from enum import Enum

import numpy as np
from numpy.typing import NDArray

from aether.environment.world import World


class ViewMode(Enum):
    TERRAIN = "Terrain"
    ELEVATION = "Elevation"
    SLOPE = "Slope"
    WATER = "Water"
    FLOW = "Flow"
    WATERSHED = "Watersheds"
    MOISTURE = "Soil moisture"
    LAKE_DEPTH = "Lake depth"


OCEAN_COLOR = (38, 86, 116)
LAKE_COLOR = (65, 152, 154)
RIVER_COLOR = (129, 211, 197)
TERRAIN_RIVER_COLOR = (100, 181, 174)
FLOW_COLORS = ((21, 31, 46), (44, 100, 117), (111, 190, 160), (255, 233, 168))
MOISTURE_COLORS = ((74, 47, 42), (161, 115, 76), (137, 169, 107), (57, 157, 145))
LAKE_COLORS = ((133, 206, 186), (65, 152, 154), (44, 99, 135), (30, 61, 105))
ELEVATION_COLORS = ((20, 27, 49), (41, 101, 124), (156, 178, 127), (252, 235, 189))
SLOPE_COLORS = ((24, 30, 46), (90, 66, 103), (201, 109, 87), (255, 229, 161))


def _scale(values: NDArray) -> NDArray:
    return values / max(values.max(), np.finfo(float).eps)


def _ramp(values: NDArray, stops: tuple[float, ...], colors: tuple[tuple[int, ...], ...]) -> NDArray:
    return np.stack(
        [np.interp(values, stops, channel) for channel in zip(*colors)], axis=-1
    )


def map_pixels(world: World, sea_level: float, mode: ViewMode) -> NDArray[np.uint8]:
    terrain, water = world.terrain, world.hydrology
    elevation = terrain.elevation
    ocean = water.ocean
    lake = water.lake_id > 0
    dy, dx = np.gradient(elevation)
    light = 1 + 0.20 * np.tanh(34 * (dx + dy))
    stops = (0.0, 0.32, 0.66, 1.0)
    if mode is ViewMode.TERRAIN:
        above_sea = (elevation - sea_level) / max(1 - sea_level, np.finfo(float).eps)
        depth = (sea_level - elevation) / max(sea_level, np.finfo(float).eps)
        land = _ramp(
            above_sea,
            (0.0, 0.045, 0.14, 0.39, 0.66, 0.84, 1.0),
            ((188, 167, 112), (152, 149, 91), (75, 116, 72), (46, 84, 62),
             (119, 111, 86), (166, 155, 140), (240, 237, 221)),
        )
        ocean_pixels = _ramp(depth, (0.0, 0.24, 0.66, 1.0),
                             ((76, 143, 132), (43, 108, 121), (24, 64, 93), (14, 39, 67)))
        lake_pixels = _ramp(water.lake_depth, (0.0, 0.012, 0.05, 0.16), LAKE_COLORS)
        pixels = np.where(ocean[:, :, None], ocean_pixels, land * light[:, :, None])
        pixels[lake] = lake_pixels[lake]
    elif mode is ViewMode.ELEVATION:
        pixels = _ramp(elevation, (0.0, 0.35, 0.68, 1.0), ELEVATION_COLORS)
    elif mode is ViewMode.SLOPE:
        pixels = _ramp(_scale(terrain.slope), (0.0, 0.28, 0.62, 1.0), SLOPE_COLORS)
    elif mode is ViewMode.WATER:
        pixels = np.where(ocean[:, :, None], OCEAN_COLOR, (151, 140, 105))
        pixels[lake] = LAKE_COLOR
    elif mode is ViewMode.FLOW:
        runoff = np.where(ocean, 0, water.accumulation)
        pixels = _ramp(_scale(np.log1p(runoff)), stops, FLOW_COLORS)
        pixels[ocean] = (16, 29, 42)
    elif mode is ViewMode.WATERSHED:
        # Stable outlet colors independent of basin size or traversal order.
        hashed = (water.watershed.astype(np.uint64) * 2654435761) % 2**32
        hue = hashed / 2**32
        pixels = _ramp(hue, (0, .16, .33, .50, .66, .83, 1),
                       ((188, 102, 96), (192, 151, 88), (124, 171, 108), (80, 155, 148),
                        (99, 132, 184), (157, 123, 177), (188, 102, 96)))
        pixels *= light[:, :, None]
        pixels[ocean] = (22, 46, 67)
    elif mode is ViewMode.MOISTURE:
        pixels = _ramp(water.soil_moisture, stops, MOISTURE_COLORS)
        pixels[ocean] = (19, 36, 54)
    else:
        pixels = _ramp(_scale(water.lake_depth), stops, LAKE_COLORS)
        pixels[~lake] = (38, 42, 43)
        pixels[ocean] = (19, 36, 54)

    return np.rint(np.clip(pixels, 0, 255)).astype(np.uint8)
