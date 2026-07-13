"""Dataset sample contract models."""

from math import isfinite
from pathlib import Path

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

Matrix = list[list[float]]


def _validate_matrix(value: Matrix, rows: int, cols: int, name: str) -> Matrix:
    """Validate matrix shape and finite numeric values."""
    if len(value) != rows:
        raise ValueError(f"{name} must be {rows}x{cols}")
    for row in value:
        if len(row) != cols:
            raise ValueError(f"{name} must be {rows}x{cols}")
        for item in row:
            if not isfinite(item):
                raise ValueError(f"{name} values must be finite")
    return value


class BoundingBox(BaseModel):
    """Axis-aligned bounding box in xywh pixel coordinates.

    Args:
        x: Left coordinate in pixels.
        y: Top coordinate in pixels.
        width: Box width in pixels.
        height: Box height in pixels.

    Raises:
        pydantic.ValidationError: If coordinates or dimensions are invalid.
    """

    model_config = ConfigDict(extra="forbid")

    x: float = Field(ge=0)
    y: float = Field(ge=0)
    width: float = Field(gt=0)
    height: float = Field(gt=0)

    def fits_within(self, image_width: int, image_height: int) -> bool:
        """Return whether this box stays inside an image of the given size."""
        return self.x + self.width <= image_width and self.y + self.height <= image_height


class CameraMetadata(BaseModel):
    """Camera calibration metadata for one synthetic sample.

    Args:
        intrinsic: 3x3 camera intrinsic matrix.
        extrinsic: 4x4 camera extrinsic matrix.

    Raises:
        pydantic.ValidationError: If matrix shapes or values are invalid.
    """

    model_config = ConfigDict(extra="forbid")

    intrinsic: Matrix
    extrinsic: Matrix

    @field_validator("intrinsic")
    @classmethod
    def intrinsic_must_be_3x3(cls, value: Matrix) -> Matrix:
        """Validate intrinsic matrix shape and finite values."""
        return _validate_matrix(value, 3, 3, "intrinsic")

    @field_validator("extrinsic")
    @classmethod
    def extrinsic_must_be_4x4(cls, value: Matrix) -> Matrix:
        """Validate extrinsic matrix shape and finite values."""
        return _validate_matrix(value, 4, 4, "extrinsic")


class ObjectAnnotation(BaseModel):
    """Object-level annotation inside a dataset sample.

    Args:
        object_id: Non-negative object identifier within the sample.
        class_id: Non-negative class identifier.
        class_name: Non-empty class name.
        bbox: Object bounding box.
        visibility: Visible fraction in the inclusive range [0, 1].
        pose: Optional 4x4 object pose matrix.

    Raises:
        pydantic.ValidationError: If IDs, names, visibility, or pose are invalid.
    """

    model_config = ConfigDict(extra="forbid")

    object_id: int = Field(ge=0)
    class_id: int = Field(ge=0)
    class_name: str
    bbox: BoundingBox
    visibility: float = Field(ge=0, le=1)
    pose: Matrix | None = None

    @field_validator("class_name")
    @classmethod
    def class_name_must_not_be_empty(cls, value: str) -> str:
        """Reject empty object class names."""
        if not value.strip():
            raise ValueError("class_name must not be empty")
        return value

    @field_validator("pose")
    @classmethod
    def pose_must_be_4x4(cls, value: Matrix | None) -> Matrix | None:
        """Validate optional pose matrix shape and finite values."""
        if value is None:
            return value
        return _validate_matrix(value, 4, 4, "pose")


class DatasetSample(BaseModel):
    """Standard contract for one synthetic dataset sample.

    Args:
        sample_id: Non-empty sample identifier.
        width: Image width in pixels.
        height: Image height in pixels.
        rgb_path: RGB image path. Existence is not checked here.
        depth_path: Optional depth image path.
        instance_mask_path: Optional instance mask path.
        semantic_mask_path: Optional semantic mask path.
        camera: Camera metadata.
        objects: Object annotations. Empty lists are allowed.

    Raises:
        pydantic.ValidationError: If dimensions, object IDs, or bbox bounds are invalid.
    """

    model_config = ConfigDict(extra="forbid")

    sample_id: str
    width: int = Field(gt=0)
    height: int = Field(gt=0)
    rgb_path: Path
    depth_path: Path | None = None
    instance_mask_path: Path | None = None
    semantic_mask_path: Path | None = None
    camera: CameraMetadata
    objects: list[ObjectAnnotation]

    @field_validator("sample_id")
    @classmethod
    def sample_id_must_not_be_empty(cls, value: str) -> str:
        """Reject empty sample IDs."""
        if not value.strip():
            raise ValueError("sample_id must not be empty")
        return value

    @model_validator(mode="after")
    def validate_objects(self) -> "DatasetSample":
        """Validate per-sample object ID uniqueness and bbox bounds."""
        object_ids = [item.object_id for item in self.objects]
        if len(set(object_ids)) != len(object_ids):
            raise ValueError("object_id values must be unique within a sample")

        for item in self.objects:
            if not item.bbox.fits_within(self.width, self.height):
                raise ValueError("bbox must not exceed image bounds")
        return self
