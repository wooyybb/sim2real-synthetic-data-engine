# Sprint 00 - Repository Bootstrap

## Sprint

- Number: 00
- Name: Repository Bootstrap
- Branch: `sprint/00-bootstrap`
- Commit: See Git history for `chore: bootstrap sim2real project repository`
- Pull Request: Pending
- Tag: Pending

## Objective

Preserve the current Sim2Real project bootstrap as a reviewed repository baseline with documented scope, verification commands, and Sprint tracking.

## Included Scope

- Review the existing bootstrap files.
- Add Sprint preservation rules to `AGENTS.md`.
- Create Sprint documentation under `docs/sprints/`.
- Keep the project in Bootstrap / Planning status.
- Verify linting and smoke tests without adding ML, CV, rendering, or training dependencies.

## Excluded Scope

- Dataset contract implementation.
- COCO or YOLO conversion implementation.
- BlenderProc code.
- Domain Randomization implementation.
- YOLO training implementation.
- Diffusion implementation.
- New experiment configs.
- Performance claims or experimental results.
- Merge to `main`.

## Changed Files

- `AGENTS.md`
- `.github/workflows/ci.yml`
- `README.md`
- `docs/sprints/README.md`
- `docs/sprints/SPRINT_00_BOOTSTRAP.md`

## Design Decisions

- Sprint work is preserved in `docs/sprints/` because GitHub commits, Pull Requests, Sprint reports, and tags are the source of truth.
- Sprint 00 stays limited to repository bootstrap documentation and validation.
- Heavy ML dependencies remain excluded from `pyproject.toml`.
- Generated data, model weights, checkpoints, outputs, and temporary files remain excluded through `.gitignore`.

## Python Version and Tools

- Python requirement: `>=3.10`
- Package layout: `src`
- Development dependencies: `pytest`, `ruff`
- CI Python versions: 3.10, 3.11

## Verification Commands

The following commands were executed during Sprint 00 review:

```bash
git status
git branch --show-current
git diff --stat
git diff
git remote -v
rg -n "C:\\Users\\user|C:\\Users|api[_-]?key\s*=|password\s*=|access[_-]?token\s*=|secret\s*=|BEGIN (RSA|OPENSSH|PRIVATE) KEY" -S .
python -m pip install -e ".[dev]"
python -m ruff check .
python -m pytest
git diff --check
git status --ignored --short
```

## Actual Results

- Initial `python -m pip install -e ".[dev]"`: Failed because sandboxed network access to PyPI was blocked.
- Retried `python -m pip install -e ".[dev]"` with approved network access: PASS.
- `python -m ruff check .`: PASS, `All checks passed!`
- `python -m pytest`: PASS, 3 tests passed in 0.02s on Python 3.11.9.
- `git diff --check`: PASS, with CRLF-to-LF normalization warnings for edited text files.
- Secret and real absolute path scan: PASS, no matches.
- Ignored generated files observed: `.pytest_cache/`, `.ruff_cache/`, `.venv/`, `outputs/`, `__pycache__/`, and `src/sim2real_synthetic_data_engine.egg-info/`.

## Failed Verification and Fixes

- `python -m pip install -e ".[dev]"` failed on the first attempt because the sandbox blocked PyPI network access.
- The same command succeeded after approved network access was granted.

## Completed Items

- Existing README, `pyproject.toml`, `.gitignore`, CI, and smoke tests reviewed.
- Sprint policy added to `AGENTS.md`.
- Sprint documentation structure added.
- README repository tree updated for Sprint docs.
- CI push branch updated from the previous bootstrap branch name to `sprint/00-bootstrap`.

## Incomplete Items

- Pull Request is pending.
- Sprint tag is pending.

## Known Limitations

- Project remains in Bootstrap / Planning status.
- Rendering, dataset generation, training, adaptation, and evaluation modules are not implemented.
- No performance metrics have been measured.

## Recommended Next Sprint

Sprint 01 should define the dataset and annotation contract before implementation.
