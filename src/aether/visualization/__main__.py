"""Launch the AETHER geography viewer."""

import argparse
from dataclasses import replace
from pathlib import Path

from aether.environment.config import WorldConfig
from aether.environment.presets import PRESETS, load_preset


def main() -> None:
    parser = argparse.ArgumentParser(description="Explore AETHER's procedural environment.")
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--config", type=Path, help="TOML world configuration file")
    source.add_argument("--preset", choices=PRESETS, help="Start from a bundled world preset")
    parser.add_argument("--seed", type=int, help="Override the initial world seed")
    args = parser.parse_args()

    try:
        if args.config:
            config = WorldConfig.from_toml(args.config)
        elif args.preset:
            config = load_preset(args.preset)
        else:
            config = WorldConfig()
        if args.seed is not None:
            config = replace(config, seed=args.seed)
    except (OSError, ValueError, TypeError) as error:
        parser.error(str(error))

    from .viewer import run

    run(config)


if __name__ == "__main__":
    main()
