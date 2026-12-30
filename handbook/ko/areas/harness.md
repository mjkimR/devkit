---
sources:
  ARCH-08-1-agent-output: null
  CAP-DLV-adaptive-development: null
  CAP-DLV-delivery-workflows: null
  CAP-GOV-spec-rules: null
  CAP-HARN-agent-guidance: null
  CAP-HARN-command-design: null
  CAP-HARN-command-mount: null
  CAP-HARN-isolated-execution: null
  CAP-HARN-shared-code: null
title: 하네스
translated_from: en/areas/harness.md@f4051fffee330893
---

# 하네스

<!-- handbook:provenance -->
> 소스 커밋 `dcbf48eec3e8` 기준 devkit `v0.4.0` 스냅숏이며 2026-12-30에 생성되었습니다. 내용이 다르면 `docs/`의 Living Spec이 우선하며, 이 페이지는 다음 갱신 전까지 바뀌지 않습니다.
<!-- /handbook:provenance -->

[핸드북](../README.md)

하네스는 에이전트에 프로젝트 규칙과 검사 도구, 작업 조율 방법을 제공합니다. 먼저 `uv run devkit config show`를 확인합니다. 공유 설정의 `development.approach`는 새 작업에 적용할 기본 개발 방식(Development approach)을 정합니다. `development` 번들을 선택했다면 기본값과 관계없이 새 요청에 `/spec`이나 `/adaptive-dev`를 지정할 수 있습니다. 작업을 이어 갈 때는 처음 선택한 개발 방식을 유지합니다.

## 시작점 선택하기

| 목표 | 시작점 |
| --- | --- |
| `sdd`로 작업하기 | `uv run devkit get-context development`로 지침을 불러오고 `.devkit/managed/development/context/sdd.md`를 읽은 뒤 `/spec`에 요청을 전달합니다. 변경에 필요한 계획의 범위는 [개발 요청 분류하기](../journeys/route-development-intent.md)를 참고하세요. |
| 진행 중인 SDD 작업 이어가기 | `/spec-next`로 진행 중인 작업과 다음 단계(Stage)를 찾습니다. 검증한 작업 재개 JSON을 `context`에 담고 `uv run devkit spec policy --task-context "$context"`로 승인 설정을 확인합니다. |
| `adaptive-dev`로 반복 개발하기 | 같은 번들 지침을 불러오고 `.devkit/managed/development/context/adaptive-dev.md`를 읽은 뒤 [`/adaptive-dev`](../journeys/advance-an-idea.md)로 작업을 조율하고 현재 제품의 검증 근거를 유지합니다. 기존 SDD 기록에는 해당 검사가 계속 적용됩니다. |
| 저장소에 SDD 도입하기 | [점진적으로 이전하기](../journeys/adopt-in-an-existing-repository.md) 또는 [적응형 개발(Adaptive development) 결과물 먼저 검증하기](../journeys/adopt-sdd-from-adaptive-development.md)를 선택합니다. |

## 설치 상태 확인하기

`devkit-agt` 패키지는 프로젝트 실행 파일에 하네스 명령을 추가합니다. `devkit-docs` 패키지는 `devkit docs`를, `devkit-development` 패키지는 `devkit spec`과 `devkit adaptive`를 등록합니다. `uv run devkit docs --version`과 `uv run devkit spec --version`으로 확인합니다. 두 번째 명령은 `devkit-spec`이라는 표시를 유지하면서 설치된 `devkit-development`의 버전을 출력합니다. SDD를 지원하는 구성에는 `docs:core`와 `development:core`가 모두 필요합니다. `docs:core`는 동기화할 때 자동으로 선택됩니다. 나머지는 `uv run devkit add development`로 추가합니다. 번들 선택을 해제해도 해당 명령은 응답할 수 있습니다.

규칙 위반의 원인을 살펴보려면 `uv run devkit rules explain <RULE-id>`를 사용합니다. 안내 문구는 달라질 수 있으므로 자동화할 때는 고정된 코드를 비교하거나 지원하는 명령에서 `--format json`을 지정합니다.

## 재사용할 코드 찾기

도우미 함수를 추가하기 전에 `uv run devkit shared map --for <directory>`로 공유 코드 지도(Shared code map)를 엽니다.
`--topic <name>`을 추가해 공유 심벌(Shared symbol)마다 `USE_WHEN`과 `NOT_WHEN`을 비교합니다.
구현을 읽고 입력, 오류와 부수 효과를 확인합니다. 알맞은 주제가 없으면 `--functions`를 사용합니다.
표시 형식과 중복된 Python 함수를 검사하려면 `harness:shared-code`를 선택합니다.

## 실행 방법 선택하기

저장소 규칙을 검사하려면 `uv run devkit rules check`를 실행합니다. 다른 작업을 이어 가면서 특정 커밋에서 프로젝트 명령을 실행하려면 [격리된 명령 실행하기](../journeys/execute-an-isolated-command.md)를 참고하세요. 현재 체크아웃에서 동기 실행 결과를 받으려면 [컴팩트 출력(Compact output)](compact.md)을 참고하세요.

래퍼를 추가하기 전에 누가 호출하는지 파악하고 그 호출자가 사용할 디렉터리에서 기존 명령을 시험합니다. `devkit-catalog`가 설치되어 있으면 `uv run devkit add command-design`으로 [명령 설계 지침](../journeys/design-command-entrypoints.md)을 필요할 때 읽을 수 있습니다.

## 출처

- [CAP-HARN-agent-guidance](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/harness/CAP-HARN-agent-guidance.md) (영어 원문)
- [CAP-HARN-command-mount](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/harness/CAP-HARN-command-mount.md) (영어 원문)
- [CAP-HARN-command-design](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/harness/CAP-HARN-command-design.md) (영어 원문)
- [CAP-HARN-isolated-execution](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/harness/CAP-HARN-isolated-execution.md) (영어 원문)
- [CAP-DLV-adaptive-development](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-adaptive-development.md) (영어 원문)
- [CAP-DLV-delivery-workflows](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-delivery-workflows.md) (영어 원문)
- [CAP-GOV-spec-rules](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/governance/CAP-GOV-spec-rules.md) (영어 원문)
- [ARCH-08-1-agent-output](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/system/architecture/ARCH-08-1-agent-output.md) (영어 원문)
- [CAP-HARN-shared-code](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/harness/CAP-HARN-shared-code.md) (영어 원문)
