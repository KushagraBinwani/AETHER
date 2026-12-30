# Genesis biology progress

Work on `feature/life-cycle` started at clean commit `95e42fc`. Both the 21-gene phenotype implementation and Genesis visualization are present. Native baseline on the project virtual environment passed 188 tests in 9.87 s.

1. Implemented uncached physiology and pure finite waste allocation. The environment holds area-integrated nutrient units, normalized moisture and Celsius weather. Next connect displacement to local stores, then integrate survival, movement, persistence and observation. Calibration is pending.
2. Added validated settings, inherited rate factors, activity memory, separate stress and damage, paid repair and excretion. Passed 44 focused tests including persistence and phenotype regressions. Activity is not yet driven by the clock or persisted.
3. Implemented proportional sharing, water exchange, conversion, local returns and overflow, swept terrestrial movement and independent exploration. Clock tests, motion, metabolic and config checks passed (48). An initial 192-hour trial had zero contested default tiles. Limiting soil access to 0.75 units/SU²/h produced 121 and 103 contested updates for seeds 17 and 42. Versioning the new reservoirs and connecting the viewer are next.
4. Connected the fixed-step clock and added v3 archive validation with v1/v2 migration. Native suite passed 266 tests including exact save/resume, proportional competition, no postmortem updates, rectangular worlds, swept coastline motion and substeps. Next verify live displays and run the rendering benchmark.
