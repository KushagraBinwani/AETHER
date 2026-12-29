
"""Read-only population dashboard for the AETHER viewer."""

from statistics import fmean

import pygame

from .theme import ACCENT, BACKGROUND, BORDER, PANEL, SECONDARY, TEXT


def calculate_population_stats(cells: list) -> dict:
    """Calculate dashboard statistics from the actual population."""

    total = len(cells)
    living = [cell for cell in cells if cell.is_alive]

    stats = {
        "total": total,
        "living": len(living),
        "dead": total - len(living),
        "average_age": fmean(cell.age for cell in cells) if cells else None,
        "highest_generation": max(
            (cell.generation for cell in cells), default=None
        ),
        "average_generation": (
            fmean(cell.generation for cell in cells) if cells else None
        ),
    }

    # Physiology averages use living cells only.
    for field in ("energy", "hydration", "health", "nutrients", "biomass", "waste"):
        stats[field] = (
            fmean(getattr(cell, field) for cell in living)
            if living else None
        )

    return stats


def draw_population_dashboard(screen: pygame.Surface, cells: list, scale: float = 1.0) -> None:
    """Draw the dashboard using live population data."""

    stats = calculate_population_stats(cells)

    width = round(680 * scale)
    height = round(470 * scale)
    panel = pygame.Rect(0, 0, width, height)
    panel.center = screen.get_rect().center

    pygame.draw.rect(screen, BACKGROUND, panel, border_radius=12)
    pygame.draw.rect(screen, BORDER, panel, width=max(1, round(2 * scale)),
                     border_radius=12)

    title_font = pygame.font.SysFont("segoeui", round(27 * scale), bold=True)
    heading_font = pygame.font.SysFont("segoeui", round(17 * scale), bold=True)
    label_font = pygame.font.SysFont("segoeui", round(15 * scale))
    value_font = pygame.font.SysFont("segoeui", round(16 * scale), bold=True)

    def draw_text(font, value, position, color):
        image = font.render(str(value), True, color)
        screen.blit(image, position)

    left = panel.left + round(28 * scale)
    right = panel.left + round(355 * scale)
    top = panel.top + round(22 * scale)

    draw_text(title_font, "POPULATION DASHBOARD", (left, top), TEXT)
    draw_text(
        label_font,
        "Live values from the current population",
        (left, top + round(38 * scale)),
        SECONDARY,
    )

    section_y = top + round(82 * scale)
    draw_text(heading_font, "POPULATION", (left, section_y), ACCENT)
    draw_text(heading_font, "PHYSIOLOGY AVERAGES", (right, section_y), ACCENT)

    population_fields = [
        ("Total population", "total"),
        ("Living population", "living"),
        ("Retained dead", "dead"),
        ("Average age", "average_age"),
        ("Highest generation", "highest_generation"),
        ("Average generation", "average_generation"),
    ]

    physiology_fields = [
        ("Energy", "energy"),
        ("Hydration", "hydration"),
        ("Health", "health"),
        ("Nutrients", "nutrients"),
        ("Biomass", "biomass"),
        ("Waste", "waste"),
    ]

    row_gap = round(43 * scale)
    start_y = section_y + round(42 * scale)

    def display_value(value):
        if value is None:
            return "—"
        if isinstance(value, float):
            return f"{value:.2f}"
        return str(value)

    for index, (label, key) in enumerate(population_fields):
        y = start_y + index * row_gap
        draw_text(label_font, label, (left, y), SECONDARY)
        draw_text(value_font, display_value(stats[key]), (left + round(190 * scale), y), TEXT)

    for index, (label, key) in enumerate(physiology_fields):
        y = start_y + index * row_gap
        draw_text(label_font, label, (right, y), SECONDARY)
        draw_text(value_font, display_value(stats[key]), (right + round(190 * scale), y), TEXT)

    footer = "Physiology averages include living cells only."
    draw_text(
        label_font,
        footer,
        (left, panel.bottom - round(35 * scale)),
        SECONDARY,
    )
