# Genesis visualization

## Controls and manual verification

Start from the repository root using PowerShell.

```powershell
.\.venv\Scripts\python.exe -m aether.visualization --config configs/default.toml
.\.venv\Scripts\python.exe -m aether.visualization --preset tropical --seed 17 --max-zoom 20
```

1. Click a living organism. Compare the cell ID and pigmentation in its inspector, then click an organism elsewhere on the map. The picture and readouts follow the new selection immediately. An organism is outlined on the map while the terrain marker is suppressed. The Local environment tab samples the organism's actual centre.
2. Open Physiology, Genome, and Local environment. The observation stage stays visible. Scroll inside the panel or use Page Up and Page Down to see all 21 genes and the other detail rows. Click the panel without activating a control to confirm the underlying map keeps its selection.
3. Press `M` to expand the same cell into the microscope. Press `M` or `Esc` to return with the same tab and selection. Run the simulation with `Space` before expanding if you want to watch the internal details drift. Pausing freezes the details. `A` toggles animation.
4. Press `D` to open Population. Confirm play/step controls and map input are blocked while it is open. Open Genetics and browse categories and genes. The plot uses retained cells, and hue mean and standard deviation are circular. The selected-cell button returns to its live inspector. **Colour map by trait** applies the selected gene to map colours.
5. Press `V` to cycle through inherited pigmentation, living-population-relative health, energy, hydration, nutrients and generation, and normalized gene colours. The microscope and normal observation stage retain the organism's inherited pigmentation. Press `C` to hide organisms and clear organism selection. Click the terrain to inspect it while the cells are hidden.
6. Zoom toward the cursor and pan at high magnification. Test `F11`, window resizing, `Home`, and `R`. Regeneration clears selection. Use `Esc` to dismiss the active overlay or selection before closing the application.

The preview uses decorative membrane, cytoplasm, core, granules, and highlights. Visual animation follows simulation clock progress and leaves coordinates and physiology untouched. The magnification label compares the preview diameter with the map glyph diameter. At high map magnification, river strokes are drawn directly from the same D8 links, and water and terrain textures are visually interpolated. Selecting a map point uses the authoritative grid index. Lake and coastline detail remains limited by grid sampling.

The dashboard caches statistics by population replacement, population count, explicit mutation notification, and simulation tick. Hosts that mutate cells directly while paused should call `Viewer.notify_population_changed()` after those changes. This avoids scanning every living cell for paused frames. Cells are selectable while alive and visible. A cell that dies during an existing inspection retains its readout and loses its map glyph. Large overlays use modal input, while the regular inspector only captures pointer input inside its own bounds.

## Dashboard review

| Finding | Status | Cause, change, and verification |
| --- | --- | --- |
| Fonts | Resolved | `dashboard.py` built fonts on every draw. It retains four fonts until scaled sizes change. Draw and resize checks exercise font reuse. |
| Scaling | Resolved | `viewer.py` ignored the scale parameter. The dashboard uses viewer scale and clamps its panel to the viewport. The original scale test and native captures verify the layout. |
| Statistics refresh | Resolved | Drawing recalculated summaries. `dashboard.py` caches by revision and `viewer.py` invalidates on replacement, clock or explicit notification. Paused reuse and invalidation are tested. |
| Input isolation | Resolved | Events previously fell through to the map. `viewer.py` consumes dashboard input while preserving global window events. A regression checks map gestures, configuration, and simulation controls. |
| Hidden selection | Resolved | Hit-testing ignored visibility. `viewer.py` clears selection and gates picking with the visible-cell flag. The hide-and-inspect sequence is tested. |
| UTF-8 placeholder | Already correct | `dashboard.py` contained a valid em dash. `display_value(None)` and the native dashboard render exercise it. |
| Overlay priority | Resolved | Independent draw and event branches overlapped. `viewer.py` gives one modal interface priority and preserves nonmodal inspector state on transitions. Dashboard, microscope, and Escape transitions are tested. |
| Selection performance | Resolved | Picking allocated vectors and repeated geometry. `cell_projection.py` compares squared distances and resolves ties by cell ID. The benchmark compares linear picking with the existing spatial hash. |
| Maintainability | Resolved | Rendering and UI state were intertwined. Shared projection, inspector, genetic, and colour modules retain the original statistics API. All collaborator tests still pass. |
| Shortcut discovery | Resolved | The sidebar lists visibility, dashboard, colour, and animation controls. The microscope button shows `M`, the dashboard footer shows `D` and `Esc`, and the README lists the remaining commands. |
| Data semantics | Already correct | Retained totals and age/generation and living-only physiology were already implemented. The dashboard labels them explicitly. The six original statistics tests still exercise the definitions. |
| Contributor preservation | Resolved | The original statistics function, standalone dashboard entry point, tests, and history were retained. The branch diff leaves genome and simulation code outside this milestone. |

## Performance and boundaries

Run `scripts/benchmark_organisms.py` with the project virtual environment for native rendering and picking measurements. Benchmarks use isolated seeded populations. The viewport rasterizer crops the unscaled map before stretching it, so maximum zoom does not create a full enlarged map surface. Sprite caches bound allocation by level of detail. The preview uses inherited pigmentation even when the map is in a diagnostic colour mode.

### Native benchmark

Measurements ran on Windows with Python 3.13.5 and Pygame 2.6.1 at 1366 × 768. The table reports median organism-layer draw time across 12 warm frames per configuration and excludes terrain composition and the simulation step.

| Population | 1× baseline → final | 5× baseline → final | 16× final |
| ---: | ---: | ---: | ---: |
| 500 | 1.96 → 1.09 ms | 1.28 → 0.73 ms | 0.53 ms |
| 1,000 | 3.88 → 2.28 ms | 2.46 → 1.47 ms | 1.61 ms |
| 5,000 | 19.98 → 13.31 ms | 12.47 → 20.40 ms | 20.23 ms |
| 10,000 | 42.27 → 65.51 ms | 26.39 → 40.23 ms | 32.02 ms |

Full frames for the default 500-cell world had medians of 11.30 ms on terrain, 13.58 ms with the live preview, and 11.23 ms while running. The corresponding p95 values were 16.26, 18.13, and 15.14 ms. Full-frame baseline timings were not collected. Large populations and detailed zoom still incur frame costs above the 16.67 ms budget. The batch at 10,000 cells used about 1.53 MiB of transient traced Python memory at 1×. This excludes SDL surface buffers and retained caches. At 5× and 16×, fewer cells were visible and warm-frame traced allocations were below 1 KiB in the same run.

Picking at 1× ran in 0.20 ms for 500 cells and 9.59 ms for 10,000, compared with 0.47 and 10.73 ms at baseline. An experimental spatial-index lookup used roughly 4 µs and 27 µs, with build times of 0.66 and 35.52 ms. The viewer keeps shared linear picking for occasional clicks and avoids tracking a second population representation. A persistent index is worth revisiting if larger populations or frequent interactions become normal.

The 161-test suite includes all 151 baseline cases and all nine collaborator dashboard tests. Native smoke checks covered maximize, resize, fullscreen restoration, inspector-to-microscope transitions, dashboard return, and CLI launch. Offscreen captures verified 640 × 480, 1366 × 768, and 1920 × 1080. The three inspected founders were #408, #242, and #16, with pigment hues 0.140, 0.461, and 0.758.
