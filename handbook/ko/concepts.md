---
sources:
  ARCH-08-1-agent-output: null
  CAP-COLL-work-scope-registry: null
  CAP-DIST-agent-projections: null
  CAP-DIST-context-and-playbooks: null
  CAP-DIST-essential-bundle: null
  CAP-DIST-global-scope: null
  CAP-DIST-manifest-spec: null
  CAP-DIST-sync-and-transactions: null
  CAP-DIST-workspace-ownership: null
  CAP-DLV-adaptive-development: null
  CAP-DLV-adaptive-kernel: null
  CAP-DLV-backlog-and-milestones: null
  CAP-DLV-delivery-workflows: null
  CAP-DLV-project-policy: null
  CAP-DLV-proposal-planning: null
  CAP-DLV-spec-bundles: null
  CAP-DLV-workflow-envelopes: null
  CAP-DLV-workflow-orchestration: null
  CAP-DOCS-contract-evidence: null
  CAP-DOCS-document-model: null
  CAP-GATE-commit-gates: null
  CAP-GOV-rules-engine: null
  CAP-HARN-agent-guidance: null
  CAP-INT-mcp-services: null
  CAP-WT-task-worktrees: null
title: 개념
translated_from: en/concepts.md@fbbd382fdeea0955
---

# 개념

<!-- handbook:provenance -->
> 소스 커밋 `dcbf48eec3e8` 기준 devkit `v0.4.0` 스냅숏이며 2026-12-30에 생성되었습니다. 내용이 다르면 `docs/`의 Living Spec이 우선하며, 이 페이지는 다음 갱신 전까지 바뀌지 않습니다.
<!-- /handbook:provenance -->

에이전트가 처음 지침을 읽을 때부터 통합 후 마지막 검사까지 변경 한 건의 흐름을 따라갑니다.
특정 작업의 절차는 [여정 목록](README.md#여정)에서, 짧은 정의는 [용어집](glossary.md)에서 확인하세요.

## 프로젝트가 공유하는 것

**devkit 번들**(devkit bundle)은 지침, 스킬, 규칙 같은 자산을 `bundle.toml`에 묶어 정의합니다.
**프리셋**(preset)은 그중 배포할 자산을 고릅니다. 여러 프로젝트에서 휠로 같은 번들을 받아 쓸 수 있고,
저장소가 자체 번들을 정의할 수도 있습니다. `uv run devkit status --bundles`로 사용 가능한 번들과 프로젝트가
선택한 프리셋을 확인하세요. 예를 들어 기본 프리셋 `essential:subagents`는 범용 역할 다섯 가지와 협업 패턴 선택 지침을 제공합니다.
선택형 프리셋 `essential:skills`는 사용자가 직접 호출하는 `kit-code-sweep` 같은 스킬을 제공합니다.
둘 다 쓰려면 `essential:all`을 선택하세요.

`uv run devkit sync`를 실행하면 선택한 자산을 배포합니다. 결과를 검토할 때는 파일별로 누가 관리하는지 확인하세요.

| 위치 | 관리 방법 |
| --- | --- |
| `.devkit/config.toml` | 공유 설정은 여기서 정합니다. 체크아웃별로 지정할 수 있는 환경 설정은 `.devkit/config.local.toml`에 둡니다. |
| `.devkit/managed/`의 관리 파일(managed files)과 `.agents/skills/` 같은 호스트별 프로젝션(projections) | 동기화 명령이 복사본을 관리합니다. 원본 자산을 수정해 쓰려면 `uv run devkit override create <bundle>:<asset>`을 실행하세요. |
| `.devkit/installation.json` | 설치 기록(receipt)을 커밋하세요. `uv run devkit sync --check`로 동기화가 필요한지 확인할 수 있습니다. |

개인용 설치가 가능한 자산은 **사용자 전역 범위**(user-global scope)에서 따로 관리합니다.
전역 도구로 `devkit status --global`을 실행하면 홈 디렉터리에 설치한 자산을 확인할 수 있습니다.
자세한 내용은 [배포](areas/distribution.md)를 참고하세요.

## 에이전트가 지침을 받는 방법

루트의 `AGENTS.md`는 프로젝트가 쓰는 지침을 안내합니다. 컨텍스트를 불러와야 하는 번들은
`uv run devkit get-context <bundle>`을 실행하면 기본 지침과 작업에 따라 읽을 자료를 알려 줍니다.
예를 들어 `uv run devkit get-context development`는 작업의 개발 방식을 정하는 방법과 그 방식에 맞춰 읽을 지침을 안내합니다.

**스킬**(skill)은 에이전트의 작업 진입점입니다. **플레이북**(playbook)은 사용자가 직접 호출하거나 실행을
확인해 주는 절차입니다. **서브에이전트**(subagent)는 주 에이전트인 **Host**가 맡긴 범위에서 일합니다.
결과의 수용 여부는 Host가 정합니다.

일반 텍스트 출력에서는 stdout에 결과가, stderr에 어드바이저리(advisory)가 나옵니다.
`--format json`을 지정하면 둘 다 한 객체에 담깁니다. 고정된 코드로 문제를 식별하고 안내된 조치에 따라
다음 행동을 정하세요. [CLI 출력](areas/cli.md)과 [어드바이저리](areas/advisory.md)를 참고하세요.

## Living Spec 읽기

유스케이스(use case)는 목표를, 기능 명세(capability)는 그 목표를 뒷받침하는 동작을 설명합니다.
`uv run devkit docs resolve <ID>`로 문서 ID에 해당하는 원문을 찾으세요.
어떤 동작을 기대할 수 있는지 판단하려면 상태를 확인하세요.

- `status: planned`인 문서나 `[planned]` 표시가 있는 **계획된 규칙**(planned rule)은 앞으로 구현할 방향을 설명합니다.
- `[partial]` 표시가 있는 규칙은 명시한 한도 안에서 적용됩니다.
- 테스트는 **계약 마커**(contract marker)로 검사할 규칙을 지정할 수 있습니다. **규칙 상태**(rule status)가
  `linked`이면 집계된 테스트가 해당 규칙을 지정했다는 뜻입니다. 통과 여부는 테스트 결과에서 따로 확인하세요.

문서 조회, 검증 근거와 보관 문서는 [문서](areas/documents.md)에서 다룹니다.

## 작업에 적용되는 개발 방식

`development` 번들은 두 가지 개발 방식(development approach)을 모두 제공하며, 어느 방식을 쓸지는 작업마다 정합니다.
`uv run devkit config show`로 프로젝트의 기본 개발 방식인 `development.approach` 값을 확인하세요.
새 요청에는 기본값이 적용됩니다. 요청을 `/spec`으로 시작하면 SDD를, `/adaptive-dev`로 시작하면 적응형 개발을 선택합니다.
예를 들어 적응형 개발 프로젝트에서 `/spec add CSV export`를 입력하면 CSV 내보내기 작업에만 SDD를 적용합니다.
에이전트는 작업을 시작할 때 개발 방식을 한 번 정합니다. 프로젝트 기본값이 바뀌어도 요청을 완료할 때까지
후속 요청, 재시도, 위임한 작업에 같은 방식을 적용합니다.
두 방식 모두 프로젝트 검사와 문서 검사를 수행합니다.

### 적응형 개발

`adaptive-dev`에서는 Host가 `/adaptive-dev`로 작업을 조율합니다. 목표, 관찰 결과, 다음 행동을 비롯한
**적응형 개발 현재 컨텍스트**(adaptive-dev current context)는 `.devkit/adaptive-dev.md`에 있습니다.
지속적으로 참고할 결정과 동작은 프로젝트 문서에 남깁니다.
[적응형 확장](journeys/extend-adaptive-development.md)(adaptive extension)으로 도메인 역할과 검사를 추가할 수 있습니다.

**작업 단위 검사**(task tier)에서는 Host가 개별 작업 결과를 받을 때마다 범위를 지켰는지 확인하고 해당 검사를 실행합니다.
**일괄 검사**(batch tier)에서는 Host가 통합 전에 작업을 합친 결과를 검증하고 검토합니다.
`uv run devkit adaptive plan --tier batch --paths src/app.py` 명령은 `src/app.py` 변경에 적용되는 일괄 검사 목록을 보여 줍니다. 실제 검사는 Host가 실행합니다.

목표 하나를 달성하는 데 여러 배치가 필요하면 Host는 **배치 시퀀스**(batch sequence)를 구성할 수 있습니다.
각 배치가 검사를 통과하고 통합된 뒤에 다음 배치를 시작합니다. 마지막 검토에서는 시퀀스 전체를 살펴봅니다.

### 스펙 주도 개발

`sdd`에서는 에이전트가 `uv run devkit spec policy`로 정책을 확인하고 요청을 분류합니다.
작업 종류에 따라 기능 개발과 결함 수정을 구분합니다. 활동별 투입 수준은 검토와 검증을 얼마나 철저히 할지 정합니다.
계획 깊이에 따라 작업 전에 확정할 내용이 달라집니다.

| 깊이 | 적용 조건 | 확인할 곳 |
| --- | --- | --- |
| `session` | 기존 명세 안에서 변경하고 세션 중에 검증할 수 있습니다. | 대화와 커밋 |
| `spec` | 방향이 명확하고 구체적인 계획이 필요합니다. | `specs/<YYYY-MM>/<YYYYMMDD>-<slug>/`에 있는 요구 사항, 계획과 작업 목록 |
| `proposal` | 아직 방향을 결정해야 합니다. | `docs/work/proposals/PROP-<slug>/`에 제안 계획(proposal Planning) 과정에서 기록한 대안과 선택한 방향 |

**유닛**(Unit)은 워크플로(workflow)가 다루는 제안 또는 스펙 디렉터리입니다. 세션 작업에는 유닛이 없습니다.
유닛이 있으면 `uv run devkit workflow next --unit <dir>`로 현재 **단계**(stage)와 남은 일을 확인할 수 있습니다.
**엔벨로프**(envelope)는 검토 결과나 워커의 질문 같은 근거를 기록합니다.
나중에 받은 답변도 따로 기록하므로 결정 과정을 따라갈 수 있습니다.

### 대기 중인 작업

두 방식은 저장소에 있는 백로그(backlog) 하나를 함께 씁니다. 요청을 나중으로 미루면 에이전트가 요청과 이유를
**중립 요청**(neutral request)으로 저장합니다. 중립 요청은 아직 개발 방식을 정하지 않은 대기 상태의 제안입니다.
백로그에는 SDD 제안 초안도 보관합니다. 다음에 할 일을 물으면 에이전트는 이 둘과 함께 진행 중이거나 일시 중지된
적응형 개발 작업도 살펴봅니다.
직접 확인하려면 `uv run devkit docs list proposal spec`을 실행하세요.

개발 방식은 대기 중인 요청을 맡아 시작할 때 정합니다. SDD에서는 요청을 정식 제안 초안으로 전환합니다.
적응형 개발에서는 요청을 **적응형 작업 공간**(Adaptive workspace)으로 옮깁니다. 이 공간은
`specs/<YYYY-MM>/<YYYYMMDD>-<slug>/`에 있는 `spec.md`이며, 짧은 헤더와 자유 형식의 메모로 이루어집니다.
`pickup.yaml`에 남기는 **인수 근거**(pickup evidence)는 작업을 원래 요청과 연결합니다.
바로 시작하는 적응형 개발 작업은 대기열과 작업 공간을 모두 생략할 수 있습니다.

## 작업 진행을 결정하는 주체

SDD에서 `plan-accept`는 제안의 방향을 확정하고, `proposal-handoff`는 개발 시작을 허용하며,
`dev-integration`은 결과의 통합 여부를 정합니다. 각 시점에 정책을 확인하세요.
`ask`이면 에이전트가 사용자의 결정을 기다립니다. `auto`이면 공유 정책에 명시된 범위에서 해당 작업을 실행할 수 있습니다.

**커밋 게이트**(commit gate)는 Git 작업을 별도로 검사합니다. 예를 들어 `rules-check` 게이트를 설치했다면
스테이징한 파일이 저장소 규칙을 어길 때 커밋을 차단할 수 있습니다.
`uv run devkit rules check --staged`로 같은 검사를 실행할 수 있습니다.

## 병렬 작업을 기준 브랜치에 통합하는 과정

**작업 워크트리**(task worktree)는 활동 브랜치를 별도 체크아웃에 격리합니다.
SDD에서 여러 활동이 병렬로 진행될 때 `uv run devkit spec scope collect`로 관찰된 중복 범위를 확인할 수 있습니다.
관찰 근거가 빠지면 중복을 모두 찾아내지 못할 수 있습니다. Host는 이 보고서를 보고 작업 순서를 정합니다.
하나의 스펙 안에서는 같은 체크아웃에서 함께 검증할 작업을 **작업 묶음**(task wave)으로 구성합니다.

Host는 [통합](areas/integration.md) 전에 브랜치를 검사합니다. 통합 명령은 Git에 적용할 변경 범위를 확정하고
통합이 확인되면 `verification=pending`을 보고합니다. 이어서 Host가 통합된 실행 환경을 동기화한 뒤 최종 결과를
검사합니다. 병합만 성공한 시점에는 이 검사가 남아 있습니다.

## 출처

- [ARCH-08-1-agent-output](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/system/architecture/ARCH-08-1-agent-output.md) (영어 원문)
- [CAP-COLL-work-scope-registry](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/collaboration/CAP-COLL-work-scope-registry.md) (영어 원문)
- [CAP-DIST-agent-projections](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/distribution/CAP-DIST-agent-projections.md) (영어 원문)
- [CAP-DIST-context-and-playbooks](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/distribution/CAP-DIST-context-and-playbooks.md) (영어 원문)
- [CAP-DIST-essential-bundle](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/distribution/CAP-DIST-essential-bundle.md) (영어 원문)
- [CAP-DIST-global-scope](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/distribution/CAP-DIST-global-scope.md) (영어 원문)
- [CAP-DIST-manifest-spec](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/distribution/CAP-DIST-manifest-spec.md) (영어 원문)
- [CAP-DIST-sync-and-transactions](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/distribution/CAP-DIST-sync-and-transactions.md) (영어 원문)
- [CAP-DIST-workspace-ownership](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/distribution/CAP-DIST-workspace-ownership.md) (영어 원문)
- [CAP-DLV-adaptive-development](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-adaptive-development.md) (영어 원문)
- [CAP-DLV-adaptive-kernel](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-adaptive-kernel.md) (영어 원문)
- [CAP-DLV-backlog-and-milestones](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-backlog-and-milestones.md) (영어 원문)
- [CAP-DLV-delivery-workflows](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-delivery-workflows.md) (영어 원문)
- [CAP-DLV-project-policy](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-project-policy.md) (영어 원문)
- [CAP-DLV-proposal-planning](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-proposal-planning.md) (영어 원문)
- [CAP-DLV-spec-bundles](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-spec-bundles.md) (영어 원문)
- [CAP-DLV-workflow-envelopes](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-workflow-envelopes.md) (영어 원문)
- [CAP-DLV-workflow-orchestration](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-workflow-orchestration.md) (영어 원문)
- [CAP-DOCS-contract-evidence](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/documents/CAP-DOCS-contract-evidence.md) (영어 원문)
- [CAP-DOCS-document-model](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/documents/CAP-DOCS-document-model.md) (영어 원문)
- [CAP-GATE-commit-gates](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/gate/CAP-GATE-commit-gates.md) (영어 원문)
- [CAP-GOV-rules-engine](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/governance/CAP-GOV-rules-engine.md) (영어 원문)
- [CAP-HARN-agent-guidance](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/harness/CAP-HARN-agent-guidance.md) (영어 원문)
- [CAP-INT-mcp-services](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/integration/CAP-INT-mcp-services.md) (영어 원문)
- [CAP-WT-task-worktrees](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/worktree/CAP-WT-task-worktrees.md) (영어 원문)
