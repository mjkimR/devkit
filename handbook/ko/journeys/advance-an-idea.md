---
sources:
  CAP-DIST-sync-and-transactions: null
  CAP-DLV-adaptive-development: null
  CAP-DLV-adaptive-kernel: null
  CAP-HARN-agent-guidance: null
  UC-advance-an-idea: null
title: 아이디어 발전시키기
translated_from: en/journeys/advance-an-idea.md@cd67b42c392eb0d4
---

# 아이디어 발전시키기

<!-- handbook:provenance -->
> 소스 커밋 `dcbf48eec3e8` 기준 devkit `v0.4.0` 스냅숏이며 2026-12-30에 생성되었습니다. 내용이 다르면 `docs/`의 Living Spec이 우선하며, 이 페이지는 다음 갱신 전까지 바뀌지 않습니다.
<!-- /handbook:provenance -->

[핸드북](../README.md)

제품에 관한 질문에 답하거나, 범위를 정해 변경을 시도하거나, 대표 작업을 검증하려면 `/adaptive-dev`를 사용합니다.
예를 들어 처음 방문한 사용자가 초안을 저장한 뒤 앱을 다시 열어 찾을 수 있는지 확인해 달라고 요청합니다.
제품을 운영하는 동안 적응형 개발(Adaptive development)을 개발 방식(Development approach)으로 계속 유지할 수 있습니다.

## 시작하기 전에

`devkit-development`를 설치하고 `uv run devkit add development`로 번들을 선택합니다.
프로젝트에 이미 `devkit-spec`이나 `devkit-adaptive`가 있다면 먼저 [업그레이드 안내](../areas/distribution.md#프로젝트-번들-선택하기)를 따릅니다.
이 번들은 `/adaptive-dev`와 `/spec` 진입점을 함께 제공합니다.
프로젝트 기본값이 `sdd`여도 새 요청 하나에 `/adaptive-dev`를 사용할 수 있습니다.
일반 요청에 적응형 개발을 기본으로 적용하려면 `.devkit/config.toml`에 다음과 같이 설정합니다.

```toml
[development]
approach = "adaptive-dev"
```

`uv run devkit config show`에서 `configuration.development.approach`를 확인합니다.
번들 선택만으로는 기본값이 바뀌지 않습니다. 설정이 잘못되면 Host가 제품 작업 전에 멈춥니다.
이미 시작한 [SDD 작업](route-development-intent.md)은 SDD로 이어 갑니다.

## 목표와 한도 정하기

1. 무엇을 알아보거나 어디서 이어 갈지 Host에게 알려 줍니다. Host는 구현과 실행 지침, `.devkit/adaptive-dev.md`를 확인합니다.
   `uv run devkit adaptive extensions show`로 프로젝트에 적용되는 확장을 확인하고 필수 문서와 해당 경로의 지침을 읽습니다.
2. 기록이 오래되었다면 Host가 `uv run devkit adaptive context check`와 `uv run devkit adaptive boundary list`를 실행합니다.
   작업 경계가 남아 있으면 중단된 작업으로 보고 기록된 결과를 사용하기 전에 현재 파일을 확인합니다.
3. 제품에 관한 결정이 다음 작업을 바꿀 때만 Host가 질문합니다. 이후 합의한 실험을 실행하거나 변경을 구현하거나 대표 흐름을 확인합니다.
   근거가 부족한 항목은 미검증으로 남깁니다.

## 실험 결과 비교하기

구체적인 작업을 요청하면 Host는 해당 작업과 통상적인 검사를 수행합니다. 초안을 더 쉽게 찾도록 개선하는 등
성과를 목표로 맡기면 Host는 성공 기준을 정하거나 실험을 고르기 전에 활성 스티어링 문서(Steering document)를 모두 읽습니다.
성공 기준과 허용할 변경 범위, 투입 한도를 정합니다. 관찰만으로 선택하기 어렵다면
Host는 검증된 버전을 보존하고 판단에 도움이 되는 가장 저렴한 실험을 진행합니다.

같은 입력과 환경, 검사로 대안을 비교합니다. 차이가 작거나 중요한 결과는 작성자 외의 다른 에이전트가
재현해 보는 것이 좋습니다. 검증된 버전 중 가장 좋은 것을 유지합니다. 동점이거나 근거가 부족하면
기준을 충족하는 기존 버전을 유지합니다.
Host는 채택한 버전에서 대표적인 사용자 흐름을 확인하고 검증하지 못한 부분을 보고합니다.

근거가 어떤 가정과 어긋나거나 사용자가 그 가정의 영향을 물으면 Host는 해당 가정에 명시적으로 연결된 현재 선택을 보고합니다.
확인한 자료와 해소하지 못한 참조를 밝히고, 관련 가능성만 있는 항목은 따로 표시합니다.
이 검토만으로는 결정, 기록이나 작업 상태가 바뀌지 않습니다.

## 작업 검증하기

Host는 직접 작업하거나 위임할 수 있습니다. 독립적인 작업마다 리드(Lead)를 두려면 `with lead`를 요청합니다.
같은 워크트리에서 동시에 작업할 때는 서로 다른 파일을 맡습니다. 모두 마치면 한 명이 변경을 모아 커밋합니다.
Host는 실제 변경을 배정한 범위와 대조합니다. 비교에 작업 경계 스냅샷을 활용할 수 있습니다.

통합 전에는 작업 단위 검사(Task tier)와 일괄 검사(Batch tier)를 포함해 프로젝트와 확장이 요구하는 검사를 실행합니다.
Host는 위험에 따라 추가 검사와 리뷰를 선택합니다.
`uv run devkit adaptive plan --tier batch --base <commit>`은 검사 목록, 대상 문서와 문서가 다루지 않는 경로를 보여 줍니다.
검사는 Host가 별도로 실행합니다. 프로젝트별 검사와 역할은 [적응형 개발 확장하기](extend-adaptive-development.md)를 참조하세요.

한 번에 검토하기 어려운 목표는 배치 시퀀스(Batch sequence)로 나누어 의존 순서에 따라 진행합니다.
각 배치가 검사를 통과하고 반영되면 Host가 다음 배치를 계획합니다. 마지막 리뷰에서는 전체 결과가 원래 목표를 충족하는지 확인합니다.
재개할 때는 Host가 `In flight`의 진행 기록과 Git을 대조해 어디까지 반영됐는지 확인합니다.

## 대기 중인 요청을 인수하거나 되돌리기

바로 진행하는 실험에는 대기 요청도 작업 공간도 필요하지 않습니다.
[대기 중인 요청](route-development-intent.md#나중에-할-작업-등록하기)을 적응형 작업으로 인수하면 Host는
`specs/<YYYY-MM>/<YYYYMMDD>-<slug>/spec.md`에 적응형 작업 공간(Adaptive workspace)을 게시하고 같은 변경에서 기존 제안을 삭제해 대기열에서 내립니다.
옆에 있는 `pickup.yaml`에는 원래 요청, 소스 리비전과 작업 정보를 담은 인수 근거(Pickup evidence)를 남깁니다.
작업 공간에는 메모와 선택을 적거나 본문을 비워 둘 수 있습니다.

작업을 일시 중지했다가 나중에 같은 작업으로 재개할 수 있습니다. 대기열로 되돌리면 Host는 기존 시도를 이력으로 보존하고
남은 범위를 담은 새 요청 하나를 만듭니다. 그 요청을 인수하면 새 작업이 시작됩니다.
인수한 작업을 완료로 표시하기 전에 Host는 결과와 검증 내용을 작업 공간에 기록합니다.
따라서 현재 컨텍스트가 교체되어도 기록이 남습니다. 근거가 불충분하면 작업은 미완료 상태로 유지합니다.

## 다음 세션에서 이어 가기

`.devkit/adaptive-dev.md`의 적응형 개발 현재 컨텍스트(Adaptive-dev current context)는 Host만 갱신합니다.
`Source:`는 기록에 반영된 마지막 작업 커밋을 가리킵니다. `Documents`에서 관련 문서와 `undocumented`로 남은 항목을 찾을 수 있습니다.
작업이 중단되었다면 `In flight`에서 실패한 검사, 진행 중인 작업과 복구 방법을 먼저 확인합니다.
목표, 결정, 검증 결과와 다음 작업도 같은 파일에 있습니다.

[SDD 도입](adopt-sdd-from-adaptive-development.md)은 사용자가 명시적으로 선택할 때 진행합니다.

## 출처

- [UC-advance-an-idea](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/usecases/delivery/UC-advance-an-idea.md) (영어 원문)
- [CAP-DLV-adaptive-development](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-adaptive-development.md) (영어 원문)
- [CAP-DLV-adaptive-kernel](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-adaptive-kernel.md) (영어 원문)
- [CAP-HARN-agent-guidance](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/harness/CAP-HARN-agent-guidance.md) (영어 원문)
- [CAP-DIST-sync-and-transactions](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/distribution/CAP-DIST-sync-and-transactions.md) (영어 원문)
