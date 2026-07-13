"""Pydantic models for experiment configuration."""

from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


class SceneConfig(BaseModel):
    """Scene and asset settings for synthetic data generation.

    Args:
        profile: Named scene profile to use.
        num_images: Number of synthetic images requested.
        class_names: Object class names used by the experiment.
        asset_dir: Relative or environment-provided asset directory.

    Raises:
        pydantic.ValidationError: If values violate schema constraints.
    """

    model_config = ConfigDict(extra="forbid")

    profile: str
    num_images: int = Field(gt=0)
    class_names: list[str] = Field(min_length=1)
    asset_dir: Path

    @field_validator("profile")
    @classmethod
    def profile_must_not_be_empty(cls, value: str) -> str:
        """Reject empty scene profile names."""
        if not value.strip():
            raise ValueError("profile must not be empty")
        return value

    @field_validator("class_names")
    @classmethod
    def class_names_must_be_unique(cls, value: list[str]) -> list[str]:
        """Reject empty or duplicate class names."""
        normalized = [name.strip() for name in value]
        if any(not name for name in normalized):
            raise ValueError("class_names must not contain empty names")
        if len(set(normalized)) != len(normalized):
            raise ValueError("class_names must not contain duplicates")
        return value


class RenderingConfig(BaseModel):
    """Rendering output settings.

    Args:
        width: Rendered image width in pixels.
        height: Rendered image height in pixels.
        rgb: Whether RGB output is enabled.
        depth: Whether depth output is enabled.
        instance_mask: Whether instance mask output is enabled.
        semantic_mask: Whether semantic mask output is enabled.

    Raises:
        pydantic.ValidationError: If resolution or output flags are invalid.
    """

    model_config = ConfigDict(extra="forbid")

    width: int = Field(gt=0)
    height: int = Field(gt=0)
    rgb: bool
    depth: bool
    instance_mask: bool
    semantic_mask: bool

    @model_validator(mode="after")
    def at_least_one_output_enabled(self) -> "RenderingConfig":
        """Require at least one rendering product."""
        if not any([self.rgb, self.depth, self.instance_mask, self.semantic_mask]):
            raise ValueError("at least one rendering output must be enabled")
        return self


class RandomizationConfig(BaseModel):
    """Domain randomization switches for future generation modules.

    Args:
        enabled: Master switch for randomization.
        background: Background randomization flag.
        lighting: Lighting randomization flag.
        material: Material randomization flag.
        camera: Camera randomization flag.
        sensor_noise: Sensor noise randomization flag.

    Raises:
        pydantic.ValidationError: If unknown fields are supplied.
    """

    model_config = ConfigDict(extra="forbid")

    enabled: bool
    background: bool
    lighting: bool
    material: bool
    camera: bool
    sensor_noise: bool


class ProjectConfig(BaseModel):
    """Top-level experiment configuration.

    Args:
        experiment_name: Human-readable experiment identifier.
        seed: Non-negative random seed.
        output_dir: Directory where generated artifacts should be written later.
        device: Execution device selector.
        scene: Scene settings.
        rendering: Rendering output settings.
        randomization: Domain randomization settings.

    Raises:
        pydantic.ValidationError: If values violate schema constraints.
    """

    model_config = ConfigDict(extra="forbid")

    experiment_name: str
    seed: int = Field(ge=0)
    output_dir: Path
    device: Literal["auto", "cpu", "cuda"]
    scene: SceneConfig
    rendering: RenderingConfig
    randomization: RandomizationConfig

    @field_validator("experiment_name")
    @classmethod
    def experiment_name_must_not_be_empty(cls, value: str) -> str:
        """Reject empty experiment names."""
        if not value.strip():
            raise ValueError("experiment_name must not be empty")
        return value
