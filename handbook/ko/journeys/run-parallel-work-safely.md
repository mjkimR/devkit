---
sources:
  CAP-COLL-work-scope-registry: null
  CAP-DLV-project-policy: null
  CAP-WT-task-worktrees: null
  UC-run-parallel-work-safely: null
title: 병렬 작업 안전하게 실행하기
translated_from: en/journeys/run-parallel-work-safely.md@79d9e6e5224c3e0e
---

# 병렬 작업 안전하게 실행하기

<!-- handbook:provenance -->
> 소스 커밋 `dcbf48eec3e8` 기준 devkit `v0.4.0` 스냅숏이며 2026-12-30에 생성되었습니다. 내용이 다르면 `docs/`의 Living Spec이 우선하며, 이 페이지는 다음 갱신 전까지 바뀌지 않습니다.
<!-- /handbook:provenance -->

[핸드북](../README.md)

두 제안이 같은 파서를 바꾸더라도 각 에이전트가 자기 제안서만 편집한다면 계획을 동시에 세울 수 있습니다.
두 번째 작업이 첫 번째 결과를 바탕으로 시작하도록 인계와 구현은 순서대로 진행하십시오.

## 활동 비교하기

1. `devkit-development`가 설치되어 있으면 작업별로 해당 작업의 재개용 JSON을 `context`에 담아
   `uv run devkit spec policy --task-context "$context"`로 정책을 확인합니다.
   각 활동에 별도의 [작업 워크트리(Task worktree)](../areas/worktree.md)를 배정합니다.
   베이스의 초안은 `plan-*` 또는 `dev-*` 출처가 생기면 관찰할 수 있습니다.
2. 작업을 배정하기 전에 `uv run devkit spec scope collect`를 실행하고, 작업이 달라지면 다시 실행합니다.
   겹치는 경로마다 출처와 `horizon`을 살펴봅니다.
3. `current`로 겹치는 활동은 한 번에 하나씩 진행합니다. 계획 중에 실제로 편집한 경로도 여기에 포함됩니다.
   `future`로만 겹치면 적어도 한쪽에서는 해당 경로가 계획상의 선언이나 후보에 머물러 있습니다.
   각자 편집할 파일이 겹치지 않으면 계획을 병행하되, 인계 전에는 이 겹침도 `current`로 취급합니다.

## 누락된 정보 확인하기

`SPEC_SCOPE_COLLECTION_PARTIAL`이 표시되어도 수집한 결과는 유효합니다.
작업을 병행하기 전에 경로를 찾지 못한 선언, 누락된 베이스, 읽을 수 없는 출처를 확인하십시오.
비교하지 못한 쌍에도 겹치는 경로가 있을 수 있습니다.
`SPEC_SCOPE_COLLECTION_FAILED`가 표시되면 안내된 접근 또는 크기 문제를 해결하고 다시 수집하십시오.

첫 작업이 반영되면 정리 결과를 확인하고 [작업 범위 정보](../areas/collaboration.md)를 갱신한 뒤 다음 활동을 시작하십시오.

## 출처

- [UC-run-parallel-work-safely](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/usecases/collaboration/UC-run-parallel-work-safely.md) (영어 원문)
- [CAP-COLL-work-scope-registry](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/collaboration/CAP-COLL-work-scope-registry.md) (영어 원문)
- [CAP-DLV-project-policy](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-project-policy.md) (영어 원문)
- [CAP-WT-task-worktrees](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/worktree/CAP-WT-task-worktrees.md) (영어 원문)
