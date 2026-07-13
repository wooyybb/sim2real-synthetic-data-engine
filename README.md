# Sim2Real Synthetic Data Engine for Physical AI Perception

**한국어 기본, 기술 용어 영문 표기**

## 한 문장 요약

3D 시뮬레이션에서 자동 생성한 합성데이터에 Domain Randomization과 Diffusion 기반 Appearance Adaptation을 적용하여 실제 이미지 객체 탐지 성능을 평가하는 재현 가능한 실험 파이프라인.

## 현재 상태

**Bootstrap / Planning** - 저장소 초기화, configuration schema, dataset sample contract 정의 단계

## 프로젝트 배경

- **핸드아이-코디네이션 로봇 작업**: 물리적 AI 시스템의 객체 탐지 성능 향상이 필수
- **합성데이터의 도메인 갭**: 시뮬레이션-현실 간 외형, 조명, 배경 불일치
- **적응 기법의 필요성**: Domain Randomization(DR)만으로 부족 → Diffusion 기반 이미지 적응 추가

## 문제 정의

1. 실제 환경에서 수집한 가시화 라벨이 많은 비용 차감
2. BlenderProc 같은 오픈소스 렌더러로 RGB, Depth, Instance/Semantic Mask 자동 생성 가능하지만, 그대로는 real-world gap이 커서 탐지 성능이 떨어짐
3. Domain Randomization만으로는 불충분할 수 있음 → 목표는 구조 보존형 Diffusion 기반 적응 효과 측정

## 핵심 연구 질문

> "Domain Randomization과 구조 보존형 Diffusion Appearance Adaptation이 합성데이터로 학습한 객체 탐지 모델의 실제 이미지 성능을 개선하는가?"

### 세부 연구 질문
- DR을 적용한 합성데이터 학습의 baseline 성능은?
- Diffusion 기반 적응(512×512 target 이미지에 구조 마스크 가이드)이 성능을 개선하는가?
- DR과 Appearance Adaptation을 조합할 때 시너지 효과가 나타나는가?
- RTX 2070 SUPER와 Colab의 제약 내에서 재현 가능한가?

## MVP(Minimum Viable Product) 범위

1. **Scene & Annotation Generation** (BlenderProc)
   - 단순한 1-2개 객체 장면 선정
   - RGB, Depth, Instance Mask, Semantic Mask 생성
   - Bounding Box 추출 및 YOLO/COCO 포맷으로 export

2. **Domain Randomization**
   - 조명, 배경, 포즈, 스케일 변이
   - 설정 기반 sampling

3. **Appearance Adaptation (Diffusion)**
   - 구조 보존 가이드(Instance Mask 기반)
   - 512×512 해상도, Colab GPU 호환

4. **Training & Evaluation**
   - Ultralytics YOLOv8로 학습
   - 실제 테스트 이미지에서 mAP 평가
   - 결과 로깅 및 재현성 검증

## 1차 제외 범위

- 🚫 극도로 복잡한 장면(사람, 교통 요소)
- 🚫 고해상도 렌더링(512×512 이상)
- 🚫 실시간 성능 최적화
- 🚫 분산 학습 또는 대규모 parallel processing
- 🚫 웹 UI 또는 interactive visualization
- 🚫 Sim2Real 이외의 sim2sim 또는 real2sim
- 🚫 비전 이외의 modality(포인트클라우드, 3D 메시 직접 학습)
- 🚫 개발자 환경(IDE 통합, 디버깅 도구)

## 전체 파이프라인

```
입력 3D Scene (Blender 또는 중소 3D 모델)
        ↓
[1] Scene & Annotation 생성 (BlenderProc)
        ↓ RGB, Depth, Masks, Bboxes
[2] Domain Randomization 적용
        ↓ 조명/배경/포즈 변이
[3a] YOLO 학습용 baseline 이미지 세트
[3b] Appearance Adaptation (Diffusion) 적용
        ↓ 구조 가이드 + DDIM inversion
        ↓ 실제 스타일 이미지로 적응
[4] Dataset 구성 (Train/Val/Test split)
        ↓
[5] YOLOv8 학습
        ↓ baseline, +DR, +DR+adaptation
[6] 실제 이미지 Test Set에서 평가
        ↓
[7] 결과 분석 & 보고서 생성
```

## 시스템 아키텍처 (Mermaid)

```mermaid
graph TB
    A["3D Scene\n(Blender Blend Files)"]
    B["BlenderProc\nRendering"]
    C["RGB"]
    D["Depth"]
    E["Instance Mask"]
    F["Semantic Mask"]
    G["Bounding Box"]
    
    H["Domain Randomization\nModule"]
    I["DR Dataset\n(augmented variations)"]
    
    J["Appearance Adaptation\n(Diffusion)"]
    K["Adapted Images\n(structure-preserved)"]
    
    L["Dataset Splits\nTrain/Val/Test"]
    
    M["YOLOv8 Training"]
    N["Trained Model"]
    
    O["Real-world\nTest Images"]
    P["Evaluation\nmAP, Precision, Recall"]
    
    Q["Results Report"]
    
    A --> B
    B --> C
    B --> D
    B --> E
    B --> F
    B --> G
    
    C --> H
    E --> H
    F --> H
    H --> I
    
    I --> J
    E --> J
    F --> J
    J --> K
    
    I --> L
    K --> L
    
    L --> M
    M --> N
    
    O --> P
    N --> P
    P --> Q
```

## 계획된 실험 조건

### Experiment 1: Baseline (Synthetic, no DR)
- 단순 렌더링 이미지로만 학습
- 고정된 조명, 배경, 포즈
- 평가: real-world test set

### Experiment 2: Synthetic + DR
- Domain Randomization 적용
- 10배 이상 이미지 증가
- 평가: real-world test set

### Experiment 3: Synthetic + DR + Appearance Adaptation
- DR 기반 이미지에 Diffusion 적응 추가
- 구조 마스크 기반 가이드
- 평가: real-world test set

### Experiment 4: Reproducibility Check
- 다양한 random seed로 반복 실행
- 가능할 경우 Colab과 RTX 2070 SUPER에서 동일 결과 확인

## 평가 지표

| 지표 | 정의 | 계산 |
|------|------|------|
| **mAP50** | IoU 0.5에서 평균 정밀도 | COCO 표준 |
| **mAP50-95** | IoU 0.5~0.95 범위 평균 | COCO 표준 |
| **Precision** | TP/(TP+FP) | 클래스별 |
| **Recall** | TP/(TP+FN) | 클래스별 |
| **F1 Score** | 2×P×R/(P+R) | 조화평균 |
| **속도** | 추론 시간 | ms/이미지 |

## RTX 2070 SUPER와 Google Colab의 역할 분리

### RTX 2070 SUPER (로컬)
- **BlenderProc 렌더링**: 유연한 병렬 처리, 중간 결과 확인
- **Domain Randomization**: 대규모 데이터 생성 (GPU 사용 선택 사항)
- **초기 개발 및 디버깅**: 빠른 iteration

### Google Colab (클라우드)
- **Diffusion 모델 실행**: VRAM 제약 (T4: 15GB) 안에서 배치 처리
- **YOLOv8 학습**: A100/V100 GPU 활용 시 빠른 수렴
- **대규모 실험 실행**: 로컬 리소스 절약

### 제약사항
- Colab: 예정 시간 제한(~12시간), 세션 중단 가능 → Checkpoint 저장 필수
- RTX 2070 SUPER: VRAM 8GB → 배치 사이즈 제한
- 데이터 이동: Google Drive 또는 직접 다운로드

## 저장소 구조

```
sim2real-synthetic-data-engine/
├── README.md                        # 프로젝트 개요
├── AGENTS.md                        # Codex 작업 규칙
├── LICENSE                          # 라이선스 (TBD)
├── pyproject.toml                   # Python 프로젝트 설정
├── .gitignore                       # 추적 제외 파일
├── .gitattributes                   # Git 속성
├── .editorconfig                    # 편집기 설정
│
├── .github/
│   ├── workflows/
│   │   └── ci.yml                   # GitHub Actions CI
│   └── ISSUE_TEMPLATE/
│       ├── feature.yml              # Feature request template
│       └── bug.yml                  # Bug report template
│   └── pull_request_template.md     # PR template
│
├── src/
│   └── sim2real_engine/
│       ├── config/                  # YAML config schema and loader
│       ├── dataset/                 # Dataset sample contract models
│       └── __init__.py              # Package initialization
│
├── tests/
│   ├── test_config_loader.py        # Config loader tests
│   ├── test_dataset_models.py       # Dataset contract tests
│   └── test_smoke.py                # Smoke tests
│
├── configs/
│   ├── examples/
│   │   └── minimal.yaml             # Minimal valid config
│   └── README.md                    # Config files 가이드
│
├── data/
│   └── README.md                    # Dataset 관리 원칙
│
├── docs/
│   ├── contracts/
│   │   ├── dataset_sample.md        # Dataset sample contract
│   │   └── examples/
│   │       └── dataset_sample.json  # JSON-compatible sample example
│   ├── sprints/
│   │   ├── README.md                # Sprint index
│   │   └── SPRINT_01_CONFIG_DATASET_CONTRACT.md
│   ├── project_spec.md              # 프로젝트 스펙
│   └── architecture.md              # 아키텍처 설계
│
├── scripts/
│   ├── validate_config.py           # Config validation CLI
│   └── README.md                    # Utility scripts 가이드
│
├── assets/
│   └── README.md                    # 3D asset 라이선스 관리
│
├── outputs/
│   └── README.md                    # 생성 결과 저장소
│
└── reports/
    └── README.md                    # 최종 보고서 가이드
```

## 최소 개발 환경 설정법

### 요구사항
- Python 3.10 이상
- Git
- pip 또는 conda

### 설정 단계

```bash
# 1. 저장소 clone
git clone <repository-url>
cd sim2real-synthetic-data-engine

# 2. 개발 환경 생성
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS / Linux
source .venv/bin/activate

# 3. 패키지 설치 (개발 모드)
pip install -e ".[dev]"

# 4. 검증
python -m pytest tests/
python -m ruff check .
```

## 테스트와 정적 검사 실행법

### Smoke Test (패키지 import 확인)
```bash
python -m pytest tests/test_smoke.py -v
```

### 모든 테스트 실행
```bash
python -m pytest tests/ -v
```

### 코드 품질 검사 (Ruff)
```bash
python -m ruff check .          # 린트
python -m ruff format . --check # 포매팅 검사
python -m ruff format .         # 자동 포매팅
```

### CI/CD 시뮬레이션 (로컬)
```bash
pip install -e ".[dev]"
python -m ruff check .
python -m ruff format . --check
python -m pytest tests/ -v
```

## 개발 로드맵

### Phase 1: Bootstrap (현재) ✅
- [x] 저장소 초기 구조
- [x] Python 패키지 skeleton
- [x] CI/CD 기본 설정
- [x] 개발 규칙 문서화

### Phase 2: Planning & Design (다음)
- [ ] BlenderProc 렌더링 모듈 설계
- [ ] Annotation 포맷 정의
- [x] Dataset sample contract 정의
- [x] Config 구조 설계

### Phase 3: Rendering & Annotation
- [ ] BlenderProc scene 설정
- [ ] Rendering 수행
- [ ] Annotation export (YOLO/COCO)
- [ ] Dataset validation

### Phase 4: Domain Randomization
- [ ] DR 모듈 구현
- [ ] 배리에이션 sampling
- [ ] 대규모 이미지 생성

### Phase 5: Appearance Adaptation
- [ ] Diffusion 기반 적응 모듈
- [ ] 구조 가이드 통합
- [ ] Batch 처리

### Phase 6: Training & Evaluation
- [ ] YOLOv8 학습 파이프라인
- [ ] 실제 이미지 평가
- [ ] 결과 분석

### Phase 7: Reporting & Reproducibility
- [ ] 최종 보고서 작성
- [ ] 재현 스크립트
- [ ] 공개 준비

## 현재 구현 상태

| 항목 | 상태 | 비고 |
|------|------|------|
| Repository bootstrap | ✅ 완료 | - |
| Configuration schema | ✅ 완료 | Sprint 01 |
| Dataset sample contract | ✅ 완료 | Sprint 01 |
| Annotation export | 📋 예정 | Phase 3 |
| Dataset validation | 📋 예정 | Phase 3 |
| BlenderProc rendering | 📋 예정 | Phase 3 |
| Domain randomization | 📋 예정 | Phase 4 |
| Detector training | 📋 예정 | Phase 6 |
| Appearance adaptation | 📋 예정 | Phase 5 |
| Real-world evaluation | 📋 예정 | Phase 6 |

## 데이터 및 모델 Weight 관리 원칙

### 원본 데이터
- 공개 3D 모델은 각 라이선스 준수
- 개인 또는 비공개 데이터는 저장소 외부 관리
- `.gitignore`에 모든 생성 데이터 명시

### 생성 데이터
- 합성 이미지(RGB, Depth, Masks)는 Git에서 제외
- 대규모 생성 작업 중간 결과는 로컬 또는 클라우드 스토리지에만 저장
- 최종 평가 결과만 `reports/` 디렉터리에 저장 가능 (Git에서는 제외)

### 모델 Weight
- Pretrained 모델(YOLOv8, Diffusers)은 다운로드 시점에 fetch
- 학습된 checkpoint는 개인 저장소 또는 클라우드에만 저장
- 공개 배포 전 라이선스 확인 필수

### 라이선스 문서화
- `data/README.md`, `assets/README.md`에 각 데이터셋/모델의 원 라이선스 기록
- 재배포 가능 여부 명시

## 알려진 한계

1. **하드웨어 제약**
   - RTX 2070 SUPER의 8GB VRAM으로 대규모 모델 실행 불가능
   - Colab은 세션 중단 위험
   - 장시간 작업은 체크포인트 저장 필수

2. **데이터 규모**
   - MVP 범위: 소수 객체, 단순 장면
   - 복잡한 실제 환경 완전 재현 불가능

3. **구조 보존 가이드의 불완전성**
   - Instance Mask 기반 구조 가이드는 세밀한 boundary 오류 가능성
   - 물리적 realistic Appearance 보장 없음

4. **Reproducibility 제약**
   - Diffusion 모델의 randomness 완전 제어 어려움 (seed 고정도 일부 불확실성)
   - GPU 간 floating-point 오차 차이 가능

5. **Real-world 테스트 부재**
   - Phase 1(Bootstrap)에서는 실제 데이터 수집 없음
   - 다음 단계에서 실제 환경 이미지 필수

## 라이선스 상태

### 소스코드 라이선스
**아직 결정되지 않음**
- 최종 공개 전 MIT, Apache 2.0, GPL 중 선택 예정
- 이 저장소는 현재 개발 중이므로 라이선스 미정

### 데이터셋, 3D Asset, Pretrained Model
- 각 의존성의 원 라이선스 엄격히 준수
- 공개 배포 전 모든 의존성의 재배포 가능 여부 확인 필수
- `data/README.md`, `assets/README.md` 참조

### 주의
공개 배포 시:
- 모든 3D asset이 재배포 가능해야 함
- Pretrained 모델(Diffusers, YOLOv8)의 라이선스 호환성 검수
- 실제 테스트 이미지의 개인정보 또는 라이선스 이슈 재확인

---

**Last updated**: 2026-07-13  
**Status**: Bootstrap / Planning Phase
**Maintainer**: Sim2Real Developer
