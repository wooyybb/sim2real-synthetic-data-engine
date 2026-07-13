# Sprint 01 Interview Guide - Configuration and Dataset Contract

## 한 문장 설명

Sprint 01에서는 향후 BlenderProc 렌더링, annotation export, dataset validation, training이 같은 기준으로 데이터를 주고받도록 YAML 기반 실험 설정과 합성데이터 한 샘플의 표준 계약을 정의했습니다.

## 문제 정의

YAML 기반 설정이 필요한 이유는 실험 조건을 코드에 흩어놓지 않고 파일로 관리하기 위해서입니다. seed, 출력 디렉터리, device, 렌더링 출력 종류, class 목록을 설정 파일에 두면 같은 실험을 다시 실행하거나 리뷰할 때 조건을 추적하기 쉽습니다.

데이터 구조를 미리 정의해야 하는 이유는 렌더링, annotation export, validation, training 모듈이 서로 다른 형태의 metadata를 기대하면 연결 비용이 커지기 때문입니다. 예를 들어 어떤 모듈은 bbox를 `xyxy`로 보고 다른 모듈은 `xywh`로 보면 변환 위치가 불명확해지고 오류가 늦게 발견됩니다.

모듈마다 서로 다른 데이터 형식을 사용하면 테스트가 어려워지고, 데이터 누수나 annotation mismatch 같은 문제가 validation 단계 이전에 섞일 수 있습니다. 그래서 내부 Dataset Contract를 먼저 만들고 외부 포맷인 COCO나 YOLO는 나중에 exporter가 변환하도록 분리했습니다.

## 구현 내용

- `ProjectConfig`: 실험 이름, seed, output path, device, scene, rendering, randomization 설정을 묶는 top-level config입니다.
- `SceneConfig`: scene profile, 생성 이미지 수, class name 목록, asset directory를 검증합니다.
- `RenderingConfig`: width, height, RGB, depth, instance mask, semantic mask 출력 여부를 검증합니다.
- `RandomizationConfig`: background, lighting, material, camera, sensor noise randomization switch를 보관합니다.
- YAML Loader: `load_config(path: str | Path) -> ProjectConfig`로 YAML 파일을 읽고 schema를 검증합니다.
- `BoundingBox`: `x`, `y`, `width`, `height`의 `xywh` bbox를 표현합니다.
- `CameraMetadata`: 3x3 intrinsic, 4x4 extrinsic matrix를 표현하고 shape와 finite value를 검증합니다.
- `ObjectAnnotation`: object ID, class ID, class name, bbox, visibility, optional pose를 표현합니다.
- `DatasetSample`: sample ID, image size, output path, camera, object annotation list를 하나의 sample contract로 묶습니다.

## 아키텍처에서의 역할

BlenderProc rendering은 나중에 RGB, depth, mask path와 camera matrix, object pose를 생성해 `DatasetSample` 형태로 넘길 수 있습니다. 이때 config loader는 렌더링 해상도, 출력 종류, class 목록을 같은 방식으로 공급합니다.

Annotation export는 내부 `DatasetSample`을 입력으로 받아 COCO나 YOLO 포맷으로 변환하는 역할을 맡게 됩니다. Sprint 01에서는 export 자체를 구현하지 않았고, exporter가 의존할 내부 구조만 고정했습니다.

Dataset validation은 앞으로 실제 파일 존재 여부, image-annotation pair 일치, split integrity를 검사할 수 있습니다. 현재 `DatasetSample`은 파일 경로가 존재하는지 검사하지 않으므로 metadata 생성과 파일 검증 책임이 분리됩니다.

Domain randomization은 같은 class, bbox, mask path 구조를 받아 변형 후 annotation을 갱신하는 모듈로 연결될 수 있습니다. Detector training은 최종적으로 exporter가 만든 YOLO/COCO 데이터셋을 사용하지만, 그 전 단계의 원천 metadata는 이 contract로 유지됩니다.

Evaluation은 학습 결과와 실제 test annotation을 비교할 때 동일한 class ID/name 기준을 재사용할 수 있습니다. 다만 Sprint 01에서는 evaluation logic이나 metric 계산은 구현하지 않았습니다.

## 핵심 코드 설명

Config를 YAML로 분리한 이유는 실험 조건을 코드 변경 없이 바꾸고 기록하기 위해서입니다. 특히 seed, image count, output path, rendering output flag는 실험 재현성에 직접 관련됩니다.

Pydantic을 사용한 이유는 nested schema validation과 JSON-compatible serialization을 짧고 명시적으로 제공하기 때문입니다. 표준 라이브러리의 `dataclasses`만 사용하면 각 필드의 범위, matrix shape, 중복 class name 같은 검증을 직접 작성해야 합니다.

Bounding Box는 `xywh`로 정의했습니다. COCO가 `xywh`를 사용하기도 하고, 렌더링 metadata에서 top-left와 width/height로 object extent를 다루기 쉽기 때문입니다. YOLO export가 필요하면 나중에 center-normalized 형식으로 변환하면 됩니다.

Camera intrinsic은 3x3 matrix로 focal length와 principal point 같은 카메라 내부 파라미터를 담습니다. Extrinsic은 4x4 matrix로 camera pose나 world-to-camera transform을 표현하는 데 쓰입니다. 이번 Sprint에서는 shape와 숫자가 유한한지만 확인하고 물리적 유효성은 검사하지 않았습니다.

파일 존재 검증을 `DatasetSample` 생성 시점에 하지 않는 이유는 metadata가 파일 생성보다 먼저 만들어질 수 있기 때문입니다. 로컬과 Colab, 또는 임시 output directory 간 이동도 있을 수 있으므로 schema validation과 filesystem validation을 분리했습니다.

BBox 경계 검증은 `DatasetSample`의 image `width`, `height`와 각 object의 `bbox`를 함께 보면서 수행합니다. `x + width <= image_width`, `y + height <= image_height` 조건을 만족하지 않으면 validation error가 발생합니다.

JSON-compatible serialization은 문서화와 exporter 연결에 필요합니다. Pydantic의 `model_dump(mode="json")`를 사용하면 `Path` 같은 Python 객체도 JSON으로 기록 가능한 형태로 바뀝니다.

## 직접 구현한 역할

사용자는 전체 Sprint 목표와 검증 기준을 정의했고, Configuration과 Dataset Contract가 향후 어떤 모듈에 연결되어야 하는지 방향을 잡았습니다. Codex를 활용해 반복적으로 코드와 테스트를 생성하고, 생성된 validation rule과 예외 조건을 실제 명령으로 확인했습니다.

구현 과정에서는 정상 입력뿐 아니라 잘못된 YAML, 중복 class name, 잘못된 bbox, 잘못된 matrix shape, NaN 값, 중복 object ID 같은 예외 조건을 테스트했습니다. 또한 아직 구현하지 않은 BlenderProc, COCO/YOLO export, 모델 학습, 성능 측정을 완료된 것처럼 문서화하지 않도록 범위를 제한했습니다.

## 주요 설계 선택과 Trade-off

Pydantic은 표준 라이브러리 직접 검증보다 의존성이 하나 늘어나는 단점이 있습니다. 대신 nested model, type coercion, validation error, JSON serialization을 일관되게 제공해 contract 코드가 단순해졌습니다.

엄격한 schema 검증은 잘못된 설정을 일찍 막아주는 장점이 있지만, 필드 추가 시 모델을 갱신해야 합니다. 이번 Sprint에서는 `extra="forbid"`를 사용해 오타나 문서와 다른 필드를 빨리 발견하도록 했습니다.

파일 존재 검증을 별도 Validator로 분리한 이유는 schema와 I/O 검증의 책임이 다르기 때문입니다. 이 선택은 초기 metadata 생성과 테스트를 가볍게 만들지만, 실제 데이터셋 품질 보장은 다음 Sprint의 Validator가 맡아야 합니다.

COCO 형식에 바로 종속되지 않고 내부 Dataset Contract를 둔 이유는 여러 export target을 지원하기 위해서입니다. 내부 contract를 기준으로 삼으면 COCO, YOLO, CSV 같은 외부 포맷은 adapter처럼 구현할 수 있습니다.

## 예상 면접 질문과 답변

1. YAML 설정을 사용한 이유는 무엇인가요?

   실험 조건을 코드에서 분리해 재현성과 리뷰 가능성을 높이기 위해 사용했습니다. seed, device, output path, image count, rendering output flag 같은 값은 실험마다 바뀔 수 있습니다. YAML로 관리하면 Git diff로 실험 조건 변화를 확인할 수 있고, CLI에서 같은 파일을 다시 로드할 수 있습니다.

2. Dataclass가 아니라 Pydantic을 사용한 이유는 무엇인가요?

   `dataclasses`는 구조 정의에는 좋지만 validation은 대부분 직접 작성해야 합니다. 이 프로젝트는 nested config, bbox bounds, matrix shape, finite value, JSON serialization이 필요했습니다. Pydantic은 이 요구사항을 모델에 가깝게 선언할 수 있어 테스트와 유지보수가 쉬웠습니다.

3. Dataset Contract가 필요한 이유는 무엇인가요?

   렌더링, annotation export, validation, training이 같은 metadata 구조를 공유해야 하기 때문입니다. 내부 contract가 없으면 각 모듈이 서로 다른 key와 bbox convention을 사용해 오류가 늦게 발견될 수 있습니다. Sprint 01에서는 외부 포맷보다 먼저 내부 기준을 고정했습니다.

4. BBox 형식은 왜 `xywh`인가요?

   `xywh`는 top-left 좌표와 폭/높이를 직접 표현해서 이미지 경계 검증이 단순합니다. `x + width`, `y + height`로 이미지 밖으로 나가는지 확인할 수 있습니다. 나중에 COCO export에도 자연스럽고, YOLO가 필요하면 center 기반 normalized 형식으로 변환할 수 있습니다.

5. Camera intrinsic과 extrinsic은 각각 무엇인가요?

   Intrinsic은 focal length, principal point처럼 카메라 내부 특성을 담는 3x3 matrix입니다. Extrinsic은 camera와 world 좌표계 사이의 위치와 방향 변환을 담는 4x4 matrix입니다. 이번 Sprint에서는 물리적으로 정확한 카메라인지까지는 보지 않고 shape와 finite number만 검증했습니다.

6. 잘못된 BBox는 어떻게 검증하나요?

   `BoundingBox` 모델에서 `x`, `y`는 0 이상이고 `width`, `height`는 0보다 커야 합니다. 그 다음 `DatasetSample`이 image width/height를 알고 있으므로 각 bbox가 이미지 경계를 넘지 않는지 확인합니다. 경계를 넘으면 Pydantic validation error가 발생합니다.

7. 경로가 실제로 존재하는지는 왜 여기서 검사하지 않나요?

   `DatasetSample`은 schema contract이지 dataset integrity checker가 아닙니다. 렌더링 metadata가 먼저 생성되고 파일은 나중에 이동되거나 동기화될 수 있습니다. 실제 파일 존재와 image-annotation pair 검사는 다음 Sprint의 Dataset Validator 책임으로 분리했습니다.

8. BlenderProc 출력은 이 구조에 어떻게 연결하나요?

   BlenderProc가 RGB, depth, instance mask, semantic mask 파일과 camera matrix, object pose를 생성하면 그 결과를 `DatasetSample`에 채울 수 있습니다. Config는 렌더링 해상도와 출력 종류를 미리 제공합니다. 이번 Sprint에서는 BlenderProc 실행 코드는 구현하지 않고 연결될 contract만 만들었습니다.

9. COCO Export 시 어떤 변환이 필요한가요?

   내부 `DatasetSample`의 `objects`를 COCO의 images, annotations, categories 구조로 펼쳐야 합니다. BBox는 이미 `xywh`라 COCO bbox와 잘 맞지만, image ID와 category ID 매핑은 exporter에서 관리해야 합니다. Mask polygon이나 RLE는 아직 contract에 없으므로 추후 Sprint에서 확장해야 합니다.

10. Codex를 사용하면서 본인이 직접 검증한 부분은 무엇인가요?

   사용자는 Sprint 범위와 acceptance criteria를 정의했고, Codex가 생성한 코드에 대해 테스트 명령을 실제로 실행해 결과를 확인했습니다. 정상 config load, invalid config, bbox/matrix validation, CLI 실행 결과, Ruff 검사를 확인했습니다. 실패한 부분도 숨기지 않고 Sprint 문서에 기록했습니다.

## 설명 길이별 답변

### 30초 설명

Sprint 01에서는 Sim2Real 파이프라인의 기반이 되는 YAML config schema와 DatasetSample contract를 만들었습니다. 설정은 `load_config`로 검증하고, 데이터 샘플은 bbox, camera, object annotation을 Pydantic 모델로 검증합니다. 아직 렌더링이나 COCO/YOLO export는 구현하지 않았고, 다음 단계에서 이 contract를 기준으로 Validator와 exporter를 붙일 계획입니다.

### 1분 설명

이 Sprint의 목표는 렌더링, annotation export, validation, training이 같은 데이터 구조를 쓰도록 기반을 잡는 것이었습니다. YAML config에는 experiment name, seed, output path, device, scene, rendering, randomization 설정을 넣고 `load_config`에서 명확한 오류로 검증합니다. DatasetSample은 RGB/depth/mask path, camera intrinsic/extrinsic, object annotation, bbox를 포함하며 bbox가 이미지 경계를 넘지 않도록 검사합니다. 파일 존재 여부는 schema 생성 시점이 아니라 미래 Dataset Validator에서 검사하도록 분리했습니다.

### 3분 설명

Sprint 01에서는 실제 렌더링이나 학습을 시작하기 전에 파이프라인의 계약을 먼저 정의했습니다. 첫 번째는 YAML 기반 experiment configuration입니다. `ProjectConfig`, `SceneConfig`, `RenderingConfig`, `RandomizationConfig`를 만들고, `load_config`가 파일 없음, YAML 문법 오류, top-level mapping 오류, schema validation 실패를 사용자 정의 오류로 처리하게 했습니다.

두 번째는 DatasetSample contract입니다. 한 sample이 어떤 이미지 크기와 경로를 갖고, camera intrinsic/extrinsic matrix가 어떤 shape인지, object annotation이 어떤 ID와 class, bbox, visibility, pose를 가져야 하는지를 Pydantic 모델로 정의했습니다. BBox는 `xywh` 기준이고 `DatasetSample` validation에서 이미지 경계를 넘지 않도록 확인합니다.

중요한 설계 선택은 파일 존재 검증을 여기서 하지 않는 것입니다. 파일이 아직 생성 전이거나 다른 환경으로 이동될 수 있으므로 schema validation은 데이터 구조만 보고, 실제 파일 존재와 split integrity는 다음 Sprint의 Dataset Validator로 분리했습니다. 또한 COCO나 YOLO에 바로 종속되지 않고 내부 contract를 둬서 나중에 여러 exporter를 붙일 수 있게 했습니다.

## 과장하면 안 되는 부분

- 아직 BlenderProc 렌더링을 구현하지 않았습니다.
- 아직 COCO 또는 YOLO Export를 구현하지 않았습니다.
- 아직 실제 합성데이터를 생성하지 않았습니다.
- 아직 모델을 학습하거나 성능을 측정하지 않았습니다.
- 현재 구현은 Configuration과 Dataset Contract 기반입니다.

## 다음 Sprint와의 연결

다음 Sprint에서는 Dataset Validator를 구현하는 것이 자연스럽습니다. 구체적으로는 `DatasetSample` metadata가 가리키는 파일 존재 여부, image-annotation pair 일치, bbox와 실제 이미지 크기 일치, train/val/test split integrity를 검사하는 기능이 필요합니다. 그 다음 단계에서 BlenderProc output을 `DatasetSample`로 변환하고, 이후 COCO/YOLO exporter를 구현할 수 있습니다.
