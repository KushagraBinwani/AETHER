import numpy as np

from aether.environment.space import Space
from aether.organisms.cell import ProtoCell


def generate_population(
    ground: np.ndarray,
    space: Space,
    seed: int,
    count: int = 500
) -> list[ProtoCell]:

    rng = np.random.default_rng([seed, 301])

    sites = np.flatnonzero(ground)

    selected = rng.choice(
        sites,
        size=min(count, len(sites)),
        replace=False
    )

    rows, columns = ground.shape

    cells = []

    for cell_id, site in enumerate(selected, start=1):
        row, column = divmod(int(site), columns)

        x = (column + rng.random()) * space.width / columns
        y = (row + rng.random()) * space.height / rows

        cell = ProtoCell(
            cell_id=cell_id,
            generation=0,
            x=x,
            y=y,
            orientation=rng.uniform(0, 2 * np.pi)
        )

        cells.append(cell)

    return cells