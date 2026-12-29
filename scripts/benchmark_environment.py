"""Measure headless generation and fixed-step environment updates."""

import argparse
from dataclasses import replace
from statistics import median
from time import perf_counter

from aether.environment.config import WorldConfig
from aether.environment.presets import PRESETS, load_preset
from aether.environment.simulation import Environment
from aether.environment.world import generate_world


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--preset", choices=PRESETS)
    parser.add_argument("--width", type=int, default=512)
    parser.add_argument("--height", type=int, default=512)
    parser.add_argument("--seeds", type=int, nargs="+", default=[17, 42, 73])
    parser.add_argument("--ticks", type=int, default=32)
    args = parser.parse_args()
    if args.ticks < 1:
        parser.error("--ticks must be at least 1")

    base = load_preset(args.preset) if args.preset else WorldConfig()
    generation_times, tick_times = [], []
    for seed in args.seeds:
        config = replace(base, width=args.width, height=args.height, seed=seed)
        start = perf_counter()
        world = generate_world(config)
        simulation = Environment(world, config)
        generation = perf_counter() - start
        generation_times.append(generation)
        start = perf_counter()
        for _ in range(args.ticks):
            simulation.step()
        tick = 1000 * (perf_counter() - start) / args.ticks
        tick_times.append(tick)
        river_length = world.hydrology.river.sum() / (config.width * config.height) ** 0.5
        print(f"Seed {seed:>5}  {generation:.3f} s generation  {tick:.2f} ms/tick  "
              f"{world.hydrology.ocean.mean():.1%} ocean  {river_length:.2f} channel length index")

    print(f"{args.width}x{args.height} median: {median(generation_times):.3f} s generation, "
          f"{median(tick_times):.2f} ms/tick")


if __name__ == "__main__":
    main()
