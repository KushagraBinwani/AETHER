"""Interactive Pygame geography viewer."""

from dataclasses import replace
from random import randrange

import numpy as np
import pygame

from aether.environment.config import WorldConfig
from aether.environment.world import generate_world

from .palette import (ELEVATION_COLORS, FLOW_COLORS, LAKE_COLOR, LAKE_COLORS, MOISTURE_COLORS,
                      OCEAN_COLOR, RIVER_COLOR, SLOPE_COLORS, TERRAIN_RIVER_COLOR, ViewMode, map_pixels)
from .rivers import draw_rivers


BACKGROUND = (15, 25, 31)
PANEL = (22, 35, 42)
BORDER = (53, 73, 78)
TEXT = (233, 234, 218)
SECONDARY = (161, 184, 184)
ACCENT = (181, 220, 163)

WINDOW_SIZE = (1080, 700)


class Viewer:
    def __init__(self, screen: pygame.Surface, config: WorldConfig) -> None:
        self.screen = screen
        self.config = config
        self.mode = ViewMode.TERRAIN
        self.fullscreen = False
        self.windowed_size = screen.get_size()
        self.layout_size = None
        self.font_sizes = None
        self.update_layout()
        self.drag_button = None
        self.reset_view()
        self.generate()

    def update_layout(self) -> None:
        width, height = self.screen.get_size()
        if self.layout_size == (width, height):
            return
        self.layout_size = width, height
        self.ui_scale = min(1.25, width / 760, height / 700)
        px = self.ui_px
        margin, top = px(20), px(72)
        panel_width = px(320)
        content_height = max(1, height - top - margin)
        self.panel_area = pygame.Rect(width - margin - panel_width, top, panel_width, content_height)
        self.map_area = pygame.Rect(margin, top, max(1, self.panel_area.left - 2 * margin), content_height)

        self.panel_x = self.panel_area.x + px(18)
        inner_width = panel_width - 2 * px(18)
        button_width = (inner_width - px(7)) // 2
        self.mode_buttons = {
            mode: pygame.Rect(self.panel_x + (index % 2) * (button_width + px(7)),
                              top + px(37 + (index // 2) * 28), button_width, px(24))
            for index, mode in enumerate(ViewMode)
        }
        self.regenerate_button = pygame.Rect(self.panel_x, self.panel_area.bottom - px(40),
                                             inner_width, px(28))
        font_sizes = tuple(max(1, px(size)) for size in (30, 15, 17))
        if font_sizes != self.font_sizes:
            self.title_font = pygame.font.SysFont("segoeui", font_sizes[0], bold=True)
            self.label_font = pygame.font.SysFont("segoeui", font_sizes[1], bold=True)
            self.body_font = pygame.font.SysFont("segoeui", font_sizes[2])
            self.font_sizes = font_sizes

    def ui_px(self, value: int) -> int:
        return round(value * self.ui_scale)

    def toggle_fullscreen(self) -> None:
        if self.fullscreen:
            self.screen = pygame.display.set_mode(self.windowed_size, pygame.RESIZABLE)
        else:
            self.windowed_size = self.screen.get_size()
            self.screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
        self.fullscreen = not self.fullscreen
        self.drag_button = None
        self.update_layout()

    def reset_view(self) -> None:
        self.zoom = 1.0
        self.pan = pygame.Vector2()

    def generate(self) -> None:
        self.world = generate_world(self.config)
        terrain, water = self.world.terrain, self.world.hydrology
        self.mean_elevation = terrain.elevation.mean()
        self.peak_slope = terrain.slope.max()
        self.ocean_share = water.ocean.mean()
        self.lake_share = (water.lake_id > 0).mean()
        self.lake_count = int(water.lake_id.max())
        self.river_count = np.count_nonzero(water.river)
        self.peak_flow = water.accumulation.max(where=~water.ocean, initial=0)
        self.flow_unit = "cells" if self.config.climate.runoff_mode == "uniform" else "equiv."
        self.peak_depth = water.lake_depth.max()
        self.selected = None
        self.set_mode(self.mode)

    def regenerate(self) -> None:
        seed = (self.config.seed + randrange(1, 2**32)) % 2**32
        self.config = replace(self.config, seed=seed)
        self.generate()

    def set_mode(self, mode: ViewMode) -> None:
        self.mode = mode
        pixels = map_pixels(self.world, self.config.sea_level, mode)
        # Pygame surfarrays are indexed [x, y, channel].
        self.map_image = pygame.surfarray.make_surface(pixels.swapaxes(0, 1)).convert()
        if mode in (ViewMode.TERRAIN, ViewMode.WATER):
            detail = 3
            size = self.config.width * detail, self.config.height * detail
            scaler = pygame.transform.smoothscale if mode is ViewMode.TERRAIN else pygame.transform.scale
            self.map_image = scaler(self.map_image, size)
            color = TERRAIN_RIVER_COLOR if mode is ViewMode.TERRAIN else RIVER_COLOR
            draw_rivers(self.map_image, self.world.hydrology, self.world.hydrology.channel_threshold, detail, color)
        self.scaled_map = self.map_image

    def map_scale(self) -> float:
        return self.zoom * min(self.map_area.width / self.config.width,
                               self.map_area.height / self.config.height)

    def map_rect(self) -> pygame.Rect:
        width, height = self.config.width, self.config.height
        scale = self.map_scale()
        rect = pygame.Rect(0, 0, max(1, round(width * scale)), max(1, round(height * scale)))
        # Store the camera offset in terrain cells so it survives viewport changes.
        center = pygame.Vector2(self.map_area.center) + self.pan * scale
        rect.center = (round(center.x), round(center.y))
        return rect

    def select(self, position: tuple[int, int]) -> None:
        rect = self.map_rect()
        self.selected = None
        if self.map_area.collidepoint(position) and rect.collidepoint(position):
            x = (position[0] - rect.left) * self.config.width // rect.width
            y = (position[1] - rect.top) * self.config.height // rect.height
            self.selected = x, y

    def zoom_at(self, position: tuple[int, int], steps: int) -> None:
        previous_scale = self.map_scale()
        self.zoom = max(1.0, min(5.0, self.zoom * 1.2**steps))
        cursor_offset = pygame.Vector2(position) - self.map_area.center
        self.pan += cursor_offset * (1 / self.map_scale() - 1 / previous_scale)

    def handle_event(self, event: pygame.event.Event) -> bool:
        if event.type == pygame.QUIT:
            return False
        if event.type in (pygame.WINDOWSIZECHANGED, pygame.WINDOWRESIZED, pygame.VIDEORESIZE):
            # Pygame 2 resizes the display surface automatically in windowed mode.
            self.update_layout()
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                return False
            if pygame.K_1 <= event.key <= pygame.K_8:
                self.set_mode(tuple(ViewMode)[event.key - pygame.K_1])
            elif event.key == pygame.K_r:
                self.regenerate()
            elif event.key == pygame.K_HOME:
                self.reset_view()
            elif event.key == pygame.K_F11:
                self.toggle_fullscreen()
        elif event.type == pygame.MOUSEWHEEL:
            position = pygame.mouse.get_pos()
            if self.map_area.collidepoint(position):
                self.zoom_at(position, event.y)
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if self.map_area.collidepoint(event.pos):
                if event.button == 1:
                    self.select(event.pos)
                elif event.button in (2, 3):
                    self.drag_button = event.button
            elif event.button == 1:
                if self.regenerate_button.collidepoint(event.pos):
                    self.regenerate()
                for mode, button in self.mode_buttons.items():
                    if button.collidepoint(event.pos):
                        self.set_mode(mode)
                        break
        elif event.type == pygame.MOUSEBUTTONUP and event.button == self.drag_button:
            self.drag_button = None
        elif event.type == pygame.MOUSEMOTION and self.drag_button is not None:
            self.pan += pygame.Vector2(event.rel) / self.map_scale()
        elif event.type == pygame.WINDOWFOCUSLOST:
            self.drag_button = None
        return True

    def text(self, value: str, x: int, y: int, *, font=None, color=TEXT) -> None:
        font = font or self.body_font
        self.screen.blit(font.render(value, True, color), (x, y))

    def label(self, value: str, y: int) -> None:
        self.panel_text(value, y, font=self.label_font, color=ACCENT)

    def panel_text(self, value: str, y: int, *, font=None, color=TEXT) -> None:
        self.text(value, self.panel_x, self.panel_area.top + self.ui_px(y), font=font, color=color)

    def button(self, rect: pygame.Rect, value: str, active: bool) -> None:
        pygame.draw.rect(self.screen, (48, 73, 65) if active else BACKGROUND, rect, border_radius=4)
        pygame.draw.rect(self.screen, ACCENT if active else BORDER, rect, 1, border_radius=4)
        self.text(value, rect.left + self.ui_px(9), rect.centery - self.body_font.get_height() // 2,
                  color=TEXT if active else SECONDARY)

    def draw_map(self) -> None:
        pygame.draw.rect(self.screen, (10, 19, 26), self.map_area)
        rect = self.map_rect()
        if self.scaled_map.get_size() != rect.size:
            self.scaled_map = pygame.transform.smoothscale(self.map_image, rect.size)
        self.screen.set_clip(self.map_area)
        self.screen.blit(self.scaled_map, rect)
        if self.selected is not None:
            x, y = self.selected
            marker = (round(rect.x + (x + 0.5) * rect.width / self.config.width),
                      round(rect.y + (y + 0.5) * rect.height / self.config.height))
            pygame.draw.circle(self.screen, BACKGROUND, marker, 7, 3)
            pygame.draw.circle(self.screen, TEXT, marker, 6, 1)
        self.screen.set_clip(None)
        pygame.draw.rect(self.screen, BORDER, self.map_area, 1)

    def draw_legend(self) -> None:
        y = self.panel_area.top + self.ui_px(159)
        if self.mode in (ViewMode.TERRAIN, ViewMode.WATER):
            river_color = TERRAIN_RIVER_COLOR if self.mode is ViewMode.TERRAIN else RIVER_COLOR
            swatches = (("Ocean", OCEAN_COLOR), ("Lake", LAKE_COLOR), ("River", river_color))
            for i, (label, color) in enumerate(swatches):
                x = self.panel_x + self.ui_px(i * 94)
                pygame.draw.rect(self.screen, color, (x, y + self.ui_px(5), self.ui_px(12), self.ui_px(12)),
                                 border_radius=2)
                self.text(label, x + self.ui_px(18), y, color=SECONDARY)
            return
        if self.mode is ViewMode.WATERSHED:
            self.panel_text("Colors identify shared drainage outlets", 159, color=SECONDARY)
            return

        colors, label = {
            ViewMode.ELEVATION: (ELEVATION_COLORS, "Elevation  0  →  1"),
            ViewMode.SLOPE: (SLOPE_COLORS, f"Slope  0  →  {self.peak_slope:.4f} per cell"),
            ViewMode.FLOW: (FLOW_COLORS, f"Runoff  0  →  {self.peak_flow:,.0f} {self.flow_unit} · log"),
            ViewMode.MOISTURE: (MOISTURE_COLORS, "Soil moisture  0  →  1"),
            ViewMode.LAKE_DEPTH: (LAKE_COLORS, f"Lake depth  0  →  {self.peak_depth:.3f}"),
        }[self.mode]
        for index, color in enumerate(colors):
            pygame.draw.rect(self.screen, color, (self.panel_x + self.ui_px(index * 71), y,
                                                  self.ui_px(71), max(1, self.ui_px(4))))
        self.panel_text(label, 167, color=SECONDARY)

    def draw_inspector(self) -> None:
        self.label("LOCATION", 313)
        if self.selected is None:
            self.panel_text("Click the map to inspect a cell", 335, color=SECONDARY)
            return

        x, y = self.selected
        cell = y, x
        terrain, water = self.world.terrain, self.world.hydrology
        lake_id = water.lake_id[cell]
        if water.ocean[cell]:
            surface = "Ocean"
        elif lake_id:
            surface = f"Lake {lake_id}"
        else:
            surface = "River" if water.river[cell] else "Land"
        receiver = water.downstream[cell]
        destination = "Outlet"
        if receiver >= 0:
            down_y, down_x = divmod(receiver, self.config.width)
            destination = f"Flows to {down_x}, {down_y}"

        self.panel_text(f"x {x}   y {y}   ·   {surface}", 335)
        self.panel_text(f"Elevation {terrain.elevation[cell]:.3f}   Drainage {water.conditioned_elevation[cell]:.3f}", 354)
        moisture = "—" if water.ocean[cell] else f"{water.soil_moisture[cell]:.2f}"
        self.panel_text(f"Slope {terrain.slope[cell]:.4f}   Moisture {moisture}", 373)
        self.panel_text(f"Runoff {water.accumulation[cell]:,.0f}   Watershed {water.watershed[cell]}", 392)
        depth = f"   ·   Depth {water.lake_depth[cell]:.3f}" if lake_id else ""
        self.panel_text(f"{destination}{depth}", 411, color=SECONDARY)

    def draw(self) -> None:
        px = self.ui_px
        self.screen.fill(BACKGROUND)
        self.text("AETHER", px(20), px(13), font=self.title_font)
        self.text("Hydrology  /  v0.1.3", px(161), px(25), color=SECONDARY)
        zoom = f"{self.zoom:.2f}×"
        self.text(zoom, self.map_area.right - self.body_font.size(zoom)[0], px(25), color=SECONDARY)
        self.draw_map()
        pygame.draw.rect(self.screen, PANEL, self.panel_area, border_radius=6)
        self.label("MAP VIEW", 17)
        for index, (mode, rect) in enumerate(self.mode_buttons.items(), start=1):
            self.button(rect, f"{index}  {mode.value}", mode is self.mode)
        self.draw_legend()

        self.label("WORLD", 205)
        seed = str(self.config.seed)
        dimensions = f"{self.config.width} × {self.config.height}"
        if self.body_font.size(f"Seed {seed}   ·   {dimensions}")[0] > self.regenerate_button.width:
            seed = seed[:8] + "…" + seed[-5:]
        land_share = 1 - self.ocean_share - self.lake_share
        self.panel_text(f"Seed {seed}   ·   {dimensions}", 226)
        self.panel_text(f"Land {land_share:.1%}   Ocean {self.ocean_share:.1%}   Lake {self.lake_share:.1%}", 245)
        self.panel_text(f"Lakes {self.lake_count:,}   River cells {self.river_count:,}", 264)
        self.panel_text(f"Sea level {self.config.sea_level:.3g}   Mean elev. {self.mean_elevation:.3f}", 283)
        self.draw_inspector()

        self.label("CONTROLS", 442)
        self.panel_text("Scroll to zoom · Click to inspect", 465, color=SECONDARY)
        self.panel_text("Right or middle drag to pan", 486, color=SECONDARY)
        self.panel_text("Home to reset view · Esc to quit", 507, color=SECONDARY)
        self.panel_text("F11 to toggle fullscreen", 528, color=SECONDARY)
        self.button(self.regenerate_button, "R   Regenerate world", True)
        pygame.display.flip()


def run(config: WorldConfig) -> None:
    pygame.display.init()
    pygame.font.init()
    try:
        screen = pygame.display.set_mode(WINDOW_SIZE, pygame.RESIZABLE)
        pygame.display.set_caption("AETHER — Hydrology")
        viewer = Viewer(screen, config)
        viewer.draw()
        while True:
            first_event = pygame.event.wait()
            for event in (first_event, *pygame.event.get()):
                if not viewer.handle_event(event):
                    return
            viewer.draw()
    finally:
        pygame.quit()
