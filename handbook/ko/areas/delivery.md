---
sources:
  CAP-DLV-adaptive-development: null
  CAP-DLV-adaptive-kernel: null
  CAP-DLV-agent-dispatch: null
  CAP-DLV-backlog-and-milestones: null
  CAP-DLV-cli-and-output: null
  CAP-DLV-codex-dispatch: null
  CAP-DLV-deep-research: null
  CAP-DLV-delivery-roles: null
  CAP-DLV-delivery-workflows: null
  CAP-DLV-design-exploration: null
  CAP-DLV-human-interaction: null
  CAP-DLV-idea-discovery: null
  CAP-DLV-maintenance-sweep: null
  CAP-DLV-pilot-debrief: null
  CAP-DLV-project-policy: null
  CAP-DLV-proposal-acceptance: null
  CAP-DLV-proposal-authoring: null
  CAP-DLV-proposal-handoff: null
  CAP-DLV-proposal-planning: null
  CAP-DLV-release-handbook: null
  CAP-DLV-sdd-baseline-adoption: null
  CAP-DLV-spec-bundles: null
  CAP-DLV-uiux-improvement: null
  CAP-DLV-workflow-definitions: null
  CAP-DLV-workflow-envelopes: null
  CAP-DLV-workflow-orchestration: null
title: 전달
translated_from: en/areas/delivery.md@56a730c9d754e8a8
---

# 전달

<!-- handbook:provenance -->
> 소스 커밋 `dcbf48eec3e8` 기준 devkit `v0.4.0` 스냅숏이며 2026-12-30에 생성되었습니다. 내용이 다르면 `docs/`의 Living Spec이 우선하며, 이 페이지는 다음 갱신 전까지 바뀌지 않습니다.
<!-- /handbook:provenance -->

[핸드북](../README.md)

프로젝트의 개발 방식(development approach)과 설정 출처는 `uv run devkit config show`로 확인합니다.
새 요청은 프로젝트 기본값을 따릅니다. 따로 설정하지 않으면 `sdd`입니다.
`devkit-development` 패키지는 두 진입점을 함께 제공합니다. `uv run devkit add development`로 번들을 선택한 뒤
`/spec`이나 `/adaptive-dev`로 새 작업 하나에 적용할 방식을 지정합니다.
작업을 재개해도 처음 선택한 방식을 유지합니다. 번들을 선택해도 프로젝트 기본값은 바뀌지 않습니다.

## SDD 작업 분류하기

`/spec`으로 원하는 결과와 변경 범위, 확인 방법을 알려 줍니다.
새 요청의 작업과 범위에 맞는 플레이북이 있으면 에이전트가 제안할 수 있습니다. 사용할지는 사용자가 결정합니다.

| 무엇을 결정해야 합니까? | 시작 방법 |
| --- | --- |
| 범위가 정해졌고 기존 계약으로 변경 내용을 설명할 수 있습니다. | `session`으로 진행하고 대화나 풀 리퀘스트에 결과를 남깁니다. |
| 방향은 정해졌고 계약을 문서로 작성해야 합니다. | `spec`으로 구현 전에 작업 내용과 수락 기준을 정합니다. |
| 방향이 정해지지 않았습니다. | `proposal`로 대안을 비교하고 개발 전에 방향을 승인합니다. |

합의한 계약을 어긴 결함에는 `bugfix`를 씁니다. 실패를 재현하고 수정 후 같은 검사가 통과하는지 확인합니다.
에이전트는 수정하기 전에 원인을 확인하고, 애초에 생기면 안 되는 상태라면 그 상태를 만드는 곳을 고칩니다.
근거와 범위를 다루는 절차는 [개발에서 통합까지 진행하기](../journeys/drive-development-to-integration.md)를 참고합니다.

리팩터링을 포함한 나머지 작업에는 `feature`를 씁니다. 여러 영역에 걸친 리팩터링은 보통 스펙이 필요합니다.
활동별 투입 수준(`low`, `medium`, `high`)에 따라 검토 깊이가 달라집니다. 모든 수준에서 필수 검사를 실행합니다.
한도를 높이거나 테스트를 건너뛰는 등 검사를 완화한 변경이 있으면 검토자가 이유를 검증하고 결과에 해당 변경을 밝힙니다.
이유를 검증할 수 없으면 지적 사항으로 보고합니다. 적응형 개발의 검토에도 같은 규칙을 적용합니다.

## 작업을 대기열에 넣고 제안 방향 정하기

나중에 시작할 작업은 저장소 백로그의 `docs/work/proposals/PROP-<slug>/`에 중립 요청(neutral request)으로 남깁니다.
SDD와 적응형 개발은 이 백로그를 함께 씁니다. 요청은 인수하기 전까지 어느 방식에도 속하지 않습니다.
`/spec-next`로 진행 중인 작업을 이어 가거나 선행 조건을 충족한 요청이나 초안을 찾습니다.
관련 제안을 묶으려면 마일스톤의 `proposals` 목록에 각 제안의 정확한 ID를 적습니다.
제안은 한 마일스톤에만 속할 수 있습니다. 명세는 목록에서 제외합니다.
마일스톤을 닫기 전에 목록에서 빠진 제안까지 포함해 실제 결과를 확인합니다.
초안의 일부를 독립적으로 출시하고 되돌릴 수 있다면 분리를 검토합니다. 크기는 추정치로만 씁니다.

요청을 인수할 때 직접 지정한 진입점이나 프로젝트 기본값에 따라 개발 방식이 정해집니다.

| 개발 방식 | 인수할 때 일어나는 일 |
| --- | --- |
| `sdd` | [검증한 작업 재개 JSON](../journeys/route-development-intent.md)을 `context`에 담고 `uv run devkit spec proposal new <slug> --from-queue --task-kind feature --task-context "$context"`를 실행하면 커밋된 요청이 같은 위치에서 정식 초안으로 바뀝니다. 결함에는 `--task-kind bugfix`를 씁니다. |
| `adaptive-dev` | Host가 `specs/<YYYY-MM>/<YYYYMMDD>-<slug>/spec.md`에 적응형 작업 공간(Adaptive workspace)을 만들고 같은 변경에서 기존 제안을 삭제해 대기열에서 내립니다. 바로 시작하는 작업은 대기열과 작업 공간을 생략할 수 있습니다. |

`pickup.yaml`의 인수 근거(pickup evidence)에는 원래 요청과 작업이 남습니다.
다른 작업이 이미 요청을 맡고 있으면 Host는 충돌을 보고하고 멈춥니다.

정식 초안을 수정하기 전에 `uv run devkit spec proposal check <slug>`로 이미 계획 작업이 진행 중인지 확인합니다.
[제안 계획(Proposal Planning)](../journeys/plan-and-hand-off-a-proposal.md)에서는 `plan-<slug>`의 방향과 근거,
예비 결정 기록을 검토합니다. 더 비교할 선택지가 없는 초안은 자격 확인과 검토를 거쳐 직접 수락(direct acceptance)할 수 있습니다.

작업을 식별했다면 [검증한 작업 재개 JSON](../journeys/route-development-intent.md)을 `context`에 담습니다.
`uv run devkit spec policy --task-context "$context"`로 각 결정의 권한이 누구에게 있는지 확인합니다.
각 게이트(gate)의 기본값은 `ask`입니다. `auto`는 합의한 범위 안에서 해당 결정을 정책에 위임합니다.

| 게이트 | 허용하는 일 |
| --- | --- |
| `plan-accept` | 제안의 방향을 수락합니다. 계획 작업을 거쳤다면 `accept-plan`으로 검토한 계획도 통합합니다. |
| `proposal-handoff` | `dev-<slug>`에서 개발을 시작하고 제안의 결정과 자료, 피드백을 스펙과 관련 문서로 옮깁니다. |
| `dev-integration` | 검증한 결과를 반영하고 합의한 범위에서 정리합니다. |

## 진행 상황 확인과 결과 검증

직접 스펙을 시작할 때는 `uv run devkit spec new <slug> --task-context "$context"`로 `specs/<YYYY-MM>/<YYYYMMDD>-<slug>/`에 유닛(Unit)을 만듭니다.
결함 수정은 `--task-kind bugfix --task-context "$context"`를 붙여 `spec.md` 하나로 시작합니다.

`<dir>`에는 제안 또는 스펙 디렉터리를 넣습니다.

```bash
uv run devkit workflow show --unit <dir>
uv run devkit workflow next --unit <dir>
uv run devkit workflow next --view requests --unit <dir>
```

첫 번째 명령은 유닛에 연결된 워크플로(workflow)를 보여 줍니다.
두 번째는 조건을 충족하지 못한 첫 단계(stage)와 검사 항목을, 세 번째는 미결 요청만 보여 줍니다.
검토와 질문, 해결 내용은 각각 엔벨로프(envelope)라는 기록에 남습니다.
작업자의 질문에는 답변 엔벨로프로 결정을 기록합니다. 미해결 문제나 답하지 않은 질문이 있으면 진행이 멈춥니다.
[전달 문제와 예외 처리하기](../journeys/handle-delivery-problems-and-exceptions.md)를 참고하십시오.

스펙의 `tasks.md`에는 작업을 순서대로 나열하거나 작업 묶음(task wave)으로 구성할 수 있습니다.
오케스트레이터는 묶음마다 의존성을 확인하고 한 작업 워크트리(task worktree)에서 경로가 겹치지 않게 배정한 뒤
전체 변경을 검증합니다. 선행 작업에 의존하는 작업은 인계 내용을 커밋한 뒤 시작합니다.
마지막 묶음은 모든 필수 검사를 통과해야 합니다.
Host는 작업 결과를 수락하기 전에 `uv run devkit spec worker inspect`로 작업자가 커밋한 변경을 확인할 수 있습니다.

스펙을 통합하기 전에 구현과 Living Spec을 대조합니다.
영향을 받은 각 계약을 어떻게 조정했는지 `reconcile.md`에 기록합니다.
병합 결과가 `verification=pending`이면 병합한 결과를 대상으로 남은 검사를 실행합니다.
[개발에서 통합까지 진행하기](../journeys/drive-development-to-integration.md)를 참고하십시오.

## 적응형 개발

`/adaptive-dev`로 적응형 개발(adaptive development)을 시작합니다.
Host는 실험을 조율하고 범위를 정해 작업을 맡긴 뒤 사용자가 실제로 할 수 있는 일을 확인합니다.
[적응형 확장(adaptive extension)](../journeys/extend-adaptive-development.md)으로 역할과 검사, 문서 대상을 추가할 수 있습니다.
일괄 작업을 시작한 리비전을 넣어 적용할 계획을 확인합니다.

```bash
uv run devkit adaptive extensions show
uv run devkit adaptive plan --tier batch --base <rev>
```

두 명령은 할 일을 보여 주며, 검사는 Host가 실행합니다.
작업 단위 검사(task tier)에서는 각 작업자의 변경이 배정한 범위에 맞는지 확인하고 해당 검사를 실행합니다.
일괄 검사(batch tier)에서는 Host가 합친 결과를 검증하고 필요한 추가 검토를 정한 뒤 프로젝트 문서와 `.devkit/adaptive-dev.md`를 갱신합니다.
`uv run devkit adaptive context check`로 현재 기록을 확인합니다.

백로그에서 가져온 적응형 작업 공간은 일시 중지했다가 원래 작업으로 재개할 수 있습니다.
완료하면 검증한 결과와 근거를 보존합니다.
끝나지 않은 작업을 반환하면 기존 시도는 이력으로 남고 새 대기 요청이 남은 범위를 이어받습니다.

한 번에 처리하기 어려운 목표라면 Host가 작업을 배치 시퀀스(batch sequence)로 나눌 수 있습니다.
각 배치가 검사를 통과하면 그 결과를 바탕으로 다음 배치를 진행합니다. 마지막 검토는 전체 시퀀스를 다룹니다.

프로젝트 기본값을 적응형 개발에서 SDD로 바꾸려면 [SDD 도입을 위한 기준선 확인](../journeys/adopt-sdd-from-adaptive-development.md)을 요청합니다.
유지할 동작을 검증하고 SDD 활성화 여부를 결정하는 동안에는 적응형 개발을 유지합니다.

## 선택 도구 고르기

| 목표 | 진입점 |
| --- | --- |
| 아이디어 구체화 또는 근거 비교 | `/discovery`로 대화에서 아이디어를 구체화합니다. `/deep-research`로 심층 조사(deep research) 결과와 출처를 `docs/reference/materials/`에 남깁니다. |
| 설계 방식 탐색 또는 인터페이스 개선 | `/design-explore`로 설계를 비교합니다. `/app-uiux-improve`로 승인된 인터페이스 변경을 구현할 수 있습니다. |
| 에이전트 응답 비교 | `devkit-dispatch`와 별도의 `acpx` 런타임, 대상 에이전트를 설치한 뒤 `devkit dispatch compare`로 각 대상에 같은 입력을 보냅니다. `devkit dispatch status`로 부분 출력을 포함한 저장 결과를 확인합니다. |
| 비대화형 Codex 세션에 위임 | `devkit-dispatch`의 `devkit codex status`로 실행 중인 세션을 확인합니다. Antigravity의 주 에이전트는 사용자 전역 devkit 도구를 통해 `/orchestrate-codex`를 쓸 수 있습니다. |
| 유지보수 비용 점검 | `/kit-code-sweep`으로 [유지보수 점검](../journeys/run-a-maintenance-sweep.md)을 실행합니다. 검증한 항목을 한 번에 결정하고 변경은 별도 작업으로 적용합니다. |
| 세션에서 불편했던 점 파악 | `/pilot-debrief`로 [세션을 돌아봅니다](../journeys/debrief-an-agent-session.md). 작업 중 관찰 내용을 모으려면 `/pilot-debrief start`를 씁니다. |

릴리스를 준비할 때 `devkit-dev/handbook`을 요청하면 Living Spec을 바탕으로 핸드북을 갱신합니다.
각 페이지에는 설명하는 릴리스가 표시됩니다.

## 출처

- [CAP-DLV-adaptive-development](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-adaptive-development.md) (영어 원문)
- [CAP-DLV-adaptive-kernel](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-adaptive-kernel.md) (영어 원문)
- [CAP-DLV-agent-dispatch](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-agent-dispatch.md) (영어 원문)
- [CAP-DLV-backlog-and-milestones](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-backlog-and-milestones.md) (영어 원문)
- [CAP-DLV-cli-and-output](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-cli-and-output.md) (영어 원문)
- [CAP-DLV-codex-dispatch](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-codex-dispatch.md) (영어 원문)
- [CAP-DLV-deep-research](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-deep-research.md) (영어 원문)
- [CAP-DLV-delivery-roles](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-delivery-roles.md) (영어 원문)
- [CAP-DLV-delivery-workflows](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-delivery-workflows.md) (영어 원문)
- [CAP-DLV-design-exploration](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-design-exploration.md) (영어 원문)
- [CAP-DLV-human-interaction](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-human-interaction.md) (영어 원문)
- [CAP-DLV-idea-discovery](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-idea-discovery.md) (영어 원문)
- [CAP-DLV-maintenance-sweep](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-maintenance-sweep.md) (영어 원문)
- [CAP-DLV-pilot-debrief](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-pilot-debrief.md) (영어 원문)
- [CAP-DLV-project-policy](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-project-policy.md) (영어 원문)
- [CAP-DLV-proposal-acceptance](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-proposal-acceptance.md) (영어 원문)
- [CAP-DLV-proposal-authoring](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-proposal-authoring.md) (영어 원문)
- [CAP-DLV-proposal-handoff](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-proposal-handoff.md) (영어 원문)
- [CAP-DLV-proposal-planning](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-proposal-planning.md) (영어 원문)
- [CAP-DLV-release-handbook](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-release-handbook.md) (영어 원문)
- [CAP-DLV-sdd-baseline-adoption](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-sdd-baseline-adoption.md) (영어 원문)
- [CAP-DLV-spec-bundles](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-spec-bundles.md) (영어 원문)
- [CAP-DLV-uiux-improvement](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-uiux-improvement.md) (영어 원문)
- [CAP-DLV-workflow-definitions](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-workflow-definitions.md) (영어 원문)
- [CAP-DLV-workflow-envelopes](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-workflow-envelopes.md) (영어 원문)
- [CAP-DLV-workflow-orchestration](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-workflow-orchestration.md) (영어 원문)
