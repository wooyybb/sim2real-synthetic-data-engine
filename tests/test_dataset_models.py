"""Tests for dataset contract models."""

from pathlib import Path

import pytest
from pydantic import ValidationError

from sim2real_engine.dataset import BoundingBox, DatasetSample


def valid_camera() -> dict:
    """Return valid camera metadata."""
    return {
        "intrinsic": [
            [500.0, 0.0, 320.0],
            [0.0, 500.0, 320.0],
            [0.0, 0.0, 1.0],
        ],
        "extrinsic": [
            [1.0, 0.0, 0.0, 0.0],
            [0.0, 1.0, 0.0, 0.0],
            [0.0, 0.0, 1.0, 1.0],
            [0.0, 0.0, 0.0, 1.0],
        ],
    }


def valid_object(**overrides):
    """Return a valid object annotation."""
    data = {
        "object_id": 0,
        "class_id": 0,
        "class_name": "cube",
        "bbox": {"x": 10.0, "y": 20.0, "width": 30.0, "height": 40.0},
        "visibility": 0.9,
        "pose": None,
    }
    data.update(overrides)
    return data


def valid_sample(**overrides):
    """Return a valid dataset sample payload."""
    data = {
        "sample_id": "sample_000001",
        "width": 640,
        "height": 640,
        "rgb_path": "missing/rgb.png",
        "depth_path": "missing/depth.exr",
        "instance_mask_path": "missing/instance.png",
        "semantic_mask_path": None,
        "camera": valid_camera(),
        "objects": [valid_object()],
    }
    data.update(overrides)
    return data


def test_valid_dataset_sample_serializes_to_json_compatible_dict():
    """Create and serialize a valid dataset sample."""
    sample = DatasetSample.model_validate(valid_sample())

    dumped = sample.model_dump(mode="json")

    assert dumped["sample_id"] == "sample_000001"
    assert Path(dumped["rgb_path"]).as_posix() == "missing/rgb.png"


def test_negative_bbox_coordinate_is_rejected():
    """Reject negative bbox coordinates."""
    with pytest.raises(ValidationError):
        BoundingBox(x=-1.0, y=0.0, width=1.0, height=1.0)


def test_zero_bbox_width_or_height_is_rejected():
    """Reject zero bbox dimensions."""
    with pytest.raises(ValidationError):
        BoundingBox(x=0.0, y=0.0, width=0.0, height=1.0)


def test_bbox_outside_image_bounds_is_rejected():
    """Reject bboxes that exceed image dimensions."""
    payload = valid_sample(objects=[valid_object(bbox={"x": 620, "y": 10, "width": 30, "height": 30})])

    with pytest.raises(ValidationError, match="image bounds"):
        DatasetSample.model_validate(payload)


def test_invalid_intrinsic_shape_is_rejected():
    """Reject non-3x3 intrinsic matrices."""
    camera = valid_camera()
    camera["intrinsic"] = [[1.0, 0.0], [0.0, 1.0]]

    with pytest.raises(ValidationError, match="intrinsic"):
        DatasetSample.model_validate(valid_sample(camera=camera))


def test_invalid_extrinsic_shape_is_rejected():
    """Reject non-4x4 extrinsic matrices."""
    camera = valid_camera()
    camera["extrinsic"] = [[1.0, 0.0], [0.0, 1.0]]

    with pytest.raises(ValidationError, match="extrinsic"):
        DatasetSample.model_validate(valid_sample(camera=camera))


def test_nan_or_infinity_matrix_is_rejected():
    """Reject non-finite matrix values."""
    camera = valid_camera()
    camera["intrinsic"][0][0] = float("nan")

    with pytest.raises(ValidationError, match="finite"):
        DatasetSample.model_validate(valid_sample(camera=camera))


def test_visibility_out_of_range_is_rejected():
    """Reject visibility values outside [0, 1]."""
    with pytest.raises(ValidationError):
        DatasetSample.model_validate(valid_sample(objects=[valid_object(visibility=1.5)]))


def test_duplicate_object_id_is_rejected():
    """Reject duplicate object IDs in one sample."""
    objects = [valid_object(object_id=0), valid_object(object_id=0, class_id=1, class_name="sphere")]

    with pytest.raises(ValidationError, match="unique"):
        DatasetSample.model_validate(valid_sample(objects=objects))


def test_empty_objects_are_allowed():
    """Allow images without visible objects."""
    sample = DatasetSample.model_validate(valid_sample(objects=[]))

    assert sample.objects == []


def test_paths_do_not_need_to_exist(tmp_path: Path):
    """Do not check filesystem existence during schema validation."""
    missing_path = tmp_path / "does_not_exist.png"

    sample = DatasetSample.model_validate(valid_sample(rgb_path=missing_path))

    assert sample.rgb_path == missing_path
