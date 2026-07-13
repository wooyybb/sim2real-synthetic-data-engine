"""Tests for YAML configuration loading."""

from pathlib import Path

import pytest

from sim2real_engine.config import ConfigError, ProjectConfig, load_config


def write_config(tmp_path: Path, content: str) -> Path:
    """Write a temporary YAML config and return its path."""
    path = tmp_path / "config.yaml"
    path.write_text(content, encoding="utf-8")
    return path


def minimal_yaml(replacements: dict[str, str] | None = None) -> str:
    """Return a valid minimal YAML string with optional raw replacements."""
    config = """
experiment_name: minimal_config_contract
seed: 42
output_dir: outputs/minimal
device: auto
scene:
  profile: tabletop_three_objects
  num_images: 10
  class_names:
    - cube
    - sphere
    - cylinder
  asset_dir: assets/objects
rendering:
  width: 640
  height: 640
  rgb: true
  depth: true
  instance_mask: true
  semantic_mask: false
randomization:
  enabled: false
  background: false
  lighting: false
  material: false
  camera: false
  sensor_noise: false
""".strip()
    for old, new in (replacements or {}).items():
        config = config.replace(old, new)
    return config


def test_load_valid_yaml(tmp_path: Path):
    """Load a valid YAML config."""
    path = write_config(tmp_path, minimal_yaml())

    config = load_config(path)

    assert isinstance(config, ProjectConfig)
    assert config.scene.num_images == 10
    assert config.rendering.width == 640


def test_missing_file(tmp_path: Path):
    """Raise a custom error for a missing file."""
    with pytest.raises(ConfigError, match="not found"):
        load_config(tmp_path / "missing.yaml")


def test_invalid_yaml(tmp_path: Path):
    """Raise a custom error for invalid YAML syntax."""
    path = write_config(tmp_path, "experiment_name: [broken")

    with pytest.raises(ConfigError, match="Invalid YAML"):
        load_config(path)


def test_top_level_list_is_rejected(tmp_path: Path):
    """Reject non-mapping YAML roots."""
    path = write_config(tmp_path, "- one\n- two")

    with pytest.raises(ConfigError, match="root must be a mapping"):
        load_config(path)


def test_negative_seed_is_rejected(tmp_path: Path):
    """Reject negative random seeds."""
    path = write_config(tmp_path, minimal_yaml({"seed: 42": "seed: -1"}))

    with pytest.raises(ConfigError, match="seed"):
        load_config(path)


def test_zero_images_is_rejected(tmp_path: Path):
    """Reject non-positive image counts."""
    path = write_config(tmp_path, minimal_yaml({"num_images: 10": "num_images: 0"}))

    with pytest.raises(ConfigError, match="num_images"):
        load_config(path)


def test_duplicate_class_names_are_rejected(tmp_path: Path):
    """Reject duplicate class names."""
    path = write_config(tmp_path, minimal_yaml({"    - cylinder": "    - cube"}))

    with pytest.raises(ConfigError, match="duplicates"):
        load_config(path)


def test_invalid_resolution_is_rejected(tmp_path: Path):
    """Reject non-positive image resolution."""
    path = write_config(tmp_path, minimal_yaml({"  width: 640": "  width: 0"}))

    with pytest.raises(ConfigError, match="width"):
        load_config(path)


def test_unsupported_device_is_rejected(tmp_path: Path):
    """Reject unsupported devices."""
    path = write_config(tmp_path, minimal_yaml({"device: auto": "device: tpu"}))

    with pytest.raises(ConfigError, match="device"):
        load_config(path)


def test_all_rendering_outputs_disabled_is_rejected(tmp_path: Path):
    """Require at least one rendering output."""
    path = write_config(
        tmp_path,
        minimal_yaml(
            {
                "  rgb: true": "  rgb: false",
                "  depth: true": "  depth: false",
                "  instance_mask: true": "  instance_mask: false",
            }
        ),
    )

    with pytest.raises(ConfigError, match="at least one rendering output"):
        load_config(path)
