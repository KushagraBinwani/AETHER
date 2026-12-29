# Decisions
Established: continuous 2D organism space; discretized environmental fields; Earth-inspired configurable environment; visualization from day one; modular simulation and rendering; eventual evolution, learning and environmental modification; research direction deferred.
Implementation defaults are Python, NumPy, SciPy, Pygame, pytest, a 512 × 512 grid, and seeded terrain generation. v0.1.3 uses an open map perimeter, edge-connected oceans, and static D8 drainage. See [Hydrology design](HYDROLOGY.md) for the model assumptions. Reproduction modes and detailed climate physics remain open.

v0.2.0 derives climate normals from terrain and ocean connectivity, then applies optional climate-weighted runoff to the existing drainage graph. Habitat potential uses climate normals. The fixed-step clock updates weather and finite soil stocks independently of generation. Presets exercise the same TOML-driven engine. See [Environmental model](ENVIRONMENT.md).

Genesis uses an independent physical `Space`, climate-weighted runoff by default, and catchment-fed lake storage. Resource stocks integrate nutrient density over grid-cell area. The standalone spatial hash and versioned snapshots are available for future simulation systems. See [Environmental engine refinement](ENVIRONMENT_REFINEMENT.md), [Spatial index](SPATIAL_INDEX.md), and [Persistence](PERSISTENCE.md).
