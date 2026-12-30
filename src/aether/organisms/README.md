# Organisms

The `organisms` package contains the initial artificial-life population model. In the current Genesis implementation it defines a lightweight cell data structure and a deterministic way to seed a population onto suitable ground cells. It does **not** yet implement cell metabolism, movement, reproduction, interaction, neural networks, or evolutionary behaviour.

## Modules

### `cell.py`

Defines `ProtoCell`, a slotted dataclass representing one individual cell.

| Field | Meaning |
| --- | --- |
| `cell_id` | Identifier assigned when the population is generated. |
| `generation` | Generation number; newly seeded cells start at `0`. |
| `x`, `y` | Continuous position in world-space coordinates. |
| `orientation` | Heading in radians. |
| `diameter` | Cell diameter in world-space units; defaults to `1.0`. |
| `energy` | Internal energy reserve; defaults to `50.0`. |
| `hydration` | Internal hydration reserve; defaults to `80.0`. |
| `nutrients` | Internal nutrient reserve; defaults to `10.0`. |
| `biomass` | Cell biomass; defaults to `1.0`. |
| `health` | Health value; defaults to `100.0`. |
| `waste` | Accumulated waste; defaults to `0.0`. |
| `age` | Cell age; defaults to `0.0`. |

Convenience properties:

- `is_alive` is `True` while `health > 0`.
- `radius` returns half the diameter.
- `position` returns `(x, y)`.

The dataclass uses `slots=True`, so instances have a compact fixed set of attributes. The fields are mutable; the `is_alive`, `radius`, and `position` properties are derived from the current field values.

### `population.py`

Defines `generate_population(ground, space, seed, count=500)`, which returns a `list[ProtoCell]`.

The function:

1. Finds the valid placement sites using `np.flatnonzero(ground)`.
2. Creates a NumPy random generator from `[seed, 301]`, keeping population placement deterministic for a given seed and input ground mask.
3. Selects up to `count` distinct valid sites without replacement. If fewer valid sites exist than requested, it creates only as many cells as there are sites.
4. Converts each selected grid site into a continuous `(x, y)` position inside that site's world-space cell using `Space.width` and `Space.height`.
5. Assigns sequential IDs starting at `1`, generation `0`, and a random orientation in the range `[0, 2π)`.

The function expects `ground` to be a two-dimensional boolean-like mask matching the environment grid, and `space` to describe the continuous dimensions of that world.

## Example

```python
from aether.environment.space import Space
from aether.environment.world import generate_world
from aether.environment.config import WorldConfig
from aether.organisms.population import generate_population

config = WorldConfig(seed=42, width=512, height=512)
world = generate_world(config)
space = Space(width=512, height=512)

cells = generate_population(
    ground=world.soil.ground,
    space=space,
    seed=config.seed,
    count=500,
)

if cells:
    first = cells[0]
    print(first.cell_id, first.position, first.is_alive)
```

`world.soil.ground` excludes ocean, retained lake, and river cells, so the generated population is placed on the current model's eligible ground mask.

## Coordinate systems

Environmental arrays are indexed by integer grid coordinates `[row, column]` (equivalent to `[y, x]`). `ProtoCell.x` and `ProtoCell.y` are instead continuous world-space coordinates. `Space.grid_index(x, y, shape)` converts a valid world-space position back to `(row, column)` and raises `ValueError` when the position lies outside the world bounds.

The current viewer uses a `Space` of `512 × 512` world units and seeds 500 cells after each world generation. Cell placement is therefore independent of the raster resolution while remaining constrained to valid ground cells.

## Current scope

`ProtoCell` currently stores state; it does not update that state. `generate_population` initializes a population; it does not simulate population dynamics. The viewer can draw the seeded cells as an overlay, but the presence of a cell on the map should not be interpreted as evidence of implemented biological behaviour. Future physiology, decision-making, movement, reproduction, and cell-to-environment coupling should be added as explicit simulation systems rather than assumed to exist in these two modules.
