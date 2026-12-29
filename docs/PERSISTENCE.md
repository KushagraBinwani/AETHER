# Simulation persistence

The headless API is in `aether.persistence`. Save between simulation ticks. The target directory must exist.

```python
import numpy as np

from aether.environment.config import WorldConfig
from aether.environment.simulation import Environment
from aether.environment.world import generate_world
from aether.organisms.population import generate_population
from aether.persistence import load_simulation, save_simulation

cfg = WorldConfig(width=128, height=96)
world = generate_world(cfg)
sim = Environment(world, cfg)
cells = generate_population(world.soil.ground, world.space, cfg.seed)
rng = np.random.default_rng(8)
sim.step()

save_simulation("world.aether", sim, cells, generators={"experiment": rng})
snapshot = load_simulation("world.aether")
assert snapshot.population == cells
snapshot.environment.step()
assert snapshot.environment.tick == 2
```

`save_simulation(path, environment, population, generators=...)` writes a version 1 ZIP. Its JSON manifest contains the configuration, physical dimensions, seed, clock and fractional scheduler credit, ProtoCell records, and states of named NumPy generators. The six `.npy` entries store nutrients, moisture, productivity, lake volume, latest overflow, and the cached wet footprint used for moisture. The archive uses explicit float32, float64, and Boolean array types. All existing ProtoCell fields, including dead cells, are restored. Population creation itself is seeded and has no retained generator.

`load_simulation(path)` returns a `SimulationSnapshot` with the restored `environment`, `population`, and named `generators`. It checks archive membership and array sizes, schema version, types, shapes, ranges, and the world fingerprint. Static fields, weather at the saved tick, and lake geometry are reconstructed from the saved configuration and state. The loader reads fixed numeric NumPy arrays and JSON directly. An unsupported or malformed snapshot raises `SaveFormatError`. Missing files raise `FileNotFoundError`.

Files are written to a sibling temporary file, flushed, synchronized, and atomically moved over the destination. An interruption before replacement leaves a pre-existing save in place. The API assumes a quiescent simulation during a save and one writer per path. The format currently caps archives at 64 MiB and populations at 100,000 cells.

Restoration is deterministic for an unchanged model and compatible numerical stack. A fingerprint mismatch rejects a snapshot when regeneration differs. There is no migration path across incompatible format versions. The API persists NumPy generators supplied by the caller, and playback after restoration still depends on the sequence of real-time `advance` calls. Camera state, display caches, and module-global random state used by the viewer are outside the headless snapshot.

Run `.\.venv\Scripts\python.exe -m pytest tests/test_persistence.py` to exercise continuation, empty populations, corrupted arrays, and interrupted writes.
