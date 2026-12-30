---
sources:
  CAP-HARN-command-design: null
  UC-design-command-entrypoints: null
title: 필요한 명령 진입점 설계하기
translated_from: en/journeys/design-command-entrypoints.md@e24cd90a9f0de7c5
---

# 필요한 명령 진입점 설계하기

<!-- handbook:provenance -->
> 소스 커밋 `dcbf48eec3e8` 기준 devkit `v0.4.0` 스냅숏이며 2026-12-30에 생성되었습니다. 내용이 다르면 `docs/`의 Living Spec이 우선하며, 이 페이지는 다음 갱신 전까지 바뀌지 않습니다.
<!-- /handbook:provenance -->

[핸드북](../README.md)

justfile 레시피, CLI 명령, MCP 도구를 만들기 전에 호출자가 해당 작업을 수행할 방법이 이미 있는지 확인합니다. `devkit-catalog`를 설치한 환경에서 `uv run devkit add command-design`으로 번들을 선택합니다. `uv run devkit get-context command-design`을 실행하고 표시된 경로의 지침을 엽니다. 번들을 선택해도 명령이 자동으로 등록되지는 않습니다.

1. 동작(operation), 호출자(caller)와 기존 실행 경로를 확인합니다.
2. 기존 경로가 요구를 충족하면 재사용합니다. 유용한 조합, 필수 실행 컨텍스트나 다른 호출자 계약이 있을 때만
   래퍼(wrapper) 또는 별칭(Alias)을 추가합니다.
3. 기존 레시피 이름을 보존하고 커밋 검사를 빠르고 명시적으로 유지하며 훅 검사를 중복하지 않습니다.
   MCP 동작은 전체 CLI를 복제하지 않고 호출자 요구에 따라 고릅니다.
4. 프로젝트 관례에 따라 필요한 진입점을 구현하고 문서에 적힌 디렉터리에서 필수 도구로 검증합니다.
   추가한 진입점마다 구체적인 목적이 있어야 합니다.

기존 공개 명령 삭제는 별도 호환성 결정입니다. 현재 작업에서 쓰지 않는다고 삭제하지 않고,
가상의 미래 작업을 위해 자리표시자 명령을 추가하지 않습니다.
Python CLI 구현은 [에이전트 우선 CLI 도구 키트](../areas/cli.md)를 참고하십시오.

## 출처

- [CAP-HARN-command-design](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/harness/CAP-HARN-command-design.md) (영어 원문)
- [UC-design-command-entrypoints](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/usecases/harness/UC-design-command-entrypoints.md) (영어 원문)
