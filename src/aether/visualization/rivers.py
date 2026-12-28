"""Rasterize connected channel segments over the geography map."""

from math import log2

import numpy as np
import pygame

from aether.environment.hydrology import Hydrology

def draw_rivers(surface: pygame.Surface, water: Hydrology, threshold: float,
                detail: int, river_color: tuple[int, int, int]) -> None:
    """Draw bank and water strokes between D8 cell centers at texture resolution."""
    width = water.river.shape[1]
    runoff = water.accumulation.ravel()
    channel = water.river.ravel()
    lake = water.lake_id.ravel()
    downstream = water.downstream.ravel()
    segments = []
    lake_cells = np.flatnonzero((lake > 0) & (downstream >= 0))
    outlets = lake_cells[channel[downstream[lake_cells]]]
    for index in np.concatenate((np.flatnonzero(channel), outlets)).tolist():
        receiver = int(downstream[index])
        is_lake_outlet = lake[index] > 0
        flow = runoff[receiver] if is_lake_outlet else runoff[index]
        diameter = detail * min(4.1, 0.85 + 0.40 * log2(flow / threshold))
        y, x = divmod(index, width)
        start = (x * detail + detail // 2, y * detail + detail // 2)
        end = start
        if receiver >= 0:
            y, x = divmod(receiver, width)
            end = (x * detail + detail // 2, y * detail + detail // 2)
        segments.append((diameter, start, end))

    for color, padding in (((33, 84, 78), detail * 0.6), (river_color, 0)):
        for diameter, start, end in segments:
            stroke = max(1, round(diameter + padding))
            pygame.draw.line(surface, color, start, end, stroke)
            if stroke >= 3:
                pygame.draw.circle(surface, color, start, (stroke + 1) // 2)
                pygame.draw.circle(surface, color, end, (stroke + 1) // 2)
