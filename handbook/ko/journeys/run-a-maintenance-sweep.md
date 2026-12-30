---
sources:
  CAP-DIST-essential-bundle: null
  CAP-DLV-maintenance-sweep: null
  UC-run-a-maintenance-sweep: null
title: 유지보수 점검하기
translated_from: en/journeys/run-a-maintenance-sweep.md@218617c3ca928b5e
---

# 유지보수 점검하기

<!-- handbook:provenance -->
> 소스 커밋 `dcbf48eec3e8` 기준 devkit `v0.4.0` 스냅숏이며 2026-12-30에 생성되었습니다. 내용이 다르면 `docs/`의 Living Spec이 우선하며, 이 페이지는 다음 갱신 전까지 바뀌지 않습니다.
<!-- /handbook:provenance -->

[핸드북](../README.md)

릴리스 전에 어떤 CLI 옵션을 아직 쓰는지, 테스트가 느려진 이유는 무엇인지 확인하려면 `/kit-code-sweep`을 호출하고
점검할 영역과 경로를 지정합니다. 이 스킬은 선택 사항인 `essential:skills` 프리셋(Preset)에 들어 있습니다.
사용자 전역 범위(User-global scope)에 같은 이름의 스킬이 있다면 에이전트가 어느 쪽을 불러오는지 확인합니다.

## 범위 정하기

MCP 도구, CLI 명령, 코드 정리, 성능, 테스트, 문서 불일치, 문서 압축, 문서 분할 중 원하는 영역을 조합합니다.
테스트를 점검할 때는 자원 한도나 실패 발견이 늦어져도 되는 범위가 있다면 함께 알려 줍니다.
에이전트가 시작 시점의 리비전과 로컬 변경, 기준 검사 결과를 기록합니다.
각 후보를 해당 위치에서 확인하고 근거나 구체적인 비용이 없는 주장은 제외합니다.

결정을 요청하기 전에 에이전트가 선택한 영역별 점검표와 실제로 확인한 내용을 대조합니다.
테스트 명령을 묻는 질문에 답하지 않으면 보고서에 `not_run`으로 표시하고 점검 누락으로 기록합니다.
결정 상태가 `decided`여도 점검하지 못한 부분이 남아 있을 수 있습니다.

## 한 번에 결정하기

`P1` 항목부터 검토하고 이어서 `P2`를 봅니다. 각 항목에 대해 동작을 유지하는 변경, 동작 변경이나 결함 수정,
계약 변경, 보류, 현행 유지 중 하나를 선택합니다. 예를 들어 명령 삭제는 계약 변경에 해당합니다.
사용 데이터가 없으면 삭제 여부를 별도로 확인합니다.

결정 단계에서는 경미한 항목(`P3`)의 개수만 알려 줍니다. 보고서에는 각 항목의 영역, 위치, 관찰 내용과 최소 수정안을 기록합니다.
이 항목들은 결정할 필요가 없으며 미결 건수에도 포함되지 않습니다.

점검 중 저장소에 작성하는 파일은 로컬 Markdown 보고서 하나입니다. 프로젝트의 자료 디렉터리나 직접 지정한 경로에서 확인합니다.
결과는 `decided`, `partially decided`, `stopped at decision round` 중 하나입니다. 답하지 않은 항목은 미결로 남습니다.
점검 도중 근거가 된 경로에 변경이 생긴 항목은 다시 검증합니다. 합의한 변경을 어떻게 적용할지는 별도로 정합니다.

## 출처

- [UC-run-a-maintenance-sweep](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/usecases/governance/UC-run-a-maintenance-sweep.md) (영어 원문)
- [CAP-DLV-maintenance-sweep](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-maintenance-sweep.md) (영어 원문)
- [CAP-DIST-essential-bundle](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/distribution/CAP-DIST-essential-bundle.md) (영어 원문)
