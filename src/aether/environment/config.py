"""Configuration for procedural geography."""

from dataclasses import dataclass
from math import isfinite
from pathlib import Path
import tomllib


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
            values = tomllib.load(file)
        if not isinstance(values.get("world"), dict):
            raise ValueError("Configuration requires a [world] table")
        return cls(**values["world"])
