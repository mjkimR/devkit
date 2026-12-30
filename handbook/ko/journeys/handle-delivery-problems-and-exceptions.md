---
sources:
  CAP-DLV-delivery-workflows: null
  CAP-DLV-workflow-envelopes: null
  CAP-WT-task-worktrees: null
  UC-handle-delivery-problems-and-exceptions: null
title: 전달 문제와 예외 처리하기
translated_from: en/journeys/handle-delivery-problems-and-exceptions.md@a6c8fc9d7d475e2a
---

# 전달 문제와 예외 처리하기

<!-- handbook:provenance -->
> 소스 커밋 `dcbf48eec3e8` 기준 devkit `v0.4.0` 스냅숏이며 2026-12-30에 생성되었습니다. 내용이 다르면 `docs/`의 Living Spec이 우선하며, 이 페이지는 다음 갱신 전까지 바뀌지 않습니다.
<!-- /handbook:provenance -->

[핸드북](../README.md)

합의한 목표와 범위, 계약을 지키는 방법이 여럿이면 에이전트가 선택과 이유를 기록하고 계속 진행합니다.
선택적인 개선은 피드백으로 남깁니다. 합의를 벗어나야 하는 경우 통합 전에 멈춥니다.
세션에서는 문제를 대화로 보고합니다. 유닛(Unit)에서는 아래 절차로 근거를 남깁니다.

버그를 수정하다 보면 애초에 생기면 안 되는 상태가 작업 경계 밖의 코드에서 만들어지는 경우가 있습니다.
유닛에서는 수정이 허용된 인접 파일로 충분하고 `characterize` 단계에서 정한 범위와 계약이 그대로라면 범위 확장을 기록하고 고칩니다.
그 범위가 달라지면 `characterize`로 돌아갑니다. 그 밖의 경우에는 문제로 기록합니다.

SDD 명령이 `TASK_APPROACH_UNRESOLVED`를 반환하면 원래 작업 ID와 근거를 복구한 뒤 다시 시도하십시오.
`SPEC_LIFECYCLE_INACTIVE`가 나오면 작업 자체가 `adaptive-dev`인지, 기본값이 `adaptive-dev`인 프로젝트에서
SDD 작업 재개 정보를 빠뜨렸는지 확인하십시오. 적응형 작업은 유닛을 만들지 않고 해당 절차로 이어 갑니다.

## 문제 기록하기

실행자는 원인과 시도한 방법, 권장 복구 방안을 해당 실행의 작업자 엔벨로프(Envelope)에 기록합니다.
실제 단계(Stage)와 작업 강도를 사용하십시오.

```sh
uv run devkit workflow envelope worker --unit <dir> --stage <stage> --effort <effort> \
  --problem "<cause>" --tried "<attempt>" --recovery "<recommended recovery>"
```

완료하지 못한 작업과 엔벨로프를 함께 커밋하십시오. 기록이나 커밋에 실패하면 체크아웃을 보존하십시오.
Host가 복구할 수 있도록 마지막 커밋, 변경된 경로, 시도한 명령과 누락된 기록을 보고합니다.

## 보류 상태 확인하기

소스 체크아웃에서 `uv run devkit workflow envelope check --unit <dir>`을 실행하십시오.
`[BLOCKED]`는 문제나 형식이 잘못된 작업자 기록을 가리킵니다. `[PENDING_QUESTION]`은 답변이 필요한 질문을 뜻합니다.
미해결 문제는 해당 단계부터 게이트(Gate) 통과와 인계를 막습니다.
Host가 병합 승인 전에 보류 상태를 확인합니다. 통합 명령 자체는 엔벨로프를 읽지 않습니다.

## 해결하고 재개하기

합의한 범위 안에서 원인을 해결한 사람이나 에이전트가 해결 기록을 작성하고 수정과 함께 커밋합니다.
실제로 문제를 보고한 파일을 지정하십시오.

```sh
uv run devkit workflow envelope resolution --unit <dir> --resolves worker-01.yaml --summary "<what fixed it>"
uv run devkit workflow envelope check --unit <dir>
```

복구에 실패하면 문제를 열린 상태로 둡니다. 검사에서 보류가 해제되면 현재 단계에서 재개합니다.
재시도 한도 초과, 도구 오류, 미해결 충돌로 사용자 개입이 필요하면 `exception` 단계에 들어갑니다.
사용자가 원인을 처리한 뒤 워크플로(Workflow)는 예외가 발생한 단계로 돌아갑니다.

합의를 바꿔야 한다면 새 초안 작성, 대체, 포기 중 하나를 결정하십시오.
피드백을 보존하고 베이스에 종료를 기록한 뒤 [브랜치를 폐기합니다](resolve-stale-activity-branches.md).
**반영 후** 최종 검사에 실패하면 완료한 Git 작업을 유지하고 합의한 범위에서 대상을 수정해 다시 검사하십시오.

## 출처

- [UC-handle-delivery-problems-and-exceptions](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/usecases/delivery/UC-handle-delivery-problems-and-exceptions.md) (영어 원문)
- [CAP-DLV-delivery-workflows](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-delivery-workflows.md) (영어 원문)
- [CAP-DLV-workflow-envelopes](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-workflow-envelopes.md) (영어 원문)
- [CAP-WT-task-worktrees](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/worktree/CAP-WT-task-worktrees.md) (영어 원문)
