"""Map geography fields to RGB pixels."""

from enum import Enum

import numpy as np
from numpy.typing import NDArray

from aether.environment.terrain import Terrain


class ViewMode(Enum):
    TERRAIN = "Terrain"
    ELEVATION = "Elevation"
    SLOPE = "Slope"
    WATER = "Water"


def _ramp(values: NDArray, stops: tuple[float, ...], colors: tuple[tuple[int, ...], ...]) -> NDArray:
    return np.stack(
        [np.interp(values, stops, channel) for channel in zip(*colors)], axis=-1
    )


def map_pixels(terrain: Terrain, sea_level: float, mode: ViewMode) -> NDArray[np.uint8]:
    elevation = terrain.elevation
    if mode is ViewMode.TERRAIN:
        above_sea = (elevation - sea_level) / max(1 - sea_level, np.finfo(float).eps)
        depth = (sea_level - elevation) / max(sea_level, np.finfo(float).eps)
        land = _ramp(
            above_sea,
            (0.0, 0.045, 0.14, 0.39, 0.66, 0.84, 1.0),
            ((188, 167, 112), (152, 149, 91), (75, 116, 72), (46, 84, 62),
             (119, 111, 86), (166, 155, 140), (240, 237, 221)),
        )
        water = _ramp(depth, (0.0, 0.24, 0.66, 1.0),
                      ((76, 143, 132), (43, 108, 121), (24, 64, 93), (14, 39, 67)))
        dy, dx = np.gradient(elevation)
        light = 1 + 0.20 * np.tanh(34 * (dx + dy))
        pixels = np.where(terrain.land[:, :, None], land * light[:, :, None], water)
    elif mode is ViewMode.ELEVATION:
        pixels = _ramp(elevation, (0.0, 0.35, 0.68, 1.0),
                       ((20, 27, 49), (41, 101, 124), (156, 178, 127), (252, 235, 189)))
    elif mode is ViewMode.SLOPE:
        peak = terrain.slope.max()
        scaled = terrain.slope / peak if peak > 0 else terrain.slope
        pixels = _ramp(scaled, (0.0, 0.28, 0.62, 1.0),
                       ((24, 30, 46), (90, 66, 103), (201, 109, 87), (255, 229, 161)))
    else:
        pixels = np.where(terrain.water[:, :, None], (53, 139, 169), (166, 153, 112))

    return np.rint(np.clip(pixels, 0, 255)).astype(np.uint8)
