---
sources:
  CAP-HOST-lifecycle-observation: null
  CAP-INT-mcp-services: null
title: 호스트
translated_from: en/areas/host.md@5588b7188c69172c
---

# 호스트

<!-- handbook:provenance -->
> 소스 커밋 `dcbf48eec3e8` 기준 devkit `v0.4.0` 스냅숏이며 2026-12-30에 생성되었습니다. 내용이 다르면 `docs/`의 Living Spec이 우선하며, 이 페이지는 다음 갱신 전까지 바뀌지 않습니다.
<!-- /handbook:provenance -->

[핸드북](../README.md)

호스트 훅(Host hook)을 사용하면 선택한 번들이 POSIX에서 로컬 Codex CLI 이벤트에 응답할 수 있습니다. 핸들러는 컨텍스트를 제공하거나 관찰 결과를 기록합니다. 신뢰 설정과 권한은 호스트가 관리합니다. 훅 이벤트에는 [통합](integration.md)을 승인할 권한이 없습니다.

## 훅 등록하기

번들에 `hook` 유형의 자산을 선언하고 TOML 정의 파일을 지정합니다. 예를 들어 Codex가 세션 이벤트를 전달하는지 확인하려면 내장 관찰자를 사용합니다.

```toml
host = "codex"
event = "SessionStart"
handler = "observe"
```

자산이 속한 프리셋(Preset)을 선택하고 프로젝트의 에이전트 목록에 Codex를 포함합니다. `uv run devkit sync --dry-run`으로 확인한 뒤 `uv run devkit sync`를 실행합니다. 동기화는 설치 기록(Receipt)에 등록한 매처 그룹만 관리합니다. `.codex/hooks.json`의 다른 항목은 보존합니다. `HOST_HOOK_CONFLICT`가 발생하면 해당 그룹을 설치 기록과 비교하고 로컬 변경을 검토한 뒤 기록된 그룹을 복원합니다.

## 등록 상태와 실제 전달 여부 따로 확인하기

생성된 명령이 세션 내내 `devkit`을 찾을 수 있도록 프로젝트의 `.venv/bin`을 `PATH`에 넣고 Codex를 실행합니다. `uv run devkit status` 결과의 `host_hooks`를 확인합니다.

- `state: ok`는 등록 내용이 정의와 일치한다는 뜻입니다. 호스트 신뢰 설정과 실제 이벤트 전달 여부는 실행 중인 세션에서 확인합니다.
- `observe`의 `last_received`에는 마지막 관찰 결과가 표시됩니다. 관찰 기록에는 호스트, 자산, 이벤트, UTC 시각만 남습니다. 다른 핸들러는 호출에 성공해도 `null`을 표시합니다.
- 핸들러를 불러오지 못하거나 응답 형식이 잘못되면 훅의 표준 오류에서 `HOST_HOOK_DISPATCH_FAILED`를 찾습니다. 안내용 훅은 이 경우에도 빈 JSON 객체를 반환하고 정상 종료할 수 있습니다.

## 출처

- [CAP-HOST-lifecycle-observation](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/host/CAP-HOST-lifecycle-observation.md) (영어 원문)
- [CAP-INT-mcp-services](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/integration/CAP-INT-mcp-services.md) (영어 원문)
