"""Genetically coloured cellular rendering for AETHER."""

import colorsys
import math

import pygame

from aether.organisms.cell import ProtoCell
from .theme import TEXT


def cell_colour(cell: ProtoCell) -> tuple[int, int, int]:
    """Convert inherited pigmentation into an RGB colour."""

    genome = cell.genome

    vitality = max(0.0, min(1.0, cell.health / 100.0))

    brightness = genome.pigment_brightness * (
        0.55 + 0.45 * vitality
    )

    red, green, blue = colorsys.hsv_to_rgb(
        genome.pigment_hue,
        genome.pigment_saturation,
        brightness
    )

    return (
        round(red * 255),
        round(green * 255),
        round(blue * 255)
    )


def draw_organism(
    screen: pygame.Surface,
    cell: ProtoCell,
    position: tuple[int, int],
    radius: int,
    selected: bool = False,
) -> None:
    """Render an individual organism at the appropriate detail level."""

    colour = cell_colour(cell)

    x, y = position

    # Small organisms use a lightweight rendering path.
    if radius < 5:

        pygame.draw.circle(
            screen,
            (12, 24, 29),
            position,
            radius + 1
        )

        pygame.draw.circle(
            screen,
            colour,
            position,
            radius
        )

        pygame.draw.circle(
            screen,
            (225, 245, 240),
            (x - 1, y - 1),
            1
        )

    else:

        padding = max(3, round(radius * 0.45))
        diameter = (radius + padding) * 2 + 1

        surface = pygame.Surface(
            (diameter, diameter),
            pygame.SRCALPHA
        )

        center = radius + padding
        origin = (center, center)

        # Outer bioluminescent halo.
        pygame.draw.circle(
            surface,
            (*colour, 35),
            origin,
            radius + padding
        )

        pygame.draw.circle(
            surface,
            (*colour, 65),
            origin,
            radius + max(1, padding // 2)
        )

        # Cytoplasm.
        pygame.draw.circle(
            surface,
            (*colour, 190),
            origin,
            radius
        )

        # Membrane.
        membrane = tuple(
            min(255, channel + 65)
            for channel in colour
        )

        pygame.draw.circle(
            surface,
            (*membrane, 240),
            origin,
            radius,
            max(1, round(radius * 0.12))
        )

        # Internal core.
        core_radius = max(2, round(radius * 0.35))

        core_position = (
            center - round(radius * 0.15),
            center + round(radius * 0.10)
        )

        core_colour = tuple(
            round(channel * 0.45)
            for channel in colour
        )

        pygame.draw.circle(
            surface,
            (*core_colour, 235),
            core_position,
            core_radius
        )

        # Internal granules at higher magnification.
        if radius >= 9:

            granules = max(
                0,
                min(8, round(cell.nutrients / 3))
            )

            for index in range(granules):

                angle = cell.orientation + index * 2.39996

                distance = radius * (
                    0.52 + 0.08 * (index % 3)
                )

                gx = center + round(
                    math.cos(angle) * distance
                )

                gy = center + round(
                    math.sin(angle) * distance
                )

                pygame.draw.circle(
                    surface,
                    (*membrane, 190),
                    (gx, gy),
                    max(1, round(radius * 0.08))
                )

        # Surface highlight.
        pygame.draw.circle(
            surface,
            (255, 255, 255, 155),
            (
                center - round(radius * 0.35),
                center - round(radius * 0.40)
            ),
            max(1, round(radius * 0.16))
        )

        screen.blit(
            surface,
            (x - center, y - center)
        )

    # Selection indicator.
    if selected:
        pygame.draw.circle(
            screen,
            TEXT,
            position,
            radius + 4,
            1
        )