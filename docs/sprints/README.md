# Sprint Reports

이 디렉터리는 각 Sprint의 목표, 범위, 검증 결과, Git 보존 상태를 기록합니다. Codex 대화 기록이 아니라 Git commit, Pull Request, Sprint report, tag를 프로젝트의 source of truth로 사용합니다.

## Numbering

- Sprint 번호는 두 자리 숫자를 사용합니다.
- 파일명은 `SPRINT_<number>_<NAME>.md` 형식을 사용합니다.
- 이전 Sprint 문서는 덮어쓰지 않습니다.

## Branches

- 개인 프로젝트의 기본 개발 branch는 `main`입니다.
- 사용자가 별도로 요청하지 않는 한 Sprint마다 새 branch를 만들지 않습니다.
- 코드가 불안정하거나 대규모 변경이 필요한 경우에만 별도 branch 사용을 제안합니다.
- 사용자의 명시적인 승인 없이 branch를 자동 생성하지 않습니다.

## Commits, Pull Requests, and Tags

- acceptance criteria 확인 후 commit합니다.
- Pull Request에는 Sprint 요약과 검증 증거를 포함합니다.
- merge 후 필요한 경우 Sprint tag를 생성합니다.
- 실행하지 않은 기능이나 결과를 commit message, PR, tag에 기록하지 않습니다.

## Done Definition

Sprint 완료 상태는 다음 조건을 만족해야 합니다.

- Sprint 목표와 범위가 문서화됨
- Interview Guide가 문서화됨
- 포함/제외 범위가 명확함
- 변경 파일과 설계 결정이 기록됨
- 실제 실행한 명령과 결과가 기록됨
- 실패와 수정 사항이 기록됨
- 알려진 한계와 다음 Sprint 권장 사항이 기록됨
- commit, push, tag 상태가 기록됨

## Sprint List

| Sprint | Name                               | Status    | Commit         | Tag                               |
| ------ | ---------------------------------- | --------- | -------------- | --------------------------------- |
| 00     | Repository Bootstrap               | Completed | Git history 참조 | sprint-00-bootstrap               |
| 01     | Configuration and Dataset Contract | Completed | Git history 참조 | sprint-01-config-dataset-contract |
