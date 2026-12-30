---
sources:
  CAP-DIST-sync-and-transactions: null
  CAP-DLV-backlog-and-milestones: null
  CAP-DLV-delivery-workflows: null
  CAP-DLV-project-policy: null
  CAP-DLV-spec-bundles: null
  CAP-HARN-agent-guidance: null
  CAP-WT-task-worktrees: null
  UC-route-development-intent: null
title: 개발 요청 라우팅하기
translated_from: en/journeys/route-development-intent.md@33102b41a9d17702
---

# 개발 요청 라우팅하기

<!-- handbook:provenance -->
> 소스 커밋 `dcbf48eec3e8` 기준 devkit `v0.4.0` 스냅숏이며 2026-12-30에 생성되었습니다. 내용이 다르면 `docs/`의 Living Spec이 우선하며, 이 페이지는 다음 갱신 전까지 바뀌지 않습니다.
<!-- /handbook:provenance -->

[핸드북](../README.md)

원하는 결과를 설명하면 프로젝트의 기본 개발 방식(Development approach)을 따릅니다.
기본값은 `sdd`이며 `uv run devkit config show`로 확인할 수 있습니다.
새 작업 하나에만 SDD를 적용하려면 `/spec <intent>`를, [아이디어 발전시키기](advance-an-idea.md)를 따르려면
`/adaptive-dev <intent>`를 사용합니다. 두 명령 모두 프로젝트 기본값을 유지합니다.

Host는 `uv run devkit config task-approach`로 개발 방식을 한 번 정하고 작업 ID, 개발 방식과 선택 근거를 함께 보관합니다.
기본값이 바뀌어도 후속 작업은 처음 정한 방식을 따릅니다. 원래 작업을 식별할 수 없다면 근거를 복구한 뒤 재개합니다.
SDD를 사용할 때는 `devkit-development` 설치 여부와 `development`, `docs` 자산의 동기화 상태를 확인합니다.
이어서 `uv run devkit get-context development`로 공통 지침을 불러오고 `.devkit/managed/development/context/sdd.md`를 읽습니다.

## 워크플로(Workflow) 선택하기

새 SDD 요청을 받으면 Host는 요청한 작업과 범위에 맞는 플레이북을 찾습니다.
후보가 있으면 사용자가 선택하거나 거절할 수 있습니다. 읽기 전용이라고 명시되지 않은 플레이북을 제안하면 에이전트는 사용자가 답할 때까지 브랜치·유닛(Unit) 생성과 파일 편집을 보류합니다.
같은 작업의 후속 요청에서는 검색을 건너뜁니다.

예시의 `context`에는 검증한 작업 재개 JSON을 담습니다. `mode=continue`, 원래 `task_id`, `state=active`와
`evidence`에 담긴 작업 기록이 포함됩니다. 프로젝트 기본값이 SDD여도 이 값을 전달합니다.

Host는 `uv run devkit spec policy --task-context "$context"`로 정책을 확인하고 합의된 계약에 어긋나는 결함을 `bugfix`, 그 밖의 작업을 `feature`로 분류합니다.
이어서 계획 깊이, 실행 모드와 투입 수준을 설명합니다.

| 무엇을 결정해야 하나요? | 진행 경로 |
| --- | --- |
| 범위가 정해진 변경에 필요한 결정이 끝났습니다. | `session`은 유닛 없이 대화에 합의 내용을 남깁니다. |
| 방향이 분명하고 설계나 계약을 기록으로 남겨야 합니다. | `spec`은 `dev-<slug>`에서 스펙 번들을 만듭니다. |
| 방향을 정해야 합니다. | `proposal`은 [제안 계획(Proposal Planning)](plan-and-hand-off-a-proposal.md)을 위한 초안을 만듭니다. |

요청으로 허용한 작업 범위는 합의한 내용까지입니다. 결정이 필요한 항목은 Host가 관련 작업 전에 질문합니다.
수락, 인계와 통합 승인은 각각의 정책을 따릅니다.

## 스펙 따라가기

기능을 개발할 때 Host는 `dev-<slug>` 브랜치를 만들고 그곳에서 `uv run devkit spec new <slug> --task-context "$context"`를 실행합니다.
`specs/<YYYY-MM>/<YYYYMMDD>-<slug>/`에 만드는 번들에는 `spec.md`, `plan.md`, `tasks.md`가 들어갑니다.
결함을 수정할 때는 `uv run devkit spec new <slug> --task-kind bugfix --task-context "$context"`로 `spec.md`만 만듭니다.
`reproduce` 단계(Stage)를 마치려면 재현 결과를 기록해야 합니다.
`uv run devkit workflow next --unit <dir>`로 현재 단계와 남은 검사를 확인합니다.

`worktree=required`인 프로젝트에서는 스펙과 제안 작업에 별도 작업 워크트리(Task worktree)를 사용합니다.
`auto`이면 관련 없는 변경이 있거나 다른 작업이 진행 중이거나 사용자가 요청할 때 분리합니다.
세션 도중 계약 변경이 필요해지면 에이전트는 기존 작업을 유지하고 프로젝트의 `depth_escalation` 정책에 따라 깊이를 `spec`으로 올립니다.

## 나중에 할 작업 등록하기

작업을 미루면 Host가 요청과 그 이유를 저장소에 중립 요청(Neutral request)으로 저장합니다.
아직 작업이나 개발 방식이 정해지지 않은 상태이므로 SDD와 적응형 개발(Adaptive development)이 하나의 백로그를 함께 사용합니다.
다시 검토할 조건을 정했다면 그 조건이 충족될 때까지 요청을 보류합니다.
제안 계획에 쓸 정식 초안도 같은 백로그에서 대기합니다.
`uv run devkit docs list proposal spec --all-namespaces -n 0`을 실행하면 작업을 인수하지 않고 요청, 초안과 스펙을 조회할 수 있습니다.

진행 중인 작업이 없으면 `/spec-next`가 선행 조건을 확인하고 시작할 수 있는 요청이나 초안을 추천합니다.
진행 중이거나 일시 중지된 적응형 작업은 원래 작업으로 이어 갑니다.

요청을 인수할 때 Host는 현재 기본값이나 사용자가 명시한 진입점에 따라 개발 방식을 한 번 정합니다.
개발을 시작하기 전에 인수 내용을 하나의 변경으로 게시합니다. 다른 사람이 먼저 인수했다면 담당자를 알리고 멈춥니다.
적응형 개발로 인수하면 [작업 공간을 만들고](advance-an-idea.md#대기-중인-요청을-인수하거나-되돌리기),
SDD로 인수하면 [요청을 정식 초안으로 바꿉니다](plan-and-hand-off-a-proposal.md#초안부터-리뷰까지).

작업 종류가 섞여 있거나 목표별로 검증, 배포와 롤백을 따로 할 수 있으면 Host가 분할을 제안하고 사용자가 결정합니다.
예를 들어 파서 결함 수정과 독립적인 검색 기능은 초안 두 개로 나눌 수 있습니다.
롤백 단위가 하나인 마이그레이션은 여러 작업 묶음(Task wave)에 걸쳐도 한 제안으로 유지할 수 있습니다.

## 출처

- [UC-route-development-intent](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/usecases/delivery/UC-route-development-intent.md) (영어 원문)
- [CAP-DLV-project-policy](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-project-policy.md) (영어 원문)
- [CAP-DLV-delivery-workflows](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-delivery-workflows.md) (영어 원문)
- [CAP-DLV-spec-bundles](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-spec-bundles.md) (영어 원문)
- [CAP-DLV-backlog-and-milestones](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-backlog-and-milestones.md) (영어 원문)
- [CAP-HARN-agent-guidance](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/harness/CAP-HARN-agent-guidance.md) (영어 원문)
- [CAP-WT-task-worktrees](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/worktree/CAP-WT-task-worktrees.md) (영어 원문)
- [CAP-DIST-sync-and-transactions](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/distribution/CAP-DIST-sync-and-transactions.md) (영어 원문)
