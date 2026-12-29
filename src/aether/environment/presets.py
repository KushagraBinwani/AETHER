"""Load bundled examples through the same TOML configuration as custom worlds."""

from importlib.resources import files
import tomllib

from .config import WorldConfig


PRESETS = {
    "temperate": "Temperate Earth-like",
    "tropical": "Tropical archipelago",
    "arid": "Arid desert",
    "frozen": "Frozen world",
    "mountainous": "Mountainous world",
    "water": "Water-dominated",
}


def load_preset(name: str) -> WorldConfig:
    if name not in PRESETS:
        raise ValueError(f"Unknown world preset: {name}")
    with files("aether").joinpath("presets", f"{name}.toml").open("rb") as file:
        return WorldConfig.from_mapping(tomllib.load(file))
