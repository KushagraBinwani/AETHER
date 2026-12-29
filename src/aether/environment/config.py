"""Configuration for procedural geography."""

from dataclasses import dataclass, field
from math import isfinite
from pathlib import Path
import tomllib

from .settings import BiomeConfig, ClimateConfig, ClockConfig, ResourceConfig
from .space import Space


@dataclass(frozen=True, slots=True)
class HydrologyConfig:
    river_threshold: int = 220
    lake_min_depth: float = 0.002
    moisture_distance: float = 14.0
    moisture_slope_scale: float = 0.025
    scale_river_threshold: bool = True
    lake_seepage: float = 0.35
    lake_depth_scale: float = 5000.0

    def __post_init__(self) -> None:
        if type(self.river_threshold) is not int or self.river_threshold < 1:
            raise ValueError("river_threshold must be a positive integer")
        for name in ("lake_min_depth", "moisture_distance", "moisture_slope_scale"):
            value = getattr(self, name)
            if type(value) not in (int, float) or not isfinite(value) or value <= 0:
                raise ValueError(f"{name} must be finite and positive")
        if self.lake_min_depth > 1:
            raise ValueError("lake_min_depth must be at most 1")
        if type(self.scale_river_threshold) is not bool:
            raise ValueError("scale_river_threshold must be true or false")
        from .settings import in_range

        in_range("lake_seepage", self.lake_seepage, 0, 100)
        in_range("lake_depth_scale", self.lake_depth_scale, 1, 1_000_000)


@dataclass(frozen=True, slots=True)
class WorldConfig:
    width: int = 512
    height: int = 512
    seed: int = 42
    sea_level: float = 0.40
    octaves: int = 6
    persistence: float = 0.5
    lacunarity: float = 2.0
    island: bool = True
    hydrology: HydrologyConfig = field(default_factory=HydrologyConfig, kw_only=True)
    climate: ClimateConfig = field(default_factory=ClimateConfig, kw_only=True)
    resources: ResourceConfig = field(default_factory=ResourceConfig, kw_only=True)
    biomes: BiomeConfig = field(default_factory=BiomeConfig, kw_only=True)
    clock: ClockConfig = field(default_factory=ClockConfig, kw_only=True)
    space: Space = field(default_factory=Space, kw_only=True)

    def __post_init__(self) -> None:
        for name, minimum in (("width", 2), ("height", 2), ("seed", 0), ("octaves", 1)):
            value = getattr(self, name)
            if type(value) is not int or value < minimum:
                raise ValueError(f"{name} must be an integer >= {minimum}")

        for name in ("sea_level", "persistence", "lacunarity"):
            value = getattr(self, name)
            if type(value) not in (int, float) or not isfinite(value):
                raise ValueError(f"{name} must be a finite number")

        if not 0.0 <= self.sea_level <= 1.0:
            raise ValueError("sea_level must be between 0 and 1")
        if not 0.0 <= self.persistence <= 1.0:
            raise ValueError("persistence must be between 0 and 1")
        if self.lacunarity <= 1.0:
            raise ValueError("lacunarity must be greater than 1")
        if type(self.island) is not bool:
            raise ValueError("island must be true or false")

    @classmethod
    def from_toml(cls, path: str | Path) -> "WorldConfig":
        with Path(path).open("rb") as file:
            return cls.from_mapping(tomllib.load(file))

    @classmethod
    def from_mapping(cls, values: dict) -> "WorldConfig":
        if not isinstance(values.get("world"), dict):
            raise ValueError("Configuration requires a [world] table")
        return cls(**values["world"], hydrology=HydrologyConfig(**values.get("hydrology", {})),
                   climate=ClimateConfig(**values.get("climate", {})),
                   resources=ResourceConfig(**values.get("resources", {})),
                   biomes=BiomeConfig(**values.get("biomes", {})),
                   clock=ClockConfig(**values.get("clock", {})),
                   space=Space(**values.get("space", {})))
