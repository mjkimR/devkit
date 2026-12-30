---
sources:
  CAP-COLL-work-scope-registry: null
  UC-run-parallel-work-safely: null
title: 협업
translated_from: en/areas/collaboration.md@bec14dc6bc43c52d
---

# 협업

<!-- handbook:provenance -->
> 소스 커밋 `dcbf48eec3e8` 기준 devkit `v0.4.0` 스냅숏이며 2026-12-30에 생성되었습니다. 내용이 다르면 `docs/`의 Living Spec이 우선하며, 이 페이지는 다음 갱신 전까지 바뀌지 않습니다.
<!-- /handbook:provenance -->

[핸드북](../README.md)

작업 범위 관찰(Work scope observation)로 여러 활동이 같은 문서나 코드를 다루는지 확인합니다.
Host는 [병렬 작업을 계획할 때](../journeys/run-parallel-work-safely.md) 필요한 근거를 수집합니다.
작업자는 평소처럼 자신이 맡은 파일을 편집하면 됩니다.

## Host가 확인할 수 있는 범위

```sh
uv run devkit spec scope collect
uv run devkit spec scope collect --base main --fetch origin --format json
```

실행할 때마다 세 가지 출처를 함께 비교합니다.

- **생성 기록.** 등록 대상인 연결된 작업 워크트리(Task worktree)에서 `devkit spec new`와
  `devkit spec proposal handoff`는 초기 범위를 기록합니다. 기록에 실패해도 생성 결과는 유지됩니다.
  이 기록에는 이후 작업이 반영되지 않습니다.
- **브랜치.** 로컬과 원격 추적 `plan-*`, `dev-*` 브랜치에서 커밋된 변경을 확인합니다.
  두 번째 예시는 설정된 원격 저장소의 추적 브랜치를 갱신합니다. `--fetch`를 생략하면 로컬에 저장된 참조를 사용합니다.
  여러 컴퓨터에서 협업할 때는 범위 선언과 변경을 푸시해 리뷰할 수 있게 하십시오. 각 컴퓨터의 미공개 변경은 다른 곳에서 볼 수 없습니다.
- **접근 가능한 [워크트리](worktree.md).** 선언과 커밋한 경로, 스테이징한 경로, 스테이징하지 않은 경로, 미추적 경로를 확인합니다.
  관찰 시점이 서로 달라 수집 도중 변경이 생기면 일부 결과가 빠질 수 있습니다.

## 결과 읽기

각 `[PAIR]`와 그 아래 `[EVIDENCE]`의 경로를 확인하십시오. JSON의 `summary.current_overlapping`은
지금 범위가 겹치는 관찰 쌍의 수입니다. 값이 0이면 `coverage`와 `comparisons_complete`도 확인하십시오.
범위 수집은 기록이나 소유자 토큰을 변경하지 않습니다. 결과가 쓰기 권한을 부여하지도 않습니다.

## 레지스트리 관리하기

기본적으로 연결된 워크트리는 Git 공통 디렉터리 아래 `devkit-spec-scope/`를 공유합니다.
별도로 복제한 저장소에는 각자의 레지스트리가 있습니다. `[tool.spec.scope]`에서 `shared_path`, `namespace`와 잠금 대기 시간을 설정할 수 있습니다.

작업이 정상적으로 끝나면 해당 기록도 정리됩니다. 중단한 작업의 등록을 해제하려면 해당 워크트리에서
`uv run devkit spec scope release`를 실행하십시오. 워크트리가 사라진 뒤에도 기록이 남았다면
`uv run devkit spec scope sweep` 결과를 확인한 다음 `--apply`를 추가하십시오.
정리 도중 바뀐 기록은 그대로 두고 `SPEC_SCOPE_STALE_REVISION`을 표시합니다.

## 출처

- [CAP-COLL-work-scope-registry](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/collaboration/CAP-COLL-work-scope-registry.md) (영어 원문)
- [UC-run-parallel-work-safely](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/usecases/collaboration/UC-run-parallel-work-safely.md) (영어 원문)
