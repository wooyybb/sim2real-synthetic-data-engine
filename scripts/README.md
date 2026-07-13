# scripts/

## 목적

프로젝트 실행에 필요한 모든 스크립트 및 CLI 도구를 저장하는 디렉터리입니다.

## 향후 스크립트 예시

```
scripts/
├── run_experiment.py            # 전체 파이프라인 실행
├── render.py                    # BlenderProc 래퍼
├── augment.py                   # Domain Randomization 적용
├── adapt.py                     # Diffusion Appearance Adaptation
├── train.py                     # YOLOv8 학습
├── evaluate.py                  # 모델 평가
├── generate_report.py           # 최종 보고서 생성
├── plot_metrics.py              # 성능 시각화
├── split_dataset.py             # Train/Val/Test 분할
├── download_data.sh             # 데이터 다운로드 (선택)
└── validate_data.py             # 데이터 검증
```

## 사용 원칙

1. **패키지 모듈`과의 통합**
   - 모든 스크립트는 `sim2real_engine` 모듈을 import
   - 실제 로직은 `src/sim2real_engine/`에 구현
   - 스크립트는 CLI wrapper 역할

2. **Configuration 기반**
   - 모든 스크립트는 `--config` 옵션으로 YAML 파일 받음
   - 하드코딩된 경로나 파라미터 없음

3. **로깅**
   - 모든 스크립트는 표준 Python `logging` 모듈 사용
   - 실행 시작, 진행 상황, 결과를 로그로 기록

4. **Error Handling**
   - 입력 검증 (config 파일 존재, 경로 유효 등)
   - 실패했을 때 명확한 오류 메시지 제공
   - 적절한 exit code 반환 (0 = 성공, 1 = 실패)

## 스크립트 템플릿 (Python)

```python
#!/usr/bin/env python3
"""Scripts module docstring."""

import argparse
import logging
import sys
from pathlib import Path

logger = logging.getLogger(__name__)


def main():
    parser = argparse.ArgumentParser(
        description="Script description"
    )
    parser.add_argument(
        "--config",
        type=str,
        required=True,
        help="Path to YAML config file"
    )
    parser.add_argument(
        "--output_dir",
        type=str,
        default="./outputs",
        help="Output directory"
    )
    
    args = parser.parse_args()
    
    # Logging setup
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    )
    
    try:
        logger.info(f"Running with config: {args.config}")
        # Actual logic here
        logger.info("Success!")
        return 0
    except Exception as e:
        logger.error(f"Error: {e}", exc_info=True)
        return 1


if __name__ == "__main__":
    sys.exit(main())
```

## Running Scripts

### 로컬 (RTX 2070 SUPER)

```bash
# 렌더링
python scripts/render.py \
  --config configs/rendering_config.yaml \
  --output_dir outputs/experiment_01

# 증강
python scripts/augment.py \
  --input outputs/experiment_01 \
  --config configs/experiment_02_with_dr.yaml

# 학습
python scripts/train.py \
  --dataset outputs/experiment_02 \
  --config configs/training_config.yaml
```

### Colab

1. Google Drive 마운트:
   ```python
   from google.colab import drive
   drive.mount('/content/drive')
   ```

2. 스크립트 실행:
   ```bash
   !pip install -e /content/drive/MyDrive/sim2real-engine
   !python /content/drive/MyDrive/scripts/adapt.py \
     --config /content/drive/MyDrive/configs/experiment_03.yaml
   ```

## Git 추적 원칙

- ✅ 모든 Python 스크립트 (`.py`)는 Git에 추적
- ✅ Shell 스크립트 (`.sh`)는 Git에 추적
- 🚫 생성된 로그 또는 캐시 파일은 추적 금지

---

**Last Updated**: 2026-07-13
