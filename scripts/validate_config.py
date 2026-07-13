"""Validate a YAML experiment configuration."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from sim2real_engine.config import ConfigError, load_config


def _enabled_outputs(config_path: Path) -> int:
    """Return a CLI exit code after validating the requested config."""
    try:
        config = load_config(config_path)
    except ConfigError as exc:
        print(f"Invalid config: {exc}", file=sys.stderr)
        return 1

    rendering = config.rendering
    enabled = [
        name
        for name, active in [
            ("rgb", rendering.rgb),
            ("depth", rendering.depth),
            ("instance_mask", rendering.instance_mask),
            ("semantic_mask", rendering.semantic_mask),
        ]
        if active
    ]
    print("Config is valid.")
    print(f"Experiment: {config.experiment_name}")
    print(f"Image count: {config.scene.num_images}")
    print(f"Resolution: {rendering.width}x{rendering.height}")
    print(f"Enabled outputs: {', '.join(enabled)}")
    return 0


def main() -> int:
    """Parse CLI arguments and validate the configuration."""
    parser = argparse.ArgumentParser(description="Validate a Sim2Real experiment config.")
    parser.add_argument("config", type=Path, help="Path to a YAML config file.")
    args = parser.parse_args()
    return _enabled_outputs(args.config)


if __name__ == "__main__":
    raise SystemExit(main())
