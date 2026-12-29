# AETHER

AETHER is an Earth-inspired, configurable artificial-life sandbox. In v0.2.0 Environment, explore seeded terrain, rivers, climate, soils, and potential habitats, and watch seasonal changes and nutrient regeneration over simulated time.

## Launch on Windows PowerShell

Install Python **3.13.5** with the Python launcher. From the repository root, run the following commands.

```powershell
py -3.13 --version
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
.\.venv\Scripts\python.exe -m aether.visualization --config configs/default.toml
```

Use `--seed 12345` alongside `--config` to reopen a world with that seed and the same terrain settings. Running without `--config` uses the built-in defaults, including a 512 × 512 grid.

| Control | Action |
| --- | --- |
| `1`–`4` or map view buttons | Terrain, Elevation, Slope, and Water |
| `5`–`8` or map view buttons | Flow accumulation, Watersheds, Soil moisture, and Lake depth |
| `R` or **New seed** | Generate a new seed using the current settings |
| `Tab` or sidebar tabs | Switch between Geography, Climate, and Habitat layers |
| `G` or **Configure** | Select a world preset or edit the seed, grid dimensions, and sea level, then regenerate |
| `Space`, `.`, `-` / `=` | Pause or resume, advance a single tick, or halve or double simulation speed |
| Left-click the map | Inspect coordinates, surface type, original and conditioned elevation, slope, moisture, runoff, watershed, downstream cell, and lake depth where applicable |
| Mouse wheel | Zoom around the pointer |
| Right or middle mouse drag | Pan the map |
| `Home` | Reset the map view |
| `F11` | Toggle fullscreen and restore the previous window size on return |
| `Esc` | Quit |

## Terrain settings

Edit the `[world]` table in [`configs/default.toml`](configs/default.toml) and relaunch. Width and height are in cells and must each be at least 2. The seed is a non-negative integer. Octaves set the maximum number of noise layers, persistence (0 to 1) sets each layer's amplitude relative to the previous one, and lacunarity (greater than 1) sets the frequency multiplier. Set `island = false` to disable edge falloff.

The generator uses fractal Brownian motion. It fills a coarse lattice with seeded random values, interpolates smoothly between them, and adds finer layers with progressively adjusted amplitudes. The grid resolution limits the finest layer. Island shaping lowers the outer portion of the map before normalization, favoring water near the edges. Each world's original elevation is scaled to the 0–1 range. Cells at or below sea level qualify as ocean only when they connect to the edge through other cells at or below sea level. Inland lakes follow terrain depressions and may sit above sea level.

Slope is the magnitude of the original elevation gradient, in normalized elevation units per cell. The slope view maps zero to the darkest color and the current world's steepest cell to the lightest color.

## Hydrology settings

The optional `[hydrology]` table in [`configs/default.toml`](configs/default.toml) controls channel density, lake visibility, and soil moisture. Relaunch after editing it.

| Setting | Default | Effect |
| --- | --- | --- |
| `river_threshold` | `220` | Minimum contributing area to draw a river, measured in cells on a reference 512 × 512 grid. |
| `scale_river_threshold` | `true` | Treat dimensions as samples of the same extent. Set to `false` to count contributing cells directly. |
| `lake_min_depth` | `0.002` | Minimum peak depth of a lake basin, in normalized elevation units. Retained lakes include their shallower shores. |
| `moisture_distance` | `14.0` | Distance in cells over which the freshwater contribution to soil moisture falls to about 37%. |
| `moisture_slope_scale` | `0.025` | Slope at which ground retains half of its estimated moisture. |

Flow uses a logarithmic scale so small tributaries remain visible beside large rivers. Watershed colors denote shared outlets. Lake depth is relative to each lake's spill elevation and is shown in normalized elevation units. Soil moisture is a unitless 0–1 estimate. See [Hydrology design](docs/HYDROLOGY.md) for drainage rules, boundary assumptions, and limitations.

## World presets and simulation settings

Choose a preset in **Configure**, or launch one from PowerShell.

```powershell
.\.venv\Scripts\python.exe -m aether.visualization --preset tropical --seed 17
```

`--preset` selects `temperate`, `tropical`, `arid`, `frozen`, `mountainous`, or `water`. Each preset is an ordinary [TOML file](src/aether/presets). Copy a file and launch it with `--config` to customize it. The built-in default retains uniform runoff. The example presets use climate-weighted runoff. Both models share the same drainage graph.

The `[world]`, `[hydrology]`, `[climate]`, `[resources]`, `[biomes]`, and `[clock]` settings define a new world and its initial conditions. Edit them in TOML and launch again. The in-app editor applies a preset or changes seed, size, and sea level by regenerating. During a simulation, play, pause, single-step, and speed are live controls. Speed changes the number of ticks per real second while each tick keeps the same simulated duration.

The [environment design](docs/ENVIRONMENT.md) documents units, dependencies, and model limits. Soil moisture and rainfall remain estimates, and static runoff represents contributing area or effective annual-average precipitation.

## Tests

```powershell
.\.venv\Scripts\python.exe -m pytest
```

Run the [headless benchmark](scripts/benchmark_environment.py) to measure generation and time per simulation tick on your machine.

```powershell
.\.venv\Scripts\python.exe scripts/benchmark_environment.py
```
