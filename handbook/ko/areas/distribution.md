---
sources:
  CAP-DIST-agent-projections: null
  CAP-DIST-content-packages: null
  CAP-DIST-context-and-playbooks: null
  CAP-DIST-essential-bundle: null
  CAP-DIST-global-scope: null
  CAP-DIST-in-repo-bundles: null
  CAP-DIST-manifest-spec: null
  CAP-DIST-sync-and-transactions: null
  CAP-DIST-workspace-ownership: null
title: 배포
translated_from: en/areas/distribution.md@337c93d87ef38934
---

# 배포

<!-- handbook:provenance -->
> 소스 커밋 `dcbf48eec3e8` 기준 devkit `v0.4.0` 스냅숏이며 2026-12-30에 생성되었습니다. 내용이 다르면 `docs/`의 Living Spec이 우선하며, 이 페이지는 다음 갱신 전까지 바뀌지 않습니다.
<!-- /handbook:provenance -->

[핸드북](../README.md)

팀에서 함께 쓰는 도구는 프로젝트에 설치합니다. 모든 저장소에서 개인용 스킬을 쓰려면 사용자 전역 범위(User-global scope)를 선택합니다. 두 설치의 설정과 설치 기록(Receipt)은 서로 독립적입니다.

## 프로젝트 번들 선택하기

릴리스 인벤토리(Release inventory)에 있는 휠 URL이나 릴리스 노트의 설치 명령을 사용합니다. 릴리스가 바뀌어도 일부 패키지는 기존 버전과 다운로드 URL을 유지합니다. 배포 기능만 필요하면 `devkit-dist`를, [하네스](harness.md)까지 쓰려면 `devkit-agt`를 선택합니다. `devkit-agt`는 `devkit` 실행 파일을 제공하는 `devkit-dist`에 의존합니다. 설치된 콘텐츠 패키지를 찾을 수 있도록 프로젝트 환경에서 실행합니다.

```sh
uv run devkit status --bundles
uv run devkit sync --dry-run
uv run devkit sync
uv run devkit add advisory:python
```

번들의 `bundle.toml`은 자산을 프리셋(Preset)으로 묶습니다. 예를 들어 마지막 명령은 Python 어드바이저리 가이드와 규칙을 선택에 추가하고 동기화합니다. 자동 선택된 번들은 직접 선택하기 전까지 기본 프리셋을 따릅니다. `add`는 실제로 선택한 프리셋 이름을 기록합니다. 패키지를 제거하기 전에 이 패키지에서 배포한 번들마다 `uv run devkit remove <bundle>`을 실행합니다. 이 단계를 건너뛰면 동기화는 배포된 파일을 보호하기 위해 `SELECTION_INVALID`를 보고합니다.

SDD와 적응형 개발(Adaptive development)을 쓰려면 `devkit-development`를 설치합니다. 설치하면 `devkit spec`과 `devkit adaptive` 명령 그룹을 바로 쓸 수 있습니다. `development` 번들은 직접 추가하기 전까지 선택되지 않습니다.

```sh
uv run devkit add development --dry-run
uv run devkit add development
```

두 프리셋 모두 두 가지 개발 방식을 함께 배포하며, 번들을 선택해도 프로젝트의 [기본 개발 방식](delivery.md)은 그대로 유지됩니다. 번들을 제거해도 패키지를 제거하기 전까지는 명령을 계속 쓸 수 있습니다.

프로젝트에서 `devkit-spec`이나 `devkit-adaptive`를 쓰고 있다면 패키지를 교체하기 전에 [통합 개발 패키지로 옮기기](https://github.com/mjkimR/devkit/blob/v0.4.0/guides/install/paired-development.md)(영어 원문)를 따릅니다. 패키지 교체와 각 동기화가 따로 적용되므로 격리된 사본에서 업그레이드를 먼저 연습합니다. 사용하지 않기로 한 설정, 직접 수정한 관리 파일, 오버라이드 충돌은 실제 프로젝트를 바꾸기 전에 해결합니다.

## 에이전트가 자산을 찾는 위치 정하기

`agents` 설정으로 호스트별 프로젝션(Projections)을 지정합니다. 예를 들어 Codex는 프로젝트 스킬을 `.agents/skills/`에서, 서브에이전트를 `.codex/agents/`에서 읽습니다. docs, development 또는 catalog를 설치하면 `essential:subagents` 프리셋이 따라옵니다. 이 프리셋은 `role-worker`, `scout`, `reviewer`, `implementer`, `moonshot-designer`과 프로젝트의 작업 조율 지침을 제공합니다. 기존에 이 역할을 `docs`에서 설정했다면 `docs:scout` 같은 키를 `essential:scout`으로 바꾸고 해당 오버라이드를 `.devkit/overrides/docs/subagents/`에서 `.devkit/overrides/essential/subagents/`로 옮깁니다.

`docs:moonshot` 또는 `essential:moonshot`을 직접 설정했다면 동기화 전에 [moonshot 이전 안내](https://github.com/mjkimR/devkit/blob/v0.4.0/guides/MIGRATION.md#moonshot-in-essential)(영어 원문)를 따릅니다. 설정 키는 `essential:moonshot-designer`로 바꿉니다. 오버라이드가 있으면 파일명을 `moonshot-designer.md`로 바꾸고 `role`을 `moonshot-designer`로 지정합니다.

협업 패턴을 고르려면 `.devkit/managed/essential/orchestration.md`를 엽니다. 작업에 패턴이 지정되어 있다면 순차 작업이라도 해당 파일만 읽습니다. 예를 들어 독립 검증에는 `.devkit/managed/essential/orchestration/builder-verifier.md`를 사용합니다. 각 작업자에게는 담당할 일만 전달합니다. 패턴이 필요 없는 단순 작업에서는 이 파일들을 건너뛰어도 됩니다.

기본 프리셋에 이 지침이 포함됩니다. 프로젝트에서 서브에이전트와 선택형 스킬을 함께 사용하려면 `essential:all`을 선택합니다.

개인용으로 쓰려면 전역 `devkit`을 실행하는 환경에 `devkit-essential`을 설치합니다. 선택 결과를 미리 확인한 뒤 적용합니다.

```sh
devkit add --global --dry-run essential:skills
devkit add --global essential:skills
devkit status --global
```

이렇게 하면 사용자가 직접 호출하는 스킬 열한 개를 선택합니다. 작업 조율에는 `kit-orchestrate`, 대안 비교에는 `kit-decision-brief`, 유지보수 항목을 찾을 때는 [`kit-code-sweep`](../journeys/run-a-maintenance-sweep.md)을 사용합니다. 코드 리뷰 결과를 분류할 때는 `kit-review-triage`, 스킬 개선에는 `kit-polish-skill`, 작업 회고에는 `kit-retro`, 제품 평가에는 `kit-product-review`를 사용합니다.

`kit-moonshot`으로 다른 설계를 탐색하고 `kit-skillify`로 경험이나 요구 사항을 스킬로 만듭니다.
`kit-knowledge`로 대화나 지정한 자료에서 지식을 정리합니다. `kit-docs-enrich`로 기존 안내에서 빠진 내용을 찾아 보완합니다.

`/kit-orchestrate <task>`는 작업을 일찍 나누어 탐색, 수정, 테스트를 서브에이전트에 맡기고, 주 에이전트는 계획과 결정, 결과 종합을 맡습니다. 원인을 찾아 고치고 확인하는 일은 한 서브에이전트가 이어서 처리합니다. 리뷰는 사용자나 작업, 함께 호출한 다른 스킬이 요구할 때만 시작합니다. 작업을 더 많은 서브에이전트에 나누고 싶으면 평소 말로 요청합니다. `with lead`를 덧붙이면 독립적인 작업마다 리드(Lead)를 요청할 수 있습니다. 호스트가 지원하면 각 리드가 담당 작업의 서브에이전트를 조율합니다.

프로젝트에서 자동 선택되는 번들도 전역에서는 명시적으로 선택해야 합니다. 독립 실행이 가능한 전역 설치 대상 스킬과 서브에이전트, 초기 파일로 배포하지 않는 문서를 설치할 수 있습니다. 상태는 `~/.config/devkit/`에 저장합니다. 호스트 신뢰 설정, 권한, 프로젝트 지침은 그대로 유지됩니다. 전역 사본이 우선 적용될 수 있으므로 프로젝트에서 같은 스킬을 중복 선택하지 마세요. 프로젝트에 `GLOBAL_SKILL_OVERLAP` 알림이 표시되면 두 설치 기록에 공통으로 있는 스킬 이름을 확인할 수 있습니다.

## 설치 상태 공유하기

`.devkit/config.toml`, 설치 기록 `.devkit/installation.json`, 오버라이드, `AGENTS.md`의 관리 블록과 초기 생성 파일을 커밋합니다. `.devkit/managed/`, `.devkit/transient/`, 개인 설정 파일 `.devkit/config.local.toml`은 Git에 넣지 않습니다. `uv run devkit config show`로 각 설정이 어느 파일에서 왔는지 확인합니다.

| 상황 | 다음 작업 |
| --- | --- |
| 새 복제본, 워크트리 또는 CI | `uv sync`와 `uv run devkit sync --locked`를 차례로 실행해 Git에서 제외한 사본을 복원합니다. |
| `RECEIPT_STALE` | 패키지와 프리셋 변경을 검토한 뒤 일반 동기화를 실행하고 결과를 커밋합니다. |
| 준비 상태 확인 | `uv run devkit sync --check`를 실행합니다. 설치 기록과 비교해 진단하려면 `uv run devkit status`를 사용합니다. |
| `TRANSACTION_PENDING` | `uv run devkit sync --recover` 실행 후 다시 동기화합니다. 복구가 멈추면 충돌한 변경을 확인합니다. |
| `SYNC_CONFLICT` | 기존 파일을 확인하고 수정한 내용을 보존한 뒤 관리 사본을 복원합니다. |

자산을 프로젝트에 맞추려면 `uv run devkit override create <bundle>:<asset>`을 실행합니다. `.devkit/overrides/`의 프로젝트 오버라이드(Project override)를 수정하고 동기화합니다. `OVERRIDE_DRIFT`가 표시되면 `uv run devkit override diff <bundle>:<asset>`으로 차이를 확인하고 필요한 업스트림 변경을 반영합니다. `uv run devkit override accept <bundle>:<asset>`으로 기준을 갱신합니다. 제공 패키지 전체를 저장소에 보관하려면 [번들 소스를 로컬로 도입하고 갱신하기](../journeys/snapshot-bundle-sources.md)를 참고하세요.

## 작업에 필요한 지침 불러오기

루트 `AGENTS.md`의 컨텍스트 로드 지침을 따릅니다. 예를 들어 `uv run devkit get-context docs`가 보여 주는 지침 헤더와 배경 문서(Background document) 요약에서 필요한 파일을 엽니다. 컨텍스트를 잃으면 필수 지침을 다시 불러옵니다.

가끔 쓰는 절차는 `uv run devkit playbook search "adopt existing documents"`로 찾습니다. `uv run devkit playbook get <bundle>/<playbook>`으로 본문을 읽고 `context.required`를 확인합니다. 예를 들어 `development` 번들을 선택하면 `development/sdd-baseline`을 쓸 수 있습니다. 실행하려면 요청에 플레이북 이름을 명시하거나 진입 스킬의 제안을 수락합니다.

## 출처

- [CAP-DIST-agent-projections](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/distribution/CAP-DIST-agent-projections.md) (영어 원문)
- [CAP-DIST-content-packages](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/distribution/CAP-DIST-content-packages.md) (영어 원문)
- [CAP-DIST-context-and-playbooks](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/distribution/CAP-DIST-context-and-playbooks.md) (영어 원문)
- [CAP-DIST-essential-bundle](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/distribution/CAP-DIST-essential-bundle.md) (영어 원문)
- [CAP-DIST-global-scope](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/distribution/CAP-DIST-global-scope.md) (영어 원문)
- [CAP-DIST-in-repo-bundles](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/distribution/CAP-DIST-in-repo-bundles.md) (영어 원문)
- [CAP-DIST-manifest-spec](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/distribution/CAP-DIST-manifest-spec.md) (영어 원문)
- [CAP-DIST-sync-and-transactions](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/distribution/CAP-DIST-sync-and-transactions.md) (영어 원문)
- [CAP-DIST-workspace-ownership](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/distribution/CAP-DIST-workspace-ownership.md) (영어 원문)
