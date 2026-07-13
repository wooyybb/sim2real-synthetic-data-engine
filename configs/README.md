# configs/

## 목적

모든 실험 설정을 YAML 형식으로 관리하는 디렉터리입니다.

## 구조

```
configs/
├── experiment_01_baseline.yaml          # 기본 합성데이터 (DR 없음)
├── experiment_02_with_dr.yaml           # Domain Randomization 적용
├── experiment_03_with_adaptation.yaml   # +Diffusion Appearance Adaptation
├── rendering_config.yaml                # BlenderProc 렌더링 설정
├── training_config.yaml                 # YOLOv8 학습 하이퍼파라미터
└── validation_config.yaml               # 데이터 검증 설정
```

## 사용법

```bash
# 특정 실험 실행
python scripts/run_experiment.py --config configs/experiment_01_baseline.yaml

# rendering만 실행
python scripts/render.py --config configs/rendering_config.yaml

# 학습만 실행
python scripts/train.py --config configs/training_config.yaml
```

## 설정 파일 포함 항목

### 기본 항목
- `experiment.name`: 실험명
- `experiment.seed`: Random seed (재현성)
- `experiment.description`: 설명

### 렌더링 설정
- `rendering.scene_path`: Blender .blend 파일 경로
- `rendering.num_views`: 렌더링 이미지 개수
- `rendering.resolution`: 이미지 크기 [width, height]
- `rendering.output_dir`: 출력 디렉터리

### Domain Randomization
- `domain_randomization.enabled`: 활성화 여부
- 조명, 배경, 포즈 범위 등

### Appearance Adaptation (Diffusion)
- `appearance_adaptation.enabled`: 활성화 여부
- `appearance_adaptation.model`: Diffusion 모델 선택
- `appearance_adaptation.timesteps`: DDIM 스텝 개수

### 학습 설정
- `training.model`: YOLO 버전 (yolov8n, yolov8s, 등)
- `training.epochs`: 에포크 수
- `training.batch_size`: 배치 크기
- `training.lr`: 학습률
- `training.device`: GPU ID 또는 "cpu"

## Git 추적 원칙

- ✅ 모든 설정 YAML은 Git에 추적
- ✅ 공개 설정값 기록
- 🚫 민감정보(token, 개인 경로)는 포함 금지
- 🚫 생성된 메타데이터는 포함 금지

---

**Last Updated**: 2026-07-13
