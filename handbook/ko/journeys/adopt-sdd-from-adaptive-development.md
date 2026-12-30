---
sources:
  CAP-DLV-sdd-baseline-adoption: null
  CAP-HARN-agent-guidance: null
  UC-adopt-sdd-from-adaptive-development: null
title: 적응형 개발에서 SDD 도입하기
translated_from: en/journeys/adopt-sdd-from-adaptive-development.md@50596007485b94c2
---

# 적응형 개발에서 SDD 도입하기

<!-- handbook:provenance -->
> 소스 커밋 `dcbf48eec3e8` 기준 devkit `v0.4.0` 스냅숏이며 2026-12-30에 생성되었습니다. 내용이 다르면 `docs/`의 Living Spec이 우선하며, 이 페이지는 다음 갱신 전까지 바뀌지 않습니다.
<!-- /handbook:provenance -->

[핸드북](../README.md)

명세 주도 개발(SDD)을 프로젝트 기본값으로 정하려면 에이전트에게 `development/sdd-baseline` 실행을 요청합니다.
새 작업 하나에만 적용하려면 [`/spec <intent>`로 SDD를 선택합니다](route-development-intent.md).
프로젝트에 맞는 동안은 적응형 개발(Adaptive development)을 계속해도 됩니다. 이미 SDD를 쓴다면
[문서와 구현을 대조](run-a-maintenance-sweep.md)하거나 [기존 저장소 도입 안내](adopt-in-an-existing-repository.md)를 따릅니다.

## 유지할 범위 정하기

1. `uv run devkit config show`로 실제 개발 방식(Development approach)을 확인합니다. 에이전트가 기준 커밋과
   미커밋 변경을 확인합니다. 누락된 development 자산을 설치해도 개발 방식은 `adaptive-dev`로 유지됩니다.
2. 유지할 동작과 구조, 결정을 정합니다. 에이전트가 코드와 현재 문서를 대조하고 `.devkit/adaptive-dev.md`가 있으면
   참고합니다. 이전 실험의 이력을 추측해 채우지 않고 합의한 범위의 문서를 바로잡습니다.
3. 프로젝트 검사를 실행하고 대표적인 사용자 흐름을 직접 확인합니다. 보고서에서 각 유지 항목을 구현, 문서,
   검증 결과와 연결합니다. 제외한 항목은 사유와 함께 별도로 기록합니다.

기본 보고서 경로는 `docs/reference/materials/<YYYY-MM>/<YYYYMMDD>-sdd-baseline/report.md`입니다. 문서와 구현이 다르거나
필수 검사 중 하나라도 실행하지 않았거나 실패했다면 아직 전환할 수 없습니다. 문제를 해결하거나 범위를 좁히거나 도입을 미룹니다.

## 전환 승인하기

기준 소스와 범위, 실제로 바뀔 설정을 검토합니다. 소스가 달라지면 에이전트가 해당 검증을 다시 진행합니다.
유지할 항목을 모두 검증하고 사용자가 해당 변경을 승인하면 에이전트가 `.devkit/config.toml`의 `[development]` 아래에
`approach = "sdd"`를 설정합니다. 통합 제공자를 선택할 필요는 없습니다.

에이전트가 `uv run devkit sync`, `uv run devkit config show`, `uv run devkit spec policy`,
`uv run devkit sync --check`를 실행해 [다음 요청](route-development-intent.md)이 SDD를 따르는지 확인합니다.
도중에 실패하면 앞 단계에서 바꾼 내용이 남아 있을 수 있으므로 보고된 상태와 복구 절차를 확인한 뒤 재개합니다.

## 출처

- [UC-adopt-sdd-from-adaptive-development](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/usecases/delivery/UC-adopt-sdd-from-adaptive-development.md) (영어 원문)
- [CAP-DLV-sdd-baseline-adoption](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-sdd-baseline-adoption.md) (영어 원문)
- [CAP-HARN-agent-guidance](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/harness/CAP-HARN-agent-guidance.md) (영어 원문)
