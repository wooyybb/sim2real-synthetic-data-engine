# reports/

## 목적

최종 실험 결과 및 보고서를 저장하는 디렉터리입니다.

## 포함 항목 (향후)

```
reports/
├── final_report.md              # 최종 보고서 (Markdown)
├── final_report.html            # 최종 보고서 (HTML, 시각화 포함)
├── metrics_comparison.csv       # 성능 비교표
├── metrics_comparison.png       # 성능 비교 플롯
├── confusion_matrices/
│   ├── baseline_confusion.png
│   ├── with_dr_confusion.png
│   └── with_adaptation_confusion.png
├── inference_samples/           # 탐지 결과 시각화
│   ├── baseline_results/
│   ├── with_dr_results/
│   └── with_adaptation_results/
└── metadata.json                # 보고 생성 메타데이터
```

## Git 추적 원칙

### ✅ Git에 추적할 수 있는 항목
- `.md` 최종 보고서 (텍스트)
- `metrics*.csv` (가벼운 데이터)
- 작은 평가 결과 (< 10MB)

### 🚫 Git에 추가하지 말 것
- 대용량 PNG/JPG 시각화
- 원본 이미지 또는 탐지 결과 이미지 (크기 > 1MB)
- Colab 실행 로그 dump

## 보고서 요구사항

### 최종 보고서 (Markdown)
포함 항목:
1. **실험 개요**
   - 목표
   - 시작일, 종료일
   - 실행 환경 (GPU, Colab vs RTX)

2. **방법론**
   - BlenderProc 설정
   - Domain Randomization 세부 사항
   - Diffusion Appearance Adaptation 파라미터
   - YOLOv8 학습 configuration

3. **결과**
   - 측정된 mAP50, mAP50-95, Precision, Recall
   - 조건별 성능 비교 표
   - 추론 속도 (ms/image)

4. **분석**
   - Baseline vs +DR 개선도
   - +DR vs +DR+Adaptation 개선도
   - 조건별 실패 사례 분석

5. **결론**
   - 핵심 발견사항
   - 제약사항 및 한계
   - 향후 개선 방향

6. **부록**
   - 완전한 hyperparameter 리스트
   - Confusion matrix
   - 개별 샘플 탐지 결과

## 성능 비교표 예시

| Condition | mAP50 | mAP50-95 | Precision | Recall | Speed (ms/img) |
|-----------|-------|----------|-----------|--------|----------------|
| Baseline (Synthetic only) | 0.XX | 0.XX | 0.XX | 0.XX | X.XX |
| +Domain Randomization | 0.XX | 0.XX | 0.XX | 0.XX | X.XX |
| +Appearance Adaptation | 0.XX | 0.XX | 0.XX | 0.XX | X.XX |

**<span style="color:red">⚠️ 주의: 이 표는 템플릿입니다. 실제 결과만 기록합니다.</span>**

## 시각화 가이드라인

### 플롯 1: 성능 비교 (Bar chart)
```
mAP50 and mAP50-95 by Condition
X축: Baseline, +DR, +DR+Adaptation
Y축: mAP score (0~1)
범례: mAP50 (파란색), mAP50-95 (주황색)
```

### 플롯 2: Precision-Recall 곡선

```
PR Curve Comparison
X축: Recall
Y축: Precision
선: Baseline, +DR, +DR+Adaptation (다른 색)
```

### 플롯 3: Confusion Matrix

각 조건별로 1개씩, 예측 클래스 vs 실제 클래스

## 생성 스크립트

```bash
# 보고서 생성
python scripts/generate_report.py \
  --results_dir outputs/ \
  --output_dir reports/ \
  --title "Sim2Real Synthesis Data Engine - Final Report"

# 성능 비교 플롯
python scripts/plot_metrics.py \
  --baseline outputs/experiment_01/eval_results.json \
  --with_dr outputs/experiment_02/eval_results.json \
  --with_adaptation outputs/experiment_03/eval_results.json \
  --output reports/
```

## 공개 및 아카이빙

### 최종 배포 전 체크리스트
- [ ] 모든 결과가 실제 측정값인가? (추측 없음)
- [ ] 라이선스 정보 포함되었는가?
- [ ] 개인정보나 민감 정보가 없는가?
- [ ] 3D asset 재배포 가능 여부 검증했는가?
- [ ] 재현 가능한 설정과 스크립트 포함되었는가?

### 보관
- GitHub: 최종 보고서 markdown 및 CSV
- 로컬: 전체 시각화 (대용량)
- Google Drive: 스냅샷 (분석 목적)

---

**Last Updated**: 2026-07-13
