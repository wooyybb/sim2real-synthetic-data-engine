# assets/

## 목적

3D asset, 모델, 텍스처 등의 라이선스 및 관리 문서를 저장하는 디렉터리입니다.

## 🚫 주의사항

**실제 3D 모델 파일(`.blend`, `.obj`, `.fbx`, 텍스처 등)은 이 디렉터리에 저장하지 마세요.**

대신:
- `.gitignore`에서 제외
- 로컬에만 저장
- 라이선스 정보만 이 디렉터리에 문서화

## 구조

```
assets/
├── README.md                    # 이 문서
├── LICENSES.md                  # 모든 asset의 라이선스 정보
├── sources.json                 # Asset 메타데이터 (JSON)
└── download_assets.sh           # Asset 다운로드 스크립트 (선택)
```

## LICENSES.md 예시

```markdown
# 3D Assets & Models License Information

## Scene: simple_cube.blend
- **Name**: Simple Cube Scene
- **Source**: Custom created
- **License**: TBD (owned by project)
- **Commercial Use**: Internal only (Phase 1)
- **Redistribution**: Not allowed without permission

## Model: YCB Cube
- **Name**: YCB Standard Cube
- **Source**: YCB Object Dataset
- **URL**: https://www.ycbbenchmarks.com/
- **License**: CC-BY-SA 4.0
- **Commercial Use**: ✓ Allowed
- **Redistribution**: ✓ Allowed (with attribution)

## Texture: Wood Floor
- **Name**: Wood Floor Texture
- **Source**: Textures.com (via Sketchfab)
- **URL**: https://sketchfab.com/...
- **License**: CC-BY 4.0
- **Commercial Use**: ✓ Allowed
- **Redistribution**: ✓ Allowed (with attribution)

## Pretrained Model: YOLOv8
- **Name**: YOLOv8n (nano)
- **Source**: Ultralytics
- **License**: AGPL v3
- **Commercial Use**: ⚠️ AGPL-restricted (see legal review)
- **Redistribution**: Not directly (download from official source)
```

## sources.json 예시

```json
{
  "assets": [
    {
      "id": "simple_cube_scene",
      "type": "blender_scene",
      "name": "Simple Cube Scene",
      "file": "simple_cube.blend",
      "format": "Blender",
      "source": "custom",
      "license": "TBD",
      "commercial_use": "internal_only",
      "notes": "Contains 1 cube object and basic lighting setup"
    },
    {
      "id": "ycb_cube",
      "type": "3d_model",
      "name": "YCB Standard Cube",
      "file": "ycb_cube.obj",
      "format": "OBJ",
      "source": "ycb_dataset",
      "source_url": "https://www.ycbbenchmarks.com/",
      "license": "CC-BY-SA 4.0",
      "commercial_use": "allowed",
      "notes": "Standard YCB cube with known dimensions"
    }
  ]
}
```

## Git 추적 원칙

### ✅ Git에 추적할 수 있는 항목
- `assets/README.md`: 이 문서
- `assets/LICENSES.md`: 라이선스 정보
- `assets/sources.json`: 메타데이터
- `assets/download_assets.sh`: 다운로드 스크립트

### 🚫 Git에 추가하지 말 것
- 모든 3D 모델 파일 (`.blend`, `.obj`, `.fbx`, `.gltf`)
- 텍스처 파일 (`.png`, `.jpg`, `.exr`)
- Pretrained weight (`.pt`, `.pth`, `.bin`)

## Asset 다운로드 및 관리

### 공개 Asset 다운로드 스크립트 예시

```bash
#!/bin/bash
# assets/download_assets.sh

set -e

ASSET_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CACHE_DIR="${ASSET_DIR}/.cache"

mkdir -p "$CACHE_DIR"

# YCB Cube
if [ ! -f "$CACHE_DIR/ycb_cube.obj" ]; then
    echo "Downloading YCB Cube..."
    wget -q https://ycbbenchmarks.com/models/ycb_cube.obj -O "$CACHE_DIR/ycb_cube.obj"
fi

# Blender Scene (custom, assumed to be local)
if [ ! -f "$CACHE_DIR/simple_cube.blend" ]; then
    echo "ERROR: simple_cube.blend not found."
    echo "Please create or copy the Blender file to $CACHE_DIR/"
    exit 1
fi

echo "All assets ready in $CACHE_DIR/"
```

사용:
```bash
bash assets/download_assets.sh
```

## 공개 배포 시 라이선스 검증 체크리스트

공개 전 다음을 검수하세요:

- [ ] 모든 3D asset의 라이선스 확인됨
- [ ] 상업적 사용 권한 있음 (또는 내부용 명시)
- [ ] 재배포 가능한 라이선스인가?
- [ ] Attribution 요구사항 만족했는가?
- [ ] GPL/AGPL 호환성 검토됨 (YOLOv8 AGPL)
- [ ] 법무팀 검수 완료 (적용 시)

---

**Last Updated**: 2026-07-13
