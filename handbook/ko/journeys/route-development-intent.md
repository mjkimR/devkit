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
translated_from: en/journeys/route-development-intent.md@634504fe8ca66c50
---

# 개발 요청 라우팅하기

<!-- handbook:provenance -->
> 소스 커밋 `a1fea1ae8816` 기준 devkit `v0.2.0` 스냅숏이며 2026-12-12에 생성되었습니다. 내용이 다르면 `docs/`의 Living Spec이 우선하며, 이 페이지는 다음 갱신 전까지 바뀌지 않습니다.
<!-- /handbook:provenance -->

[핸드북](../README.md)

원하는 결과를 설명하거나 `/spec <intent>`를 사용합니다. `devkit-spec`을 설치하고 `spec` 번들을 동기화했다면
Host가 먼저 `uv run devkit config show`를 확인합니다. 공유 개발 방식(Development approach)의 기본값은 `sdd`입니다.
`adaptive-dev`이면 [아이디어 발전시키기](advance-an-idea.md)를 따릅니다. 기존 SDD 기록의 검사는 유지됩니다.

## 워크플로(Workflow) 선택하기

새 SDD 요청을 받으면 Host는 요청한 작업과 범위에 맞는 플레이북을 찾습니다.
후보가 있으면 사용자가 선택하거나 거절할 수 있습니다. 읽기 전용이라고 명시되지 않은 플레이북을 제안하면 에이전트는 사용자가 답할 때까지 브랜치·유닛(Unit) 생성과 파일 편집을 보류합니다.
같은 작업의 후속 요청에서는 검색을 건너뜁니다.

Host는 `uv run devkit spec policy`로 정책을 확인하고 합의된 계약에 어긋나는 결함을 `bugfix`, 그 밖의 작업을 `feature`로 분류합니다.
이어서 계획 깊이, 실행 모드와 투입 수준을 설명합니다.

| 무엇을 결정해야 하나요? | 진행 경로 |
| --- | --- |
| 범위가 정해진 변경에 필요한 결정이 끝났습니다. | `session`은 유닛 없이 대화에 합의 내용을 남깁니다. |
| 방향이 분명하고 설계나 계약을 기록으로 남겨야 합니다. | `spec`은 `dev-<slug>`에서 스펙 번들을 만듭니다. |
| 방향을 정해야 합니다. | `proposal`은 [제안 계획(Proposal Planning)](plan-and-hand-off-a-proposal.md)을 위한 초안을 만듭니다. |

요청으로 허용한 작업 범위는 합의한 내용까지입니다. 결정이 필요한 항목은 Host가 관련 작업 전에 질문합니다.
수락, 인계와 통합 승인은 각각의 정책을 따릅니다.

## 스펙 따라가기

기능을 개발할 때 Host는 `dev-<slug>` 브랜치를 만들고 그곳에서 `uv run devkit spec new <slug>`를 실행합니다.
`specs/<YYYY-MM>/<YYYYMMDD>-<slug>/`에 만드는 번들에는 `spec.md`, `plan.md`, `tasks.md`가 들어갑니다.
결함을 수정할 때는 `uv run devkit spec new <slug> --task-kind bugfix`로 `spec.md`만 만듭니다.
`reproduce` 단계(Stage)를 마치려면 재현 결과를 기록해야 합니다.
`uv run devkit workflow next --unit <dir>`로 현재 단계와 남은 검사를 확인합니다.

`worktree=required`인 프로젝트에서는 스펙과 제안 작업에 별도 작업 워크트리(Task worktree)를 사용합니다.
`auto`이면 관련 없는 변경이 있거나 다른 작업이 진행 중이거나 사용자가 요청할 때 분리합니다.
세션 도중 계약 변경이 필요해지면 에이전트는 기존 작업을 유지하고 프로젝트의 `depth_escalation` 정책에 따라 깊이를 `spec`으로 올립니다.

## 나중에 할 작업 등록하기

미룬 작업은 저장소에 제안 초안으로 남깁니다. 진행 중인 작업이 없으면 `/spec-next`가 선행 조건을 확인하고 시작할 수 있는 초안을 추천합니다.
작업 종류가 섞여 있거나 목표별로 검증, 배포와 롤백을 따로 할 수 있으면 Host가 분할을 제안하고 사용자가 결정합니다.
예를 들어 파서 결함 수정과 독립적인 검색 기능은 초안 두 개로 나눌 수 있습니다.
롤백 단위가 하나인 마이그레이션은 여러 작업 묶음(Task wave)에 걸쳐도 한 제안으로 유지할 수 있습니다.

## 출처

- [UC-route-development-intent](https://github.com/mjkimR/devkit/blob/v0.2.0/docs/usecases/delivery/UC-route-development-intent.md) (영어 원문)
- [CAP-DLV-project-policy](https://github.com/mjkimR/devkit/blob/v0.2.0/docs/capabilities/delivery/CAP-DLV-project-policy.md) (영어 원문)
- [CAP-DLV-delivery-workflows](https://github.com/mjkimR/devkit/blob/v0.2.0/docs/capabilities/delivery/CAP-DLV-delivery-workflows.md) (영어 원문)
- [CAP-DLV-spec-bundles](https://github.com/mjkimR/devkit/blob/v0.2.0/docs/capabilities/delivery/CAP-DLV-spec-bundles.md) (영어 원문)
- [CAP-DLV-backlog-and-milestones](https://github.com/mjkimR/devkit/blob/v0.2.0/docs/capabilities/delivery/CAP-DLV-backlog-and-milestones.md) (영어 원문)
- [CAP-HARN-agent-guidance](https://github.com/mjkimR/devkit/blob/v0.2.0/docs/capabilities/harness/CAP-HARN-agent-guidance.md) (영어 원문)
- [CAP-WT-task-worktrees](https://github.com/mjkimR/devkit/blob/v0.2.0/docs/capabilities/worktree/CAP-WT-task-worktrees.md) (영어 원문)
- [CAP-DIST-sync-and-transactions](https://github.com/mjkimR/devkit/blob/v0.2.0/docs/capabilities/distribution/CAP-DIST-sync-and-transactions.md) (영어 원문)
