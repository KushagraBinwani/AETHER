"""Launch the AETHER geography viewer."""

import argparse
from dataclasses import replace
from pathlib import Path

from aether.environment.config import WorldConfig


def main() -> None:
    parser = argparse.ArgumentParser(description="Explore AETHER's procedural geography and hydrology.")
    parser.add_argument("--config", type=Path, help="TOML file with [world] and optional [hydrology] settings")
    parser.add_argument("--seed", type=int, help="Override the initial world seed")
    args = parser.parse_args()

    try:
        config = WorldConfig.from_toml(args.config) if args.config else WorldConfig()
        if args.seed is not None:
            config = replace(config, seed=args.seed)
    except (OSError, ValueError, TypeError) as error:
        parser.error(str(error))

    from .viewer import run

    run(config)


if __name__ == "__main__":
    main()
