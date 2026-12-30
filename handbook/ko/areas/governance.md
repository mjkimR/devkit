---
sources:
  CAP-GOV-evaluation-lifecycle: null
  CAP-GOV-rule-authoring: null
  CAP-GOV-rules-engine: null
  CAP-GOV-spec-rules: null
  UC-adopt-in-an-existing-repository: null
  UC-keep-the-living-spec-consistent: null
  UC-resolve-stale-activity-branches: null
title: 거버넌스 규칙
translated_from: en/areas/governance.md@59fcd7a7094403db
---

# 거버넌스 규칙

<!-- handbook:provenance -->
> 소스 커밋 `dcbf48eec3e8` 기준 devkit `v0.4.0` 스냅숏이며 2026-12-30에 생성되었습니다. 내용이 다르면 `docs/`의 Living Spec이 우선하며, 이 페이지는 다음 갱신 전까지 바뀌지 않습니다.
<!-- /handbook:provenance -->

[핸드북](../README.md)

작업 공간 전체는 `uv run devkit rules check`로 검사합니다. 변경 범위만 확인하려면 경로를 덧붙입니다. 내장 검사는 링크, 파일 크기, 인증 정보, 불필요한 산출물, 문서 속 CLI 호출을 다룹니다. `devkit sync`를 실행하면 선택한 번들의 거버넌스 규칙(Governance rule)도 배포됩니다.

## 검사 선택하기

| 목적 | 명령 |
| --- | --- |
| 디렉터리 검사 | `uv run devkit rules check docs/` |
| 위반 내용과 설정 확인 | `uv run devkit rules explain RULE-markdown-link` |
| 수정 내용 미리 보기 | `uv run devkit rules fix --dry-run docs/` |
| 수정 후 한 번 재검사 | `uv run devkit rules fix docs/` |
| 커밋 전 인덱스 검사 | `uv run devkit rules check --staged` |
| 병합 기준점 이후 커밋한 변경 검사 | `uv run devkit rules check --ci --base origin/main` |
| 저장소 상태 점검 | `uv run devkit rules check -p hygiene` |

파일을 직접 지정하면 Git이 무시하는 파일도 검사할 수 있습니다. 디렉터리 검사에서는 무시된 파일을 건너뜁니다. 입력 패턴을 선언한 규칙은 대상 경로나 스냅샷 변경 경로가 패턴과 맞지 않으면 생략할 수 있습니다. 수정이 실패해도 이미 쓴 내용은 남으므로 파일을 확인하십시오.

## 결과 읽기

`[VIOLATION]` 줄을 읽거나 `--format json`을 사용합니다. 오류가 있으면 검사에 실패합니다. `notice` 수준의 결과는 `--strict`에서도 참고용입니다. `[RULE_OMITTED]`는 해당 검사를 적용하지 않은 이유를 알려 줍니다. 요약에 `rules=0`이 나오면 파일을 판정한 활성 규칙이 없다는 뜻입니다.

`docs`와 `development`의 `core` 프리셋(Preset)은 각각 문서 규칙 11개와 생명주기 규칙 5개를 제공합니다. `RULE-capability-rule-ids`는 한 기능 문서에서 잘못되거나 중복된 규칙 ID를 찾습니다. `RULE-document-reference`는 인용한 규칙 ID가 실제로 있는지 검사합니다. 예시는 [Living Spec 일관성 유지하기](../journeys/keep-the-living-spec-consistent.md)를 참고하십시오.

프로젝트 기본값이 `adaptive-dev`여도 기존 SDD 유닛(Unit)에는 생명주기 규칙이 계속 적용됩니다. 대기 중인 중립 요청(Neutral request)과 적응형 작업 공간(Adaptive workspace)에는 식별자, 네임스페이스, 참조에 대한 공통 검사를 적용하고 정식 생명주기 검사는 생략합니다. 소유 표시가 서로 충돌하는 기록이 있으면 검사에서 충돌을 보고합니다. `RULE-spec-lifecycle`이 삭제한 제안을 지적하면 해당 제안을 명세로 인계한 기록이나 삭제 커밋의 폐기 근거를 확인합니다. 커밋을 하나로 합칠 때는 `Devkit-Retirement` 트레일러를 모두 유지합니다.

## 정책 조정과 규칙 작성

`.devkit/config.toml`에서 규칙 페이즈(Rule phase)를 선택합니다. [커밋 게이트](gate.md)(Commit gate)와 CI 스냅샷 검사는 기본값인 `linter`를 실행합니다. [기존 저장소에 점진적으로 도입](../journeys/adopt-in-an-existing-repository.md)할 때는 기존 위반이 많은 규칙을 `[rules.phase_overrides]`에서 `hygiene`으로 옮기고, 위반을 모두 해결하면 해당 설정을 지웁니다.

작업 공간 전체에서 `hygiene` 검사를 실행하면 설치된 확장 기능도 동작합니다. [오래된 브랜치](../journeys/resolve-stale-activity-branches.md), 오래된 결정 추적 정보, 임시 메모(Volatile remark) 관련 알림을 살펴본 뒤 조치하십시오.

사용자 정의 규칙은 `rule.py`, `guide.md`, `tests/`를 한곳에 둡니다. `ctx.cache`를 통해 파일을 읽고 검사 대상에 한해 결과를 보고합니다. 기본 명령 목록에 표시하지 않는 작성용 명령 두 개에도 개별 도움말이 있습니다. `uv run devkit rules phases`로 기본 페이즈와 적용된 페이즈를 비교하고, `uv run devkit rules test RULE-markdown-link`로 한 규칙의 테스트를 실행하십시오.

## 출처

- [CAP-GOV-evaluation-lifecycle](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/governance/CAP-GOV-evaluation-lifecycle.md) (영어 원문)
- [CAP-GOV-rule-authoring](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/governance/CAP-GOV-rule-authoring.md) (영어 원문)
- [CAP-GOV-rules-engine](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/governance/CAP-GOV-rules-engine.md) (영어 원문)
- [CAP-GOV-spec-rules](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/governance/CAP-GOV-spec-rules.md) (영어 원문)
- [UC-adopt-in-an-existing-repository](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/usecases/harness/UC-adopt-in-an-existing-repository.md) (영어 원문)
- [UC-keep-the-living-spec-consistent](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/usecases/governance/UC-keep-the-living-spec-consistent.md) (영어 원문)
- [UC-resolve-stale-activity-branches](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/usecases/delivery/UC-resolve-stale-activity-branches.md) (영어 원문)
- [Rules reference](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/reference/development/reference/rules.md) (영어 원문)
