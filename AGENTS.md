# AGENTS.md - Codex 작업 규칙

이 문서는 AI 코드 어시스턴트(Codex 에이전트)가 이 저장소에서 작업할 때 따라야 할 규칙을 정의합니다.

---

## Accuracy (정확성)

### 실험 결과 생성 금지
- 🚫 수행하지 않은 실험의 결과를 생성하거나 기록하지 않는다.
- 🚫 측정하지 않은 성능 수치(mAP, Precision, Recall 등)를 README나 보고서에 추가하지 않는다.
- 🚫 실제 실행 결과를 알 수 없는 상황에서 "예상 성능", "예상 결과" 등을 기록하지 않는다.

### 미구현 기능 표시
- 미구현 기능은 다음 키워드로 명확히 표시한다:
  - `planned`: 계획 단계, 아직 설계 중
  - `not implemented`: 설계는 완료되었으나 코드 미작성
  - `future work`: 명시적으로 다음 단계로 연기
  - 예시: `# TODO: [planned] BlenderProc rendering module`

### 정보 신뢰성
- 논문, 데이터셋, 모델의 정보가 확인되지 않았다면 단정하지 않는다.
- 특히 다음을 추측하지 않는다:
  - 논문의 정확한 성능 수치 (직접 읽지 않은 경우)
  - 데이터셋의 크기나 구성 (공식 설명 없는 경우)
  - 모델 weight의 정확한 크기 (다운로드하지 않은 경우)

---

## Development Scope (개발 범위)

### 단일 기능 원칙
- 하나의 Issue 또는 작업에서 **하나의 기능만** 구현한다.
- 관련 없는 리팩터링, 최적화, 또는 다른 기능은 동시에 진행하지 않는다.
- 예: Dataset loading을 개선하면서 동시에 visualization module을 만들지 않는다.

### 불필요한 리팩터링 금지
- 코드 스타일이나 구조가 최적이 아니어도 전반적인 리팩터링을 하지 않는다.
- 요청받지 않은 대규모 구조 변경은 하지 않는다.
- 필요시: "이 부분은 향후 리팩터링 대상입니다"라고 문서화하고 Issue로 등록한다.

### 무거운 ML 의존성 관리
- BlenderProc, PyTorch, Ultralytics, Diffusers, CUDA 등을 임의로 추가하지 않는다.
- 새 production dependency를 설치할 때는 반드시:
  1. 필요성을 설명한다.
  2. 더 가벼운 대안이 있는지 검토한다.
  3. 버전 호환성을 확인한다.
- `pyproject.toml`에 추가되지 않은 의존성에 `import` 하는 코드를 작성하지 않는다.

### Notebook 종속성 방지
- Jupyter Notebook만 사용하는 핵심 기능을 만들지 않는다.
- 모든 핵심 기능은:
  - 재사용 가능한 Python module (`sim2real_engine/` 하위)로 구현
  - CLI tool로도 실행 가능하도록 구성
  - Notebook은 module을 호출하는 wrapper로만 사용

---

## Reproducibility (재현성)

### Random Seed 명시
- 모든 외부 라이브러리 seed 설정:
  ```python
  import random
  import numpy as np
  import torch
  
  def set_seed(seed: int):
      random.seed(seed)
      np.random.seed(seed)
      torch.manual_seed(seed)
      if torch.cuda.is_available():
          torch.cuda.manual_seed_all(seed)
  
  set_seed(42)
  ```
- 모든 실험 실행 시 seed를 코드에 명시하고 기록한다.

### 경로 하드코딩 금지
- 개인 PC의 절대 경로(예: `<USER_HOME>/...`)를 코드에 기록하지 않는다.
- 상대 경로 또는 환경변수로 처리:
  ```python
  import os
  DATA_DIR = os.getenv("SIM2REAL_DATA_DIR", "./data")
  ```

### 설정 관리
- 모든 실험 조건은 YAML 설정 파일 또는 명시적인 CLI argument로 관리한다.
- 예:
  ```bash
  python scripts/render.py --config configs/experiment_01.yaml
  ```
- 설정 파일은 Git에 추적되고, 생성 결과는 추적되지 않는다.

### 장시간 작업의 Checkpoint
- 1시간 이상 걸리는 작업은 다음을 고려한다:
  - 중간 결과 저장
  - Resume 기능
  - 진행률 로깅
- 특히 Colab에서는 필수:
  ```python
  # 저장
  torch.save(model.state_dict(), "checkpoint.pth")
  # 로드
  model.load_state_dict(torch.load("checkpoint.pth"))
  ```

### 데이터 누수 방지
- **Train / Val / Test 분리**
  - 학습 시 validation set을 사용하지 않는다.
  - 최종 평가는 test set으로만 수행한다.
  - 하이퍼파라미터 튜닝은 validation set으로 수행한다.
- **Cross-validation**하는 경우 fold 명시
- **Data leakage 체크**:
  - 합성데이터에서 생성하는 augmentation이 test set 생성에 영향을 주지 않도록
  - 분할 기준을 문서화

---

## Data Safety (데이터 보안)

### Git에 커밋하면 안 되는 파일
🚫 다음 파일은 **절대** Git 저장소에 추가하지 않는다:
- 원본 데이터, 생성 이미지: `data/`, `outputs/` 하위 모든 이미지
- 모델 Weight & Checkpoint: `*.pth`, `*.pt`, `*.ckpt`, `*.bin`
- 설정 파일의 민감 정보:
  - API Key, Token, Password
  - 개인 경로
  - 비공개 서버 주소
- `.env` 파일 및 비밀 관리 파일

### .gitignore 관리
- `.gitignore`에 모든 대용량 생성 파일 명시:
  ```
  data/
  outputs/
  reports/*.png
  reports/*.jpg
  reports/results/
  checkpoints/
  models/
  *.pt
  *.pth
  ```
- 디렉터리 자체를 추적하려면 `README.md` 또는 `.gitkeep` 사용

### 공개 데이터셋 및 License 문서화
- 사용하는 모든 공개 3D asset, pretrained model의 라이선스를 명시:
  - 파일명
  - 출처 URL
  - 라이선스 타입
  - 재배포 가능 여부
- 위치: `data/README.md`, `assets/README.md`

### 비밀정보 수집 금지
- 🚫 사용자의 API key, token, credential을 요청하거나 생성하지 않는다.
- 🚫 실제 비밀정보를 코드에 하드코딩하지 않는다.
- 필요시: 문서에 "`.env` 예시"를 제공:
  ```bash
  # .env.example (Git에 추적 가능)
  HUGGINGFACE_TOKEN=your_token_here
  ```

---

## Verification (검증)

### 변경 후 최소 테스트 실행
- 어떤 변경을 한 후 반드시 가장 관련성 높은 테스트를 실행한다:
  ```bash
  python -m pytest tests/test_smoke.py -v
  ```
- 새 기능 추가 시 동시에 테스트 코드도 작성한다.

### Annotation 변환 코드 테스트
- 데이터 포맷 변환(예: Blender 출력 → YOLO format)은 다음을 테스트한다:
  - 경계값(boundary cases): 이미지 edge의 object
  - 빈 이미지(no objects)
  - 겹친 object (overlapping)
  - 잘못된 입력(malformed data)

### 테스트 결과 정확히 보고
- 테스트하지 못한 항목을 테스트한 것처럼 보고하지 않는다.
- 부분 성공도 명시:
  ```
  ✅ test_import: PASS
  ⚠️  test_rendering: SKIP (GPU unavailable)
  ❌ test_diffusion: FAIL (out of memory)
  ```

### 작업 종료 보고
- 작업 완료 시 다음을 정확히 기록한다:
  - 실행한 명령과 정확한 출력
  - 테스트 패스/실패 상황
  - 미해결 이슈 또는 제약
  - 다음 권장 작업

---

## Documentation (문서화)

### 인터페이스 변경 시 문서 갱신
- 공개 함수 시그니처 변경 → function docstring 갱신
- CLI argument 추가/제거 → README 또는 `--help` 갱신
- 새 config 옵션 추가 → `docs/architecture.md` 또는 `configs/README.md` 갱신

### 설계 결정 및 제약 문서화
- 왜 특정 구조를 선택했는지 기록한다.
- 향후 리팩터링 고려사항 명시한다.
- 알려진 한계를 README에 기록한다.

### 문서와 코드의 일관성
- 문서가 실제 코드 상태와 일치해야 한다.
- 코드를 변경하면 반드시 관련 문서도 갱신한다.
- 문서가 outdated되었다면 즉시 수정하거나 Issue로 등록한다.

### 주석 작성 기준
- **함수**: docstring 필수 (입력, 출력, 예외)
  ```python
  def render_scene(scene_path: str, output_dir: str) -> dict:
      """Render a single scene using BlenderProc.
      
      Args:
          scene_path: Path to Blender .blend file.
          output_dir: Output directory for renderings.
          
      Returns:
          Dictionary with keys: 'rgb', 'depth', 'mask'.
          
      Raises:
          FileNotFoundError: If scene_path does not exist.
      """
  ```
- **복잡한 로직**: 워이 또는 비즈니스 로직만 주석으로 설명
- **TODO/FIXME**: 구체적으로 무엇을 해야 하는지 명시

---

## Git Workflow (Git 작업 원칙)

- 하나의 기능 단위가 끝날 때마다 commit한다.
- commit 전에 `git status`, Ruff, pytest를 확인한다.
- 실행하지 않은 기능이나 결과를 commit message에 작성하지 않는다.
- Dataset, 생성 이미지, Weight, Checkpoint를 commit하지 않는다.
- main에 항상 실행 불가능한 중간 상태를 올리지 않는다.
- 큰 기능은 별도 branch에서 개발한 뒤 검토하고 main에 병합한다.
- 각 작업 종료 시 commit 여부와 commit hash를 보고한다.

---

## Sprint Preservation Policy

Every development task must belong to a numbered Sprint.

For every Sprint:

1. Define one objective and one limited implementation scope.
2. Work on a dedicated branch:
   - `sprint/<number>-<short-name>`
3. Create or update:
   - `docs/sprints/SPRINT_<number>_<NAME>.md`
4. Record:
   - objective
   - included scope
   - excluded scope
   - design decisions
   - changed files
   - commands executed
   - actual test results
   - failures and fixes
   - completed items
   - incomplete items
   - known limitations
   - recommended next Sprint
5. Update `docs/sprints/README.md`.
6. Commit only after the acceptance criteria have been checked.
7. Open a Pull Request containing the Sprint summary and verification evidence.
8. Do not overwrite previous Sprint reports.
9. Do not treat Codex conversation history as project documentation.
10. GitHub commits, Pull Requests, Sprint reports, and tags are the source of truth.
11. Do not start the next Sprint before the current Sprint has been reviewed and committed.
12. Do not mix unrelated features into one Sprint.

At task completion, Codex must:

- Review `git diff`.
- Run the relevant tests.
- Update the Sprint documentation.
- Create a commit.
- Attempt push or Pull Request creation when requested and available.
- Accurately report the Git operations that were actually performed.

---

## 요약: Mass Governance Checklist

새로운 작업을 시작할 때마다 확인하세요:

- [ ] **Accuracy**: 실험 결과를 생성 또는 추측하지 않았는가?
- [ ] **Scope**: 하나의 기능만 구현했는가? 불필요한 리팩터링은 없는가?
- [ ] **Dependencies**: 요청받지 않은 무거운 라이브러리는 추가하지 않았는가?
- [ ] **Reproducibility**: 모든 seed를 명시했고 경로를 하드코딩하지 않았는가?
- [ ] **Data Safety**: 민감정보나 대용량 파일을 Git에 추가하지 않았는가?
- [ ] **Verification**: 최소 smoke test를 실행하고 결과를 정확히 보고했는가?
- [ ] **Documentation**: 코드 변경이 있으면 문서도 갱신했는가?

---

**Last Updated**: 2026-07-13  
**Version**: 1.0 (Bootstrap)
