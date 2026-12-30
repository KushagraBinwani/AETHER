"""Measure native map drawing and picking with seeded, isolated populations."""

from random import Random
from statistics import median
from time import perf_counter
import tracemalloc

import pygame

from aether.environment.config import WorldConfig
from aether.environment.spatial_index import SpatialIndex
from aether.organisms.cell import ProtoCell
from aether.organisms.genome import generate_founder_genomes
from aether.visualization.palette import ViewMode
from aether.visualization.viewer import Viewer


def benchmark(viewer: Viewer, count: int) -> None:
    rng = Random(41)
    viewer.cells = [ProtoCell(i, 0, rng.random() * 512, rng.random() * 512, genome=genome)
                    for i, genome in enumerate(generate_founder_genomes(41, count), 1)]
    cells = {cell.cell_id: cell for cell in viewer.cells}
    spatial = SpatialIndex(viewer.space, 8)
    start = perf_counter()
    spatial.rebuild((cell.cell_id, *cell.position) for cell in viewer.cells)
    build_ms = (perf_counter() - start) * 1000
    for zoom in (1, 5, 16):
        viewer.zoom = zoom
        rect = viewer.map_rect()
        projection = viewer.cell_projection(rect)
        viewer.screen.set_clip(viewer.map_area)
        viewer.draw_cells(rect)
        durations = []
        for _ in range(12):
            start = perf_counter()
            viewer.draw_cells(rect)
            durations.append((perf_counter() - start) * 1000)
        tracemalloc.start()
        viewer.draw_cells(rect)
        _, peak = tracemalloc.get_traced_memory()
        tracemalloc.stop()

        point = viewer.map_area.center
        x = (point[0] - rect.x) / projection.sx
        y = (point[1] - rect.y) / projection.sy
        radius = (projection.minimum + 3) / projection.scale

        def indexed_pick():
            return projection.pick((cells[i] for i in spatial.query_radius(x, y, radius)), point)

        assert indexed_pick() is projection.pick(viewer.cells, point)
        elapsed = []
        for pick in (lambda: viewer.select_cell(point), indexed_pick):
            start = perf_counter()
            for _ in range(60):
                pick()
            elapsed.append((perf_counter() - start) * 1e6 / 60)
        print(f"{count},{zoom},{median(durations):.3f},{peak},{elapsed[0]:.2f},{elapsed[1]:.2f},{build_ms:.2f}")
    viewer.screen.set_clip(None)


def benchmark_viewer(screen: pygame.Surface) -> None:
    viewer = Viewer(screen, WorldConfig())
    viewer.draw()
    first = viewer.cells[0]
    for name in ("terrain", "preview", "running"):
        if name == "preview":
            viewer.selected_cell = first
        if name == "running":
            viewer.selected_cell = None
            viewer.environment.paused = False
        durations = []
        for _ in range(120):
            start = perf_counter()
            viewer.advance(1 / 60)
            viewer.draw()
            durations.append((perf_counter() - start) * 1000)
        durations.sort()
        print(f"{name}: median {median(durations):.2f} ms, p95 {durations[113]:.2f} ms")


if __name__ == "__main__":
    pygame.display.init()
    pygame.font.init()
    try:
        window = pygame.display.set_mode((1366, 768))
        small_world = Viewer(window, WorldConfig(width=96, height=72))
        small_world.set_mode(ViewMode.TERRAIN)
        print("population,zoom,draw_ms,python_peak_bytes,linear_pick_us,indexed_pick_us,index_build_ms")
        for count in (500, 1000, 5000, 10000):
            benchmark(small_world, count)
        benchmark_viewer(window)
    finally:
        pygame.quit()
