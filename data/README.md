# data/

## 목적

모든 데이터셋을 관리하는 디렉터리입니다.

## 포함 항목 (향후)

```
data/
├── synthetic_images/            # BlenderProc 렌더링 결과 (Git 제외)
│   ├── train/
│   ├── val/
│   └── test/
├── annotations/                 # YOLO/COCO 형식 annotation (Git 제외)
├── real_world_images/           # 실제 테스트 이미지 (Git 제외)
└── metadata.json                # 데이터셋 통계 및 설명
```

## Git 추적 원칙

### 🚫 Git에 추가하지 말 것
- 모든 이미지 파일 (`.png`, `.jpg`, `.exr`)
- 대용량 데이터 파일
- 생성된 마스크 (`.npy`, `.npz`)
- Checkpoint 또는 중간 결과

### ✅ Git에 추적할 수 있는 항목
- `data/README.md`: 이 문서
- `data/metadata.json`: 데이터셋 설명 (가벼운 JSON)

## 데이터 관리 원칙

### 실제 Test Set 분리
- **중요**: 학습 및 검증에 테스트 세트를 사용하지 않음
- Train/Val/Test는 *완전히 분리*되어야 함
- 데이터 누수 검사 필수

### Train, Validation, Test 간 누수 방지
- Test set은 모든 하이퍼파라미터 튜닝 완료 후에만 사용
- Validation set으로만 early stopping 수행
- 최종 평가는 **test set으로만**

### 데이터셋 출처 및 라이선스 기록
- 사용하는 모든 공개 3D asset 기록:
  ```
  - Asset: CubeModel_v1
    Source: Sketchfab
    License: CC-BY 4.0
    URL: https://sketchfab.com/...
    Commercial Use: ✓ Allowed
  ```
- 라이선스 호환성 검수

### 개인정보 및 민감정보 사용 금지
- 🚫 사람의 얼굴이나 신원 정보 포함 데이터 사용 금지
- 🚫 의료, 금융, 개인 위치 정보 포함 금지
- 데이터 타입 명시: 합성 vs 실제

### 원본 데이터는 저장소 외부 관리
- 대용량 원본 데이터는 **Google Drive, S3, 로컬 SSD** 등에만 저장
- Git 저장소에는 가벍고 공개 가능한 메타데이터만 포함
- 다운로드 스크립트 제공:
  ```bash
  # scripts/download_data.sh
  gsutil -m cp -r gs://sim2real-data ./data
  ```

## 데이터 획득 및 생성 프로세스

### 1단계: 합성 이미지 생성
```bash
python -m sim2real_engine.rendering \
  --config configs/rendering_config.yaml \
  --output_dir outputs/experiment_01
# 결과는 outputs/에 저장, data/에는 저장 안 함
```

### 2단계: 실제 테스트 이미지 수집
- outputs/에서 수동으로 실제 이미지 추가
- 라이선스 검증 필수

### 3단계: Train/Val/Test 분할
```bash
python scripts/split_dataset.py \
  --input outputs/experiment_01 \
  --train_ratio 0.7 \
  --val_ratio 0.15 \
  --test_ratio 0.15
```

## 크기 제약

- **로컬 (RTX 2070 SUPER)**: ~ 50GB까지 지원
- **Colab**: 드라이브 마운트 시 용량 제약 없음 (네트워크 속도 제약)
- 대용량 중간 결과는 압축 후 클라우드 스토리지 이동

---

**Last Updated**: 2026-07-13
