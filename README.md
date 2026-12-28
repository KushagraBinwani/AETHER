# AETHER

AETHER is an Earth-inspired, configurable artificial-life sandbox. The v0.1.1 Geography viewer lets you explore seeded worlds and inspect the elevation and slope of individual cells.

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
| `1`–`4` or map view buttons | Switch between Terrain, Elevation, Slope, and Water |
| `R` or **Regenerate world** | Generate a new seed using the current settings |
| Left-click the map | Inspect cell coordinates, elevation, slope, and land or water |
| Mouse wheel | Zoom around the pointer |
| Right or middle mouse drag | Pan the map |
| `Home` | Reset the map view |
| `F11` | Toggle fullscreen and restore the previous window size on return |
| `Esc` | Quit |

## Terrain settings

Edit the `[world]` table in [`configs/default.toml`](configs/default.toml) and relaunch. Width and height are in cells and must each be at least 2. The seed is a non-negative integer. Octaves set the maximum number of noise layers, persistence (0 to 1) sets each layer's amplitude relative to the previous one, and lacunarity (greater than 1) sets the frequency multiplier. Set `island = false` to disable edge falloff.

The generator uses fractal Brownian motion. It fills a coarse lattice with seeded random values, interpolates smoothly between them, and adds finer layers with progressively adjusted amplitudes. The grid resolution limits the finest layer. Island shaping lowers the outer portion of the map before normalization, favoring water near the edges. Each world's elevation is scaled to the 0–1 range. Cells at or below sea level are water, and all other cells are land.

Slope is the magnitude of the elevation gradient, in normalized elevation units per cell. The slope view maps zero to the darkest color and the current world's steepest cell to the lightest color. Water is an elevation-based coverage approximation.

## Tests

```powershell
.\.venv\Scripts\python.exe -m pytest
```
