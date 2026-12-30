---
sources:
  CAP-GOV-spec-rules: null
  CAP-HARN-agent-guidance: null
  CAP-HARN-command-mount: null
  UC-adopt-in-an-existing-repository: null
  UC-adopt-sdd-from-adaptive-development: null
title: 기존 저장소에 devkit 도입하기
translated_from: en/journeys/adopt-in-an-existing-repository.md@883e46d24763ea34
---

# 기존 저장소에 devkit 도입하기

<!-- handbook:provenance -->
> 소스 커밋 `dcbf48eec3e8` 기준 devkit `v0.4.0` 스냅숏이며 2026-12-30에 생성되었습니다. 내용이 다르면 `docs/`의 Living Spec이 우선하며, 이 페이지는 다음 갱신 전까지 바뀌지 않습니다.
<!-- /handbook:provenance -->

[핸드북](../README.md)

기존 문서를 점진적으로 이전하면서 새 작업에 명세 기반 개발(SDD)을 적용하려면 먼저 되돌릴 수 있는 커밋을 마련합니다. 적응형 개발(Adaptive development)로 만든 제품에 SDD를 도입한다면 [해당 제품을 먼저 검증합니다](adopt-sdd-from-adaptive-development.md).

## 1. 설치하고 프로젝트 명령 확인하기

`uv`로 관리하는 프로젝트에서 [설치 가이드](https://github.com/mjkimR/devkit/blob/v0.4.0/guides/INSTALL_GUIDE.md) (영어 원문)의 `devkit-development` 절차를 따릅니다. 하네스와 `devkit-docs`가 함께 설치됩니다. 패키지의 설치 출처를 통일합니다. 프로젝트에 이미 `devkit-spec`이나 `devkit-adaptive`가 있다면 먼저 [통합 패키지 업그레이드 가이드](https://github.com/mjkimR/devkit/blob/v0.4.0/guides/install/paired-development.md) (영어 원문)를 따릅니다.

```sh
uv run devkit add development
uv run devkit status --bundles
uv run devkit sync --check
uv run devkit config show
uv run devkit spec --version
uv run devkit docs --version
uv run devkit rules check
```

공유 설정의 개발 방식(Development approach)이 `sdd`인지 확인합니다. `development`와 `docs`가 모두 선택되어 있고 현재 체크아웃이 선택 결과와 일치하는지 확인합니다. `docs`의 핵심 프리셋(Preset)은 기본으로 선택되지만 `development`는 `add` 명령으로 직접 선택해야 합니다. `development` 번들은 `/spec`과 `/adaptive-dev` 진입점을 함께 배포하고 루트 `AGENTS.md`에 지침 한 줄을 추가합니다. `uv run devkit spec --version`은 `devkit-development`의 버전을 `devkit-spec`이라는 이름으로 출력합니다. 기존 문서는 그대로 유지됩니다. 기본 문서 중 빠진 파일을 생성하려면 `uv run devkit add docs:docs-skeleton`을 사용합니다.

## 2. 기존 자료 분리하기

첫 규칙 검사 결과를 검토합니다. 기존 파일을 옮겨야 한다면 `brownfield-adoption` 플레이북을 요청하거나 실행 제안을 수락합니다. 이동할 파일 목록을 검토할 때 정식 문서와 그 부속 파일은 함께 유지합니다. 에이전트는 선택한 기존 Markdown 파일을 `docs/reference/materials/_legacy/`로 옮기고 참조를 수정합니다.

도구가 원래 위치에 의존한다면 어떤 파일의 이전을 미룰지 결정합니다. `.devkit/config.toml`의 해당 항목 바로 위에 사유를 기록합니다. 규칙 자체는 그대로 유지합니다.

## 3. 기준 상태 검증하기

`uv run devkit rules check`를 다시 실행하고 파일 이동과 내용 수정을 분리해 검토합니다. 검사가 통과하면 [SDD 요청을 spec 스킬로 처리합니다](route-development-intent.md). 각 영역에서 작업할 때 유용한 기존 내용을 해당 문서로 옮깁니다.

## 출처

- [UC-adopt-in-an-existing-repository](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/usecases/harness/UC-adopt-in-an-existing-repository.md) (영어 원문)
- [UC-adopt-sdd-from-adaptive-development](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/usecases/delivery/UC-adopt-sdd-from-adaptive-development.md) (영어 원문)
- [CAP-HARN-agent-guidance](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/harness/CAP-HARN-agent-guidance.md) (영어 원문)
- [CAP-HARN-command-mount](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/harness/CAP-HARN-command-mount.md) (영어 원문)
- [CAP-GOV-spec-rules](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/governance/CAP-GOV-spec-rules.md) (영어 원문)
