# System Architecture - Sim2Real Synthetic Data Engine

## 고수준 데이터 흐름

```
┌─────────────────────────────────────────────────────────────────────┐
│  INPUT: 3D Scene (Blender .blend file + metadata)                   │
└─────────────────────────────────────────────────────────────────────┘
                                ↓
┌─────────────────────────────────────────────────────────────────────┐
│  [scene_generation] Module                                          │
│  - Scene configuration loading                                      │
│  - Multi-view camera setup planning                                 │
│  - Lighting preset definition                                       │
└─────────────────────────────────────────────────────────────────────┘
                                ↓
┌─────────────────────────────────────────────────────────────────────┐
│  [rendering] Module (BlenderProc wrapper)                           │
│  - RGB rendering                                                    │
│  - Depth map generation                                             │
│  - Instance mask extraction                                         │
│  - Semantic mask generation                                         │
│  - Bounding box computation                                         │
├─────────────────────────────────────────────────────────────────────┤
│  OUTPUT: Annotations                                                │
│  - PNG/EXR images + JSON metadata                                   │
└─────────────────────────────────────────────────────────────────────┘
                                ↓
┌─────────────────────────────────────────────────────────────────────┐
│  [annotation] Module                                                │
│  - Format conversion (internal → YOLO/COCO)                         │
│  - Bounding box export                                              │
│  - Instance/Semantic mask export                                    │
│  - Split into Train/Val/Test                                        │
├─────────────────────────────────────────────────────────────────────┤
│  OUTPUT: Baseline Dataset (synthetic, no augmentation)              │
└─────────────────────────────────────────────────────────────────────┘
                                ↓
         ┌──────────────────────┴──────────────────────┐
         ↓ (Experiment 1: Baseline)                    ↓ (Experiment 2,3: Augmented)
    [No augmentation]                          [domain_randomization] Module
    (Baseline set)                             - Lighting variation
                                               - Background randomization
                                               - Object pose variation
                                               - Scale/texture sampling
                                               └─→ Augmented Dataset (DR)
                                                        ↓
                                    (Experiment 3: +Appearance Adaptation)
                                                        ↓
                                    [appearance_adaptation] Module
                                    - Diffusion model loading
                                    - Structure-preserving inversion
                                    - Style transfer with DDIM
                                    - Batch processing (Colab)
                                    └─→ Adapted Dataset (DR + Diffusion)
                                                        ↓
┌─────────────────────────────────────────────────────────────────────┐
│  [dataset_validation] Module                                        │
│  - Data integrity checks                                            │
│  - Format validation                                                │
│  - Split verification (no leakage)                                  │
│  - Statistics computation (mean, std)                               │
│  └─→ Clean dataset ready for training                              │
└─────────────────────────────────────────────────────────────────────┘
                                ↓
         ┌──────────────────────┼──────────────────────┐
         ↓                      ↓                      ↓
    [Baseline]           [DR Dataset]         [DR + Adapted]
         ↓                      ↓                      ↓
    ┌────────────────────────────────────────────────┐
    │  [training] Module                             │
    │  - YOLOv8 model initialization                 │
    │  - Data loader setup                           │
    │  - Training loop (Colab GPU)                   │
    │  - Checkpoint management                       │
    │  - Hyperparameter configuration (YAML)         │
    │  └─→ Trained models (3 experiments)            │
    └────────────────────────────────────────────────┘
              ↓           ↓           ↓
         Model_1      Model_2     Model_3
              ↓           ↓           ↓
    ┌────────────────────────────────────────────────┐
    │  [evaluation] Module                           │
    │  - Real-world test set inference               │
    │  - mAP50, mAP50-95 computation                 │
    │  - Precision, Recall per class                 │
    │  - Speed benchmarking                          │
    │  - Per-image results logging                   │
    │  └─→ Metrics CSV/JSON                          │
    └────────────────────────────────────────────────┘
              ↓           ↓           ↓
    ┌────────────────────────────────────────────────┐
    │  [reporting] Module                            │
    │  - Result aggregation                          │
    │  - Plot generation (matplotlib/seaborn)        │
    │  - Statistical comparison                      │
    │  - HTML/PDF report generation                  │
    └────────────────────────────────────────────────┘
              ↓
    ┌────────────────────────────────────────────────┐
    │  OUTPUT: Final Report                          │
    │  - Performance comparison table                │
    │  - Visualization (plots, confusion matrix)     │
    │  - Conclusion & future work                    │
    └────────────────────────────────────────────────┘
```

---

## 모듈 경계 및 책임

### 0. `sim2real_engine.config`
**책임**: YAML 기반 실험 설정 로딩 및 schema validation

**입력**:
- `configs/examples/minimal.yaml` 형식의 YAML 파일

**출력**:
- `ProjectConfig`
- `SceneConfig`
- `RenderingConfig`
- `RandomizationConfig`

**구현 상태**: Sprint 01 완료. 실제 BlenderProc 실행이나 학습 실행은 포함하지 않음.

### 0.1. `sim2real_engine.dataset`
**책임**: 합성데이터 한 sample의 표준 contract 정의

**입력**:
- Python mapping 또는 JSON-compatible dictionary

**출력**:
- `DatasetSample`
- `CameraMetadata`
- `ObjectAnnotation`
- `BoundingBox`

**구현 상태**: Sprint 01 완료. 파일 존재 검증, COCO/YOLO export, mask polygon/RLE는 미구현.

### 1. `sim2real_engine.scene_generation`
**책임**: 3D 장면 구성 및 메타데이터 관리

**입력**:
- YAML 설정 파일 (`configs/scene_config.yaml`)
- Blender .blend 파일 경로

**출력**:
- Scene metadata dictionary
- Camera pose configuration
- Lighting setup specification

**미구현**: Phase 2 이후 계획.

### 2. `sim2real_engine.rendering`
**책임**: BlenderProc 통합 및 렌더링 오케스트레이션

**입력**:
- Scene metadata
- Rendering config (resolution, camera poses, lighting)

**출력**:
- `outputs/synthetic_images/rgb/`: PNG 이미지
- `outputs/synthetic_images/depth/`: Depth map (EXR 또는 PNG uint16)
- `outputs/synthetic_images/instance_mask/`: Instance mask
- `outputs/synthetic_images/semantic_mask/`: Semantic mask
- Metadata JSON (camera matrix, object poses)

**미구현**: BlenderProc 설치 및 통합 Phase 3 계획.

### 3. `sim2real_engine.annotation`
**책임**: 렌더링 결과를 표준 annotation 형식으로 변환

**입력**:
- Rendered images + metadata
- Bounding box ground truth

**출력**:
- YOLO format: `images/`, `labels/` 디렉터리
- COCO format: Single JSON with all annotations
- CSV format: image_id, object_class, x1, y1, x2, y2, confidence

**미구현**: Phase 3 계획.

### 4. `sim2real_engine.domain_randomization`
**책임**: 합성 이미지에 도메인 변이 적용

**입력**:
- Base synthetic images + masks
- DR config (randomization ranges)

**출력**:
- Augmented images (사본 생성)
- Updated annotations (변환된 bbox 포함)

**변이 유형**:
- Lighting: 색온도, 강도, 각도 random
- Background: 임의 색상 또는 texture 입히기
- Object pose: 회전, 평행이동
- Scale: 객체 크기 변화
- Texture: 표면 재질 변화

**미구현**: Phase 4 계획.

### 5. `sim2real_engine.appearance_adaptation`
**책임**: Diffusion 모델을 사용하여 구조 보존형 이미지 적응

**입력**:
- DR 적용된 이미지
- Instance mask (구조 가이드)
- Target style (실제 이미지 또는 스타일 reference)
- Diffusion config (timesteps, guidance scale)

**출력**:
- Adapted images (구조는 유지, 외형 변경)
- 원본과 적응 이미지 쌍

**기술**:
- DDIM Inversion으로 중간 latent 획득
- Controlnet 또는 mask-guided attention으로 구조 보존
- Classifier-free guidance로 스타일 강도 조절

**미구현**: Phase 5 계획.

### 6. `sim2real_engine.dataset_validation`
**책임**: 생성된 데이터셋의 완전성 및 정합성 검증

**입력**:
- 이미지 디렉터리
- Annotation 파일들

**출력**:
- Validation report (JSON)
- Data statistics (image count, class distribution, etc.)

**검증 항목**:
- ✓ Image-annotation 쌍 일치 여부
- ✓ Bbox 경계값 valid 여부 (0 ~ image_size)
- ✓ Class ID 유효성
- ✓ Train/Val/Test 간 겹침 여부
- ✓ 결측 이미지 감지

**미구현**: Phase 3 계획.

### 7. `sim2real_engine.training`
**책임**: YOLOv8 모델 학습 및 체크포인트 관리

**입력**:
- Dataset directory (YOLO format)
- Training config (YAML): epochs, batch_size, lr, augmentation
- Pretrained model (선택사항)

**출력**:
- `outputs/models/run_{experiment_id}/`: 학습 결과
  - `best.pt`: 최고 성능 모델
  - `last.pt`: 마지막 epoch 모델
  - `metrics.csv`: 학습 곡선
  - `results.csv`: Validation 결과

**특징**:
- Resume capability (checkpoint에서 계속 학습)
- Wandb/TensorBoard 로깅 (선택)
- Seed 고정 (재현성)

**미구현**: Phase 6 계획.

### 8. `sim2real_engine.evaluation`
**책임**: 학습된 모델을 실제 이미지로 평가

**입력**:
- Trained model path
- Real-world test images
- Ground truth annotations (COCO/YOLO format)

**출력**:
- `reports/`: 평가 결과
  - `metrics.csv`: mAP50, mAP50-95, Precision, Recall
  - `detections.json`: 모든 탐지 결과
  - Visualization (detection plots, confusion matrix)

**지표**:
- mAP50, mAP50-95 (COCO standard)
- Class-wise Precision, Recall, F1
- Inference speed (ms/image)

**미구현**: Phase 6 계획.

### 9. `sim2real_engine.reporting`
**책임**: 최종 결과 집계 및 보고서 생성

**입력**:
- 3가지 실험의 evaluation 결과
- 설정 파일들 및 메타데이터

**출력**:
- `reports/final_report.md` 또는 `.html`
- 성능 비교 표
- Visualization (bar plots, trend lines)
- 결론 및 향후 작업

**내용**:
- Baseline vs +DR vs +DR+Adaptation 성능 비교
- 시간 및 리소스 소비
- 한계 및 제약
- 향후 개선 방향

**미구현**: Phase 7 계획.

## Config-Driven Architecture

모든 실험은 **YAML 설정 파일**로 완전히 제어된다.

### 설정 파일 구조

```yaml
# configs/examples/minimal.yaml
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
```

### CLI 호출 예시

```bash
# Sprint 01 config validation
python scripts/validate_config.py configs/examples/minimal.yaml
```

실험 실행 CLI, BlenderProc rendering, Domain Randomization, 학습 실행 CLI는 아직 구현되지 않았다.

---

## Local (RTX 2070 SUPER) vs Colab 작임 분리

### RTX 2070 SUPER (local workstation) - 개발/렌더링

| 작업 | 이유 |
|------|------|
| **BlenderProc rendering** | GPU 렌더링 (OpenGL/CUDA), 유연한 병렬 처리, 빠른 iteration |
| **Domain Randomization** | CPU 기반 이미지 조작, VRAM 덜 필요 |
| **데이터 생성 및 관리** | 로컬 SSD 접근 속도 |
| **초기 학습 테스트** | 작은 배치로 빠른 디버깅 |
| **결과 시각화** | 대화형 Jupyter notebook |

### Google Colab - 무거운 연산

| 작업 | 이유 |
|------|------|
| **Diffusion 모델 실행** | Transformers/DDIM 계산이 무거움, A100 또는 V100 이상이 이상 |
| **YOLOv8 본 학습** | 대규모 데이터, 빠른 epoch 반복 필요 |
| **최종 평가** | GPU 병렬화 활용 |
| **리소스 절약** | 로컬 리소스 보존 |

### 데이터 이동 전략

```
로컬 (RTX 2070)
    └─ 합성 이미지 생성
    └─ DR 적용
    └─→ Google Drive에 업로드 (또는 직접 다운로드)
                ↓
        Colab
            └─ Drive에서 마운트
            └─ Diffusion 적응 (batch)
            └─ YOLOv8 학습
            └─→ 결과를 Drive로 저장
                ↓
        로컬 (RTX 2070)
            └─ Drive에서 다운로드
            └─ 시각화 및 보고서 생성
```

---

## 대용량 결과 저장 전략

### 1. 로컬 저장 (development)
- `outputs/`: 최대 ~ 50GB (렌더링 결과)
- `outputs/`는 `.gitignore`에 포함되어 Git에서 제외
- 필요시 압축 및 클라우드 이전

### 2. Google Drive (sharing & backup)
- `/content/drive/My Drive/sim2real_experiments/`
- 주요 결과물만 저장 (이미지 전체가 아닌 모델 + 메트릭)

### 3. 최종 보고서
- `reports/`: 가벼운 파일 (markdown, CSV, 작은 PNG)
- Git에 추적 가능

### 저장 구조 예시

```
outputs/
├── synthetic_images/        # .gitignore (local only)
├── experiment_01/
│   ├── train/
│   ├── val/
│   ├── test/
│   └── metrics.csv          # 가벼움, Git 추적 가능
├── models/
│   ├── baseline.pt          # .gitignore
│   ├── with_dr.pt           # .gitignore
│   └── with_adaptation.pt   # .gitignore
└── colab_results/           # Colab에서 다운로드
    └── adaptation_images/
```

---

## 향후 확장 계획

- **Multi-GPU Training**: Distributed training 지원
- **Model Ensemble**: 여러 모델 학습 및 voting
- **Hyperparameter Optimization**: Ray Tune 또는 Optuna
- **3D Vision**: NeRF 기반 렌더링
- **Multi-task Learning**: Instance segmentation, 6D pose 포함

---

**Last Updated**: 2026-07-13  
**Status**: Planning Phase  
**Revision**: 1.1 (Config and Dataset Contract)
