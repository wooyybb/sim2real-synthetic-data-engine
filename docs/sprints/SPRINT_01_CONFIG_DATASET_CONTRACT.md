# Sprint 01 - Configuration and Dataset Contract

## Sprint

- Number: 01
- Name: Configuration and Dataset Contract
- Branch: `sprint/01-config-dataset-contract`
- Commit: See Git history for `feat: define config and dataset contracts`
- Pull Request: Not created; Sprint is being merged directly to `main` per updated project policy.
- Tag: `sprint-01-config-dataset-contract`

## Objective

Define a YAML-based experiment configuration schema and a standard dataset sample contract for future rendering, annotation export, dataset validation, and training modules.

## Included Scope

- Pydantic models for experiment configuration.
- YAML loader with custom user-facing errors.
- Pydantic models for one dataset sample, camera metadata, object annotations, and bounding boxes.
- Minimal YAML example.
- Dataset contract documentation and JSON example.
- Config validation CLI.
- Unit tests for config and dataset contract validation.
- Documentation updates reflecting implemented Sprint 01 scope.
- Sprint interview guide for explaining the work in Korean.

## Excluded Scope

- COCO export.
- YOLO export.
- Mask-to-bbox conversion.
- File existence validation for dataset paths.
- BlenderProc installation or execution.
- Domain Randomization implementation.
- Detector training.
- Diffusion model installation.
- Notebook-only workflows.
- Performance measurements.

## Acceptance Criteria

- Minimal YAML config loads successfully.
- Invalid configs return clear custom errors.
- `DatasetSample` serializes to a JSON-compatible dictionary.
- Invalid bounding boxes and matrices are rejected.
- Bounding boxes outside image bounds are rejected.
- Path existence is not checked by schema models.
- CLI returns exit code 0 for the normal minimal config.
- All new tests pass.
- Ruff passes.
- Documentation matches the implemented code.
- No heavy ML dependency is added.

## Dependency Decisions

### `PyYAML>=6.0`

- Reason: Parse YAML experiment files with a widely used maintained parser.
- Standard-library alternative: Use JSON via `json`, or write a limited YAML-like parser.
- Decision: YAML is already part of the project design, and using `PyYAML` is simpler and safer than ad hoc parsing.

### `pydantic>=2.0`

- Reason: Define explicit typed schemas, nested validation, and JSON-compatible serialization with `model_dump(mode="json")`.
- Standard-library alternative: Use `dataclasses` plus manual validation functions.
- Decision: The dataset and config contracts require repeated nested validation and clear error reporting. `pydantic>=2.0` keeps the implementation compact without adding ML/CV weight.

## Design Decisions

- Config validation is separated from YAML loading through `ProjectConfig` and `load_config`.
- Loader raises `ConfigError` for missing files, YAML syntax errors, non-mapping roots, and schema validation failures.
- Dataset path existence is not checked by `DatasetSample`; that belongs to a future Dataset Validator.
- Camera matrices validate shape and finite values only; physical calibration validity is future work.
- Bounding boxes use `xywh` pixel coordinates and are checked against sample image bounds.
- COCO/YOLO export fields are excluded from this Sprint.

## Changed Files

- `pyproject.toml`
- `src/sim2real_engine/config/__init__.py`
- `src/sim2real_engine/config/errors.py`
- `src/sim2real_engine/config/loader.py`
- `src/sim2real_engine/config/models.py`
- `src/sim2real_engine/dataset/__init__.py`
- `src/sim2real_engine/dataset/errors.py`
- `src/sim2real_engine/dataset/models.py`
- `configs/examples/minimal.yaml`
- `docs/contracts/dataset_sample.md`
- `docs/contracts/examples/dataset_sample.json`
- `scripts/validate_config.py`
- `tests/test_config_loader.py`
- `tests/test_dataset_models.py`
- `README.md`
- `docs/project_spec.md`
- `docs/architecture.md`
- `configs/README.md`
- `AGENTS.md`
- `docs/sprints/README.md`
- `docs/sprints/SPRINT_01_CONFIG_DATASET_CONTRACT.md`
- `docs/interview/README.md`
- `docs/interview/SPRINT_01_INTERVIEW_GUIDE.md`

## Commands Executed

```bash
git status
git branch --show-current
git log --oneline -5
git pull --ff-only origin main
git switch -c sprint/01-config-dataset-contract
python -m pip install -e ".[dev]"
python -m ruff check .
python -m pytest
python scripts/validate_config.py configs/examples/minimal.yaml
git diff --check
git status
git diff --stat
git diff
rg -n "C:\\Users\\user|C:\\Users|api[_-]?key\s*=|password\s*=|access[_-]?token\s*=|secret\s*=|BEGIN (RSA|OPENSSH|PRIVATE) KEY" -S .
```

## Actual Test Results

- Initial `python -m pip install -e ".[dev]"`: failed because sandboxed network access to PyPI was blocked.
- Retried `python -m pip install -e ".[dev]"` with approved network access: PASS.
- `python -m ruff check .`: PASS, `All checks passed!`
- `python -m pytest`: PASS, 24 tests passed in 0.25s on Python 3.11.9.
- `python scripts/validate_config.py configs/examples/minimal.yaml`: PASS.
  - `Config is valid.`
  - `Experiment: minimal_config_contract`
  - `Image count: 10`
  - `Resolution: 640x640`
  - `Enabled outputs: rgb, depth, instance_mask`
- `git diff --check`: PASS, with line-ending normalization warnings for edited text files.
- Secret and real absolute path scan: PASS, no matches.
- Final verification after policy and interview documentation updates is recorded in Git history for `feat: complete Sprint 01 config and dataset contracts`.

## Failures and Fixes

- `git pull --ff-only origin main` first failed because `.git/FETCH_HEAD` could not be opened in the sandbox. Retried with approved Git write/network access and it was already up to date.
- `python -m pip install -e ".[dev]"` first failed because sandboxed network access to PyPI was blocked. Retried with approved network access and it passed.
- `python -m ruff check .` first failed on import ordering in `src/sim2real_engine/dataset/models.py`. Fixed with Ruff import organization.
- `python -m pytest` first failed because Windows serialized `Path` values with backslashes. Fixed the test to normalize the dumped path before asserting.
- `git diff --check` first failed on trailing Markdown whitespace. Removed trailing spaces.

## Completed Items

- YAML config models and loader implemented.
- Dataset sample contract models implemented.
- Minimal config example added.
- Dataset contract documentation and JSON example added.
- Config validation CLI added.
- Config and dataset tests added.
- README, project spec, architecture, config docs, AGENTS, and Sprint docs updated.
- Sprint 01 Interview Guide added.
- Acceptance criteria verified.

## Incomplete Items

- Sprint 01 tag must be pushed after merge to `main`.

## Known Limitations

- Dataset validation does not check file existence.
- Mask polygon and RLE are not implemented.
- COCO and YOLO exporters are not implemented.
- BlenderProc integration is not implemented.
- Domain Randomization settings are schema-only and do not execute transformations.

## Recommended Next Sprint

Sprint 02 should implement dataset validation for file existence, image-annotation consistency, and split integrity.
