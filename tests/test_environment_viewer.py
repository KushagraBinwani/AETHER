import numpy as np
import pygame

from aether.environment.config import WorldConfig
from aether.environment.presets import load_preset
from aether.visualization.palette import ViewMode
from aether.visualization.viewer import LAYERS, Viewer

from test_hydrology_viewer import display


def _click(viewer, rect):
    viewer.handle_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=rect.center))


def _key(viewer, key):
    viewer.handle_event(pygame.event.Event(pygame.KEYDOWN, key=key, mod=0))


def test_each_environment_layer_renders_and_fits_the_sidebar(display, monkeypatch):
    viewer = Viewer(pygame.display.set_mode((1080, 700), pygame.RESIZABLE), WorldConfig(width=128, height=96))
    viewer.selected = (64, 48)
    original = viewer.text

    def bounds(value, x, y, *, font=None, **kwargs):
        if x >= viewer.panel_area.left:
            rect = pygame.Rect((x, y), (font or viewer.body_font).size(value))
            assert viewer.panel_area.contains(rect), (value, rect, viewer.panel_area)
        original(value, x, y, font=font, **kwargs)

    monkeypatch.setattr(viewer, "text", bounds)
    for size in ((640, 480), (1366, 768), (1920, 1080)):
        viewer.screen = pygame.display.set_mode(size, pygame.RESIZABLE)
        viewer.handle_event(pygame.event.Event(pygame.WINDOWSIZECHANGED))
        for group, modes in LAYERS.items():
            _click(viewer, viewer.tab_buttons[group])
            assert viewer.group == group
            for mode in modes:
                _click(viewer, viewer.mode_buttons[mode])
                assert viewer.mode is mode
                viewer.draw()


def test_simulation_controls_update_active_weather_texture(display):
    viewer = Viewer(pygame.display.set_mode((1024, 700)), WorldConfig(width=80, height=65))
    viewer.set_mode(ViewMode.SUNLIGHT)
    before = pygame.surfarray.array3d(viewer.map_image)
    _click(viewer, viewer.sim_buttons["step"])
    assert viewer.environment.tick == 1 and viewer.environment.paused
    assert viewer.map_tick == 1
    assert not np.array_equal(before, pygame.surfarray.array3d(viewer.map_image))
    _key(viewer, pygame.K_EQUALS)
    assert viewer.environment.speed == 2
    _key(viewer, pygame.K_SPACE)
    viewer.advance(1)
    assert viewer.environment.tick == 5 and viewer.map_tick == 5


def test_world_editor_validates_then_regenerates_from_settings(display):
    viewer = Viewer(pygame.display.set_mode((1080, 700)), WorldConfig(width=80, height=65))
    _click(viewer, viewer.world_button)
    editor = viewer.world_editor
    assert editor is not None
    editor.values[1] = "0"
    _key(viewer, pygame.K_RETURN)
    assert editor.error and viewer.config.width == 80
    editor.values[1] = "93"
    viewer.handle_event(pygame.event.Event(pygame.TEXTINPUT, text="81"))
    _key(viewer, pygame.K_RETURN)
    assert viewer.world_editor is None and viewer.config.seed == 81
    assert viewer.world.terrain.elevation.shape == (65, 93)
    assert viewer.environment.tick == 0 and viewer.environment.paused


def test_configure_applies_a_preset_with_seed_override(display):
    viewer = Viewer(pygame.display.set_mode((1080, 700)), WorldConfig(width=80, height=65))
    _key(viewer, pygame.K_g)
    editor = viewer.world_editor
    _, cards, _, _, _ = editor.layout(viewer)
    _click(viewer, cards["frozen"])
    assert editor.config == load_preset("frozen")
    editor.values[1:3] = ["78", "64"]
    viewer.handle_event(pygame.event.Event(pygame.TEXTINPUT, text="27"))
    _key(viewer, pygame.K_RETURN)
    assert viewer.world_editor is None
    assert viewer.config.climate == load_preset("frozen").climate
    assert viewer.config.seed == 27 and viewer.world.terrain.elevation.shape == (64, 78)


def test_live_overlay_at_max_zoom_scales_only_the_viewport(display):
    viewer = Viewer(pygame.display.set_mode((1366, 768)), WorldConfig(width=220, height=171))
    viewer.set_mode(ViewMode.TEMPERATURE)
    viewer.zoom = 5
    viewer.pan.update(7, -4)
    viewer.draw()
    rect = viewer.map_rect()
    x, y = viewer.map_area.center
    _click(viewer, pygame.Rect(x, y, 1, 1))
    assert viewer.selected == ((x - rect.left) * 220 // rect.width, (y - rect.top) * 171 // rect.height)
    assert rect.width > 2 * viewer.scaled_map.get_width()
    assert rect.height > 2 * viewer.scaled_map.get_height()
