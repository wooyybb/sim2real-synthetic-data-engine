# Project Specification - Sim2Real Synthetic Data Engine

## 프로젝트 목적

설계: 로봇 손 대상 인식 작업의 현실적 이미지에 대한 객체 탐지 성능 향상.

**전략**: 합성데이터(BlenderProc) → Domain Randomization → Diffusion 기반 Appearance Adaptation → 실제 환경 평가

이 프로젝트는 다음을 부호화한다:
1. 합성데이터 수집의 저비용자동성
2. Domain gap을 줄이기 위한 적응 기법 평가
3. 신뢰 가능하고 재현 가능한 실험 파이프라인

---

## 핵심 연구 질문

> **"Domain Randomization과 구조 보존형 Diffusion Appearance Adaptation이 합성데이터로 학습한 객체 탐지 모델의 실제 이미지 성능을 개선하는가?"**

### 세부 질문
1. Domain Randomization 없이 합성데이터 학습의 baseline 성능은?
2. DR로 증강된 합성데이터가 성능을 개선하는가?
3. Diffusion 기반 Appearance Adaptation이 추가 개선을 가져오는가?
4. 두 기법을 결합할 때 시너지 효과가 있는가?
5. RTX 2070 SUPER와 Colab 환경에서 재현 가능한가?

---

## 사용자 역할 및 Codex 역할

### 사용자 역할
- 프로젝트 방향 설정
- 실험 요청 및 결과 해석
- 최종 의사결정과 검증

### Codex 역할
- **Coding & Implementation**: 요청받은 기능만 구현
- **Data Verification**: 결과를 정확히 보고 (추측 금지)
- **Process Automation**: 위험한 부조리(실험 결과 생성, 비밀정보 노출) 방지
- **Document Maintenance**: 코드와 문서 동기화
- **AGENTS.md 준수**: 저장소의 규칙 적용

---

## MVP Scope (핵심 범위)

### 1차 실험: 합성 데이터 기준선
- 단순 렌더링 이미지로 YOLOv8 학습
- 고정된 조명, 배경, 객체 포즈
- 목표: Real-world test set에서 baseline mAP

### 2차 실험: + Domain Randomization
- 조명, 포즈, 스케일, 배경 변이
- 합성 이미지 10배 이상 증가
- 목표: DR 적용 시 성능 개선도 측정

### 3차 실험: + Appearance Adaptation
- Diffusion 모델로 구조 보존 적응
- 실제 이미지 스타일 모사
- 목표: 추가 성능 개선도 측정

### 4차: 재현성 검증
- Seed 다양화 및 반복 실행
- Colab와 RTX 2070 결과 비교 (가능한 경우)

### 데이터
- 대상 객체: 1-2개 단순 사물 (예: cube, sphere, cylinder)
- 테스트 이미지: 50-100장 실제 이미지
- 이미지 크기: 512×512 고정 (Colab VRAM 제약)

---

## 제외 범위 (1차)

### 데이터 및 장면
- 🚫 인물, 얼굴 포함
- 🚫 매우 복잡한 3D 장면 (>100개 객체)
- 🚫 극단적 조명(매우 어두운, 매우 밝은)
- 🚫 Reflective/transparent 재질 깊은 시뮬레이션

### 기술
- 🚫 고해상도 렌더링 (>1024px)
- 🚫 Real-time 성능 최적화
- 🚫 분산 처리/MPI
- 🚫 웹 UI 또는 대시보드
- 🚫 Multi-modal 학습 (3D point cloud, SLAM)
- 🚫 IDE 기본 제공 또는 개발자 도구

### 평가
- 🚫 사용자 정의 metric (표준화된 mAP50, mAP50-95만 사용)
- 🚫 모델 해석성(interpretability) 분석
- 🚫 Adversarial robustness 테스트

---

## 프로젝트 완료 기준

프로젝트는 다음을 달성할 때 "완료"로 간주한다:

1. ✅ 3가지 실험 조건에 대한 결과 획득 (B/D, +DR, +DR+Adapt)
2. ✅ 실제 테스트 이미지에서 mAP50, mAP50-95 정량 측정
3. ✅ 재현 가능한 configuration과 스크립트 제공
4. ✅ 최종 report 작성 (고찰, 한계, 향후 작업 포함)
5. ✅ README 및 AGENTS.md 최신화
6. ✅ Colab 노트북 또는 재현 가능한 스크립트 제공

## 현재 구현 상태

| 항목 | 상태 | 비고 |
|------|------|------|
| Repository bootstrap | 완료 | Sprint 00 |
| Configuration schema | 완료 | Sprint 01 |
| Dataset sample contract | 완료 | Sprint 01 |
| Annotation export | 예정 | Phase 3 |
| Dataset validation | 예정 | Phase 3 |
| BlenderProc rendering | 예정 | Phase 3 |
| Domain randomization | 예정 | Phase 4 |
| Detector training | 예정 | Phase 6 |
| Appearance adaptation | 예정 | Phase 5 |
| Real-world evaluation | 예정 | Phase 6 |

---

## 향후 확장 가능성 (Phase 2+)

### Aerial / Orthophoto 개선
- 드론 관점 데이터 생성
- 위에서 내려다본 객체 탐지

### Infrared (Thermal) Imagery
- 열화상 카메라 시뮬레이션
- 야간 객체 탐지

### Real-to-Sim 역방향
- 실제 이미지를 시뮬레이션으로 변환
- 양방향 도메인 적응

### Multi-view & 3D Consistency
- 여러 각도에서 합성데이터 생성
- 3D bounding box 추출

### Fine-grained Categories
- 객체 내 세분화된 부위 인식
- Part-level annotation

---

## 과장 방지 원칙 (Integrity Policy)

이 프로젝트는 다음을 **엄격히 준수**한다:

1. **No Fake Results**
   - 측정하지 않은 mAP 수치를 기록하지 않는다.
   - "예상 성능"을 "달성 성능"이라 쓰지 않는다.

2. **No Unrunnable Code**
   - 미구현 함수를 `pass`로 채우지 않는다.
   - 실행해보지 않은 코드를 완료된 것처럼 문서화하지 않는다.

3. **No False Reproducibility**
   - 아직 검증하지 않은 재현성을 "fully reproducible"이라 칭하지 않는다.
   - 알려진 불확실성을 명시한다.

4. **No Overpromise**
   - "이 기법은 모든 경우 작동한다"라고 주장하지 않는다.
   - 한계와 제약을 먼저 언급한다.

5. **No Attribution Ambiguity**
   - 타 논문이나 코드의 아이디어는 인용한다.
   - 자신의 기여와 기존 기법의 경계를 명확히 한다.

---

## License & Attribution

- **Source Code**: TBD (MIT/Apache 2.0 예상)
- **Dataset**: 공개 3D asset의 원 라이선스 준수
- **Pretrained Models**: 
  - YOLOv8: AGPL v3 (Ultralytics)
  - Diffusers: Apache 2.0 (Hugging Face)
- **테스트 이미지**: 개인 또는 공개 라이선스 명시

---

**Last Updated**: 2026-07-13  
**Status**: Bootstrap / Planning Phase
**Revision**: 1.1
