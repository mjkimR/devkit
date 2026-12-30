---
sources:
  CAP-DOCS-document-model: null
  CAP-DOCS-namespaces: null
  CAP-GATE-commit-gates: null
  CAP-GOV-spec-rules: null
  CAP-TRACE-code-entrypoints: null
  UC-keep-the-living-spec-consistent: null
title: Living Spec 일관성 유지하기
translated_from: en/journeys/keep-the-living-spec-consistent.md@c55dd830831ab09e
---

# Living Spec 일관성 유지하기

<!-- handbook:provenance -->
> 소스 커밋 `dcbf48eec3e8` 기준 devkit `v0.4.0` 스냅숏이며 2026-12-30에 생성되었습니다. 내용이 다르면 `docs/`의 Living Spec이 우선하며, 이 페이지는 다음 갱신 전까지 바뀌지 않습니다.
<!-- /handbook:provenance -->

[핸드북](../README.md)

문서를 고치거나 코드를 옮긴 뒤에는 변경한 참조의 양쪽을 확인합니다. [거버넌스 규칙](../areas/governance.md)(Governance rule)은 구조를 검사합니다. 문서 내용과 실제 동작을 비교하려면 [유지보수 점검](run-a-maintenance-sweep.md)을 요청하십시오.

## 검사와 수정

1. `docs` 번들을 선택한 상태에서 `uv run devkit sync`로 규칙을 배포합니다. `development` 번들은 SDD 생명주기 검사를 추가합니다. 이 번들은 `uv run devkit add development`로 선택합니다.
2. `uv run devkit rules check docs/`를 실행합니다. 참조 오류는 `uv run devkit rules explain RULE-document-reference`로 원인을 알아봅니다.
3. `status=fixable`이면 `uv run devkit rules fix --dry-run docs/`로 수정 내용을 미리 보고 `uv run devkit rules fix docs/`로 적용합니다. 별칭(Alias)은 정식 ID로 바꿀 수 있습니다. 알 수 없는 ID는 직접 고쳐야 합니다.
4. 변경 내용을 검토하고 `uv run devkit rules check`를 실행합니다. 관련 수정은 함께 스테이징합니다. [커밋 게이트](../areas/gate.md)(Commit gate)는 인덱스를 검사하고 CI는 병합 기준점과 브랜치의 커밋을 비교합니다.

## 여러 파일에 걸친 오류 해결하기

| 규칙 | 확인할 내용 |
| --- | --- |
| `RULE-traceability-link` | 유스케이스와 기능 문서가 서로를 참조해야 합니다. 양쪽 모두 폐기되지 않았다면 빠진 역방향 ID를 자동으로 추가할 수 있습니다 |
| `RULE-code-entrypoints` | 코드를 삭제하면 폐기된 설계 문서까지 관련 선언을 모두 갱신합니다. 패키지 문서도 작업 공간 루트를 기준으로 경로를 씁니다. 계획 단계의 문서는 아직 없는 파일을 가리킬 수 있습니다 |
| `RULE-id-convention` | 설계, 도메인 또는 운영 문서를 옮길 때는 부속 파일도 함께 옮깁니다. 스냅샷 검사는 상위 문서 없이 남은 파일을 찾아냅니다 |
| `RULE-reconcile-contract` | 수정한 문서는 해당 기록과 함께 스테이징합니다. 기록을 처음으로 해결 상태로 바꿀 때는 설계, 도메인, 운영 각각에 대해 관련 ID나 영향이 없는 구체적인 이유를 적습니다 |

`DOCS_CONFIG_INVALID`가 발생하면 검사가 중단됩니다. 먼저 `[tool.docs]`와 등록한 네임스페이스를 확인하십시오. 적응형 개발(Adaptive development)에서도 문서 규칙은 적용됩니다. 생명주기 검사는 SDD 워크플로(Workflow)에 연결된 기존 유닛(Unit)을 다룹니다. 대상이 없으면 `SDD_LIFECYCLE_INACTIVE`로 생략 사실을 기록합니다.

대기 중인 요청과 적응형 작업 공간(Adaptive workspace)에도 ID, 네임스페이스, 참조 검사는 적용됩니다.
정식 제목 구성, 계획, 커버리지, 생명주기 요건은 적용되지 않습니다. 소유권 표시가 서로 충돌하거나 형식이 잘못되면
규칙이 충돌을 보고하고 해당하는 정식 검사를 유지합니다. 자동 수정은 표시를 만들어 내지 않으므로 직접 고쳐야 합니다.

워크플로 연결을 지운 뒤에도 생명주기 검사에서 해당 파일을 보고하면 이전 스냅숏을 확인합니다.
검사는 이전 스냅숏도 참조해 파일이 속했던 유닛을 찾습니다. 연결만 지워도 유닛은 검사 대상으로 남습니다.

## 실제 동작 확인하기

`[planned]`가 붙은 계획된 규칙(Planned rule)은 앞으로 구현할 동작을 나타냅니다. 마일스톤을 마무리할 때 `development` 번들이 동기화된 상태에서 `uv run devkit rules check -p hygiene`로 `SPEC_PLANNED_INVENTORY`를 살펴보고 이미 구현된 항목을 찾으십시오. 정리가 필요한 표시는 후속 작업으로 기록합니다. 이 알림이 있어도 마일스톤을 닫을지는 검토자가 결정합니다.

## 출처

- [CAP-DOCS-document-model](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/documents/CAP-DOCS-document-model.md) (영어 원문)
- [CAP-DOCS-namespaces](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/documents/CAP-DOCS-namespaces.md) (영어 원문)
- [CAP-GATE-commit-gates](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/gate/CAP-GATE-commit-gates.md) (영어 원문)
- [CAP-GOV-spec-rules](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/governance/CAP-GOV-spec-rules.md) (영어 원문)
- [CAP-TRACE-code-entrypoints](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/traceability/CAP-TRACE-code-entrypoints.md) (영어 원문)
- [UC-keep-the-living-spec-consistent](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/usecases/governance/UC-keep-the-living-spec-consistent.md) (영어 원문)
