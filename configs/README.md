# configs/

## 목적

모든 실험 설정을 YAML 형식으로 관리하는 디렉터리입니다. Sprint 01에서는 공통 configuration schema와 최소 예시 파일만 구현했습니다.

## 현재 구조

```
configs/
├── README.md
└── examples/
    └── minimal.yaml
```

## 공개 인터페이스

```python
from sim2real_engine.config import load_config

config = load_config("configs/examples/minimal.yaml")
```

CLI 검증:

```bash
python scripts/validate_config.py configs/examples/minimal.yaml
```

## 현재 schema

### Top-level

- `experiment_name`: 비어 있지 않은 실험명
- `seed`: 0 이상의 정수
- `output_dir`: 출력 디렉터리 경로
- `device`: `auto`, `cpu`, `cuda` 중 하나
- `scene`: scene 설정
- `rendering`: 출력 렌더링 설정
- `randomization`: Domain Randomization switch 설정

### `scene`

- `profile`: 비어 있지 않은 scene profile 이름
- `num_images`: 1 이상의 이미지 수
- `class_names`: 중복 없는 class name 목록
- `asset_dir`: asset 디렉터리 경로

### `rendering`

- `width`, `height`: 양수 image resolution
- `rgb`, `depth`, `instance_mask`, `semantic_mask`: 출력 활성화 여부
- 최소 하나 이상의 출력이 활성화되어야 함

### `randomization`

- `enabled`
- `background`
- `lighting`
- `material`
- `camera`
- `sensor_noise`

이번 Sprint에서는 randomization 설정을 검증만 하며 실제 변환은 구현하지 않았습니다.

## Git 추적 원칙

- ✅ 모든 공개 설정 YAML은 Git에 추적
- ✅ 설명용 예시 설정 포함
- 🚫 민감정보(token, 개인 경로)는 포함 금지
- 🚫 생성된 메타데이터는 포함 금지

---

**Last Updated**: 2026-07-13
