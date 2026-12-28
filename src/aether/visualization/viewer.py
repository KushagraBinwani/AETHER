"""Interactive Pygame geography viewer."""

from dataclasses import replace
from random import randrange

import pygame

from aether.environment.config import WorldConfig
from aether.environment.terrain import generate_terrain

from .palette import ViewMode, map_pixels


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
        panel_width = px(289)
        content_height = max(1, height - top - margin)
        self.panel_area = pygame.Rect(width - margin - panel_width, top, panel_width, content_height)
        self.map_area = pygame.Rect(margin, top, max(1, self.panel_area.left - 2 * margin), content_height)

        self.panel_x = self.panel_area.x + px(18)
        inner_width = panel_width - 2 * px(18)
        button_width = (inner_width - px(7)) // 2
        self.mode_buttons = {
            mode: pygame.Rect(self.panel_x + (index % 2) * (button_width + px(7)),
                              top + px(42 + (index // 2) * 35), button_width, px(29))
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
        self.terrain = generate_terrain(self.config)
        self.land_share = self.terrain.land.mean()
        self.mean_elevation = self.terrain.elevation.mean()
        self.peak_slope = self.terrain.slope.max()
        self.selected = None
        self.set_mode(self.mode)

    def regenerate(self) -> None:
        seed = (self.config.seed + randrange(1, 2**32)) % 2**32
        self.config = replace(self.config, seed=seed)
        self.generate()

    def set_mode(self, mode: ViewMode) -> None:
        self.mode = mode
        pixels = map_pixels(self.terrain, self.config.sea_level, mode)
        # Pygame surfarrays are indexed [x, y, channel].
        self.map_image = pygame.surfarray.make_surface(pixels.swapaxes(0, 1)).convert()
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
            if pygame.K_1 <= event.key <= pygame.K_4:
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
            # Keep classification colors discrete while resampling water coverage.
            scaler = pygame.transform.scale if self.mode is ViewMode.WATER else pygame.transform.smoothscale
            self.scaled_map = scaler(self.map_image, rect.size)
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

    def draw(self) -> None:
        px = self.ui_px
        self.screen.fill(BACKGROUND)
        self.text("AETHER", px(20), px(13), font=self.title_font)
        self.text("Geography  /  v0.1.1", px(161), px(25), color=SECONDARY)
        zoom = f"{self.zoom:.2f}×"
        self.text(zoom, self.map_area.right - self.body_font.size(zoom)[0], px(25), color=SECONDARY)
        self.draw_map()
        pygame.draw.rect(self.screen, PANEL, self.panel_area, border_radius=6)
        self.label("MAP VIEW", 17)
        for index, (mode, rect) in enumerate(self.mode_buttons.items(), start=1):
            self.button(rect, f"{index}  {mode.value}", mode is self.mode)
        legend = {
            ViewMode.TERRAIN: "Deep water · coast · high peaks",
            ViewMode.ELEVATION: "Dark 0.0  →  light 1.0",
            ViewMode.SLOPE: f"Dark 0  →  light {self.peak_slope:.4f}",
            ViewMode.WATER: "Blue water · tan land",
        }
        self.panel_text(legend[self.mode], 114, color=SECONDARY)

        self.label("WORLD", 156)
        seed = f"Seed {self.config.seed}"
        if self.body_font.size(seed)[0] > self.regenerate_button.width:
            seed = seed[:22] + "…" + seed[-6:]
        self.panel_text(seed, 180)
        self.panel_text(f"{self.config.width} × {self.config.height} cells", 204)
        self.panel_text(f"Land {self.land_share:.1%}   Water {1 - self.land_share:.1%}", 228)
        self.panel_text(f"Sea level {self.config.sea_level:g}   Mean elev. {self.mean_elevation:.3f}", 252)

        self.label("LOCATION", 295)
        if self.selected is None:
            self.panel_text("Click the map to inspect a cell", 319, color=SECONDARY)
        else:
            x, y = self.selected
            surface = "Water" if self.terrain.water[y, x] else "Land"
            self.panel_text(f"x {x}   y {y}   ·   {surface}", 319)
            self.panel_text(f"Elevation  {self.terrain.elevation[y, x]:.4f}", 343)
            self.panel_text(f"Slope  {self.terrain.slope[y, x]:.4f} per cell", 367)

        self.label("CONTROLS", 415)
        self.panel_text("Scroll to zoom", 439, color=SECONDARY)
        self.panel_text("Right or middle drag to pan", 463, color=SECONDARY)
        self.panel_text("Home to reset view · Esc to quit", 487, color=SECONDARY)
        self.panel_text("F11 to toggle fullscreen", 511, color=SECONDARY)
        self.text("Water follows the sea-level threshold.", self.panel_x,
                  self.panel_area.bottom - px(71), color=SECONDARY)
        self.button(self.regenerate_button, "R   Regenerate world", True)
        pygame.display.flip()


def run(config: WorldConfig) -> None:
    pygame.display.init()
    pygame.font.init()
    try:
        screen = pygame.display.set_mode(WINDOW_SIZE, pygame.RESIZABLE)
        pygame.display.set_caption("AETHER — Geography")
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
