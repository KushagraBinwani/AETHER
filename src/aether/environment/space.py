from dataclasses import dataclass
from math import isfinite


@dataclass(frozen=True, slots=True)
class Space:
    width: float = 512.0
    height: float = 512.0

    def __post_init__(self) -> None:
        if not all(
            isfinite(v) and v > 0
            for v in (self.width, self.height)
        ):
            raise ValueError(
                "World dimensions must be finite and positive"
            )

    def grid_index(
        self,
        x: float,
        y: float,
        shape: tuple[int, int]
    ) -> tuple[int, int]:

        if not (0 <= x < self.width and 0 <= y < self.height):
            raise ValueError("Position outside world boundaries")

        rows, columns = shape

        row = int(y / self.height * rows)
        column = int(x / self.width * columns)

        return row, column