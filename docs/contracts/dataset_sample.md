# Dataset Sample Contract

This document describes the standard schema for one synthetic dataset sample. It is the internal contract that future BlenderProc rendering, annotation export, dataset validation, and training modules can share.

## Coordinate System

- Image coordinates are pixel-based.
- The origin is the top-left image corner.
- `x` increases to the right.
- `y` increases downward.
- Bounding boxes use `xywh`: left `x`, top `y`, `width`, and `height`.
- Bounding boxes must stay within `[0, image_width]` and `[0, image_height]`.

## Fields

### `sample_id`

Non-empty string identifier for one sample.

### `width`, `height`

Positive image dimensions in pixels.

### Paths

- `rgb_path`: RGB image path.
- `depth_path`: optional depth image path.
- `instance_mask_path`: optional instance mask path.
- `semantic_mask_path`: optional semantic mask path.

The schema intentionally does not check whether these paths exist. File existence is a dataset integrity concern and will be handled by a future Dataset Validator so metadata can be created before files are moved, synced, or generated in another environment.

### `camera`

Camera metadata contains:

- `intrinsic`: 3x3 matrix with finite numeric values.
- `extrinsic`: 4x4 matrix with finite numeric values.

This Sprint validates matrix shape and finite values only. Physical camera validity is future work.

### `objects`

List of object annotations. Empty lists are valid for images with no visible objects.

Each object contains:

- `object_id`: non-negative integer, unique within one sample.
- `class_id`: non-negative integer.
- `class_name`: non-empty string.
- `bbox`: `xywh` bounding box.
- `visibility`: float from 0 to 1.
- `pose`: optional 4x4 matrix.

Mask polygon and RLE fields are not implemented in this Sprint.

## Future Connections

- BlenderProc rendering will populate camera matrices, paths, object poses, and initial bounding boxes.
- COCO and YOLO exporters will read this internal contract and convert it to external dataset formats.
- Dataset validation will check file existence, split integrity, and image-annotation consistency.
