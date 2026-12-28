"""In-app editing of the settings used to regenerate the world."""

from dataclasses import replace

import pygame

from aether.environment.config import WorldConfig
from aether.environment.presets import PRESETS, load_preset

from .theme import ACCENT, BORDER, PANEL, SECONDARY


FIELD_NAMES = ("Seed", "Width", "Height", "Sea level")


class WorldEditor:
    def __init__(self, config: WorldConfig) -> None:
        self.preset = None
        self.read_config(config)

    def read_config(self, config: WorldConfig) -> None:
        self.config = config
        self.values = [str(config.seed), str(config.width), str(config.height), str(config.sea_level)]
        self.focus = 0
        self.replace_next = True
        self.error = ""

    def layout(self, viewer):
        px = viewer.ui_px
        panel = pygame.Rect(0, 0, px(442), px(438))
        panel.center = viewer.screen.get_rect().center
        cards = {name: pygame.Rect(panel.left + px(24 + (i % 2) * 200), panel.top + px(56 + (i // 2) * 29),
                                   px(192), px(24)) for i, name in enumerate(PRESETS)}
        rows = [pygame.Rect(panel.left + px(144), panel.top + px(164 + row * 44), px(272), px(31))
                for row in range(4)]
        cancel = pygame.Rect(panel.left + px(24), panel.bottom - px(49), px(120), px(30))
        apply = pygame.Rect(panel.right - px(171), cancel.top, px(147), px(30))
        return panel, cards, rows, cancel, apply

    def result(self) -> WorldConfig | None:
        try:
            seed, width, height = map(int, self.values[:3])
            if not 2 <= width <= 1024 or not 2 <= height <= 1024:
                raise ValueError("In-app dimensions must be 2–1024 cells.")
            return replace(self.config, seed=seed, width=width, height=height, sea_level=float(self.values[3]))
        except ValueError as error:
            self.error = (str(error) if "invalid literal" not in str(error) and "could not convert" not in str(error)
                          else "Enter a numeric value in each field.")
            return None

    def handle(self, event, viewer) -> None:
        apply = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                viewer.close_editor()
            elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                apply = True
            elif event.key == pygame.K_TAB:
                direction = -1 if event.mod & pygame.KMOD_SHIFT else 1
                self.focus = (self.focus + direction) % len(self.values)
                self.replace_next = True
            elif event.key == pygame.K_BACKSPACE:
                self.values[self.focus] = "" if self.replace_next else self.values[self.focus][:-1]
                self.replace_next = False
        elif event.type == pygame.TEXTINPUT:
            legal = "0123456789." if self.focus == 3 else "0123456789"
            typed = "".join(char for char in event.text if char in legal)
            if not typed:
                return
            value = "" if self.replace_next else self.values[self.focus]
            self.values[self.focus] = (value + typed)[:22]
            self.replace_next = False
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            _, cards, rows, cancel, submit = self.layout(viewer)
            for name, card in cards.items():
                if card.collidepoint(event.pos):
                    self.read_config(load_preset(name))
                    self.preset = name
                    return
            for index, rect in enumerate(rows):
                if rect.collidepoint(event.pos):
                    self.focus = index
                    self.replace_next = True
            if cancel.collidepoint(event.pos):
                viewer.close_editor()
            apply = submit.collidepoint(event.pos)
        if apply:
            result = self.result()
            if result is not None:
                viewer.close_editor()
                viewer.config = result
                viewer.generate()
                viewer.reset_view()

    def draw(self, viewer) -> None:
        panel, cards, rows, cancel, apply = self.layout(viewer)
        px = viewer.ui_px
        veil = pygame.Surface(viewer.screen.get_size(), pygame.SRCALPHA)
        veil.fill((6, 13, 19, 185))
        viewer.screen.blit(veil, (0, 0))
        pygame.draw.rect(viewer.screen, PANEL, panel, border_radius=8)
        pygame.draw.rect(viewer.screen, BORDER, panel, 1, border_radius=8)
        left = panel.left + px(24)
        viewer.text("WORLD GENERATION", left, panel.top + px(22), font=viewer.label_font, color=ACCENT)
        for name, card in cards.items():
            viewer.button(card, PRESETS[name], self.preset == name)
        for index, (name, value, rect) in enumerate(zip(FIELD_NAMES, self.values, rows)):
            viewer.text(name, left, rect.y + px(5), color=SECONDARY)
            viewer.button(rect, value or " ", index == self.focus)
        viewer.text(self.error or "Tab to select a field · Enter to generate", left, panel.top + px(354),
                    color=(236, 158, 132) if self.error else SECONDARY)
        viewer.button(cancel, "Cancel", False)
        viewer.button(apply, "Generate world", True)
