"""YAML configuration loader."""

from pathlib import Path
from typing import Any

import yaml
from pydantic import ValidationError

from sim2real_engine.config.errors import ConfigError
from sim2real_engine.config.models import ProjectConfig


def load_config(path: str | Path) -> ProjectConfig:
    """Load and validate a YAML experiment configuration.

    Args:
        path: YAML file path to read.

    Returns:
        Validated project configuration.

    Raises:
        ConfigError: If the file is missing, YAML is invalid, the root value is
            not a mapping, or schema validation fails.
    """
    config_path = Path(path)
    if not config_path.exists():
        raise ConfigError(f"Configuration file not found: {config_path}")

    try:
        with config_path.open("r", encoding="utf-8") as file:
            raw_config: Any = yaml.safe_load(file)
    except yaml.YAMLError as exc:
        raise ConfigError(f"Invalid YAML syntax in {config_path}") from exc

    if not isinstance(raw_config, dict):
        raise ConfigError("Configuration root must be a mapping")

    try:
        return ProjectConfig.model_validate(raw_config)
    except ValidationError as exc:
        errors = "; ".join(
            f"{'.'.join(str(part) for part in error['loc'])}: {error['msg']}"
            for error in exc.errors()
        )
        raise ConfigError(f"Configuration validation failed: {errors}") from exc
