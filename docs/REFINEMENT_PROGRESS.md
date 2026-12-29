# AETHER-002 and AETHER-003 progress

The work started on `feature/environment-refinement` from `0d39a89`. The pre-existing untracked `tests/test_population.py` is included in local test runs and belongs to the existing organism work.

- Baseline at `0d39a89`: 90 tests passed on Python 3.13.5. At 512², the three-seed benchmark recorded 2.793 seconds generation and 80.79 ms/tick. The default arid preset measured 24.221% freshwater. Temperate nutrient capacities from 128² through 1024² were 805,507, 3,375,888, 13,451,362, and 51,494,886 units.
- Lake storage implemented and verified with 93 passing tests. Climate-weighted drainage is now the default. Legacy low-level hydrology still exposes the fully filled basin footprint for layout studies.
- Next environmental checkpoints cover physical grid geometry and configuration validation.
- Infrastructure work follows with a standalone spatial index and versioned snapshots.

Checkpoint details and final reproducible commands will be recorded here as each subsystem is verified.
